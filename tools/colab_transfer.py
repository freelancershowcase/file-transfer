"""File transfer helpers for Colab. Load with the bootstrap cell in the README, then call:

    send("https://drive.google.com/drive/folders/...", name="optional-short-name")
    get("2026-11-23_some-folder")
    send_godot("4.7.2")   # Godot for Claude to test with
"""
REPO = "freelancershowcase/file-transfer"
PART_MB = 90



import hashlib, io, json, os, re, shutil, subprocess, datetime
from google.colab import userdata

TOKEN = userdata.get("GITHUB_TOKEN")
WORK = "/content/ft"
CLONE = f"{WORK}/repo"

def run(cmd, cwd=None):
    """Run a shell command, hiding the token from anything printed."""
    p = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True)
    out = (p.stdout + p.stderr).replace(TOKEN, "***")
    if p.returncode:
        raise RuntimeError(f"Command failed: {cmd.replace(TOKEN, '***')}\n{out}")
    return out

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def clone():
    shutil.rmtree(CLONE, ignore_errors=True)
    os.makedirs(WORK, exist_ok=True)
    run(f"git clone --depth 1 https://x-access-token:{TOKEN}@github.com/{REPO}.git {CLONE}")
    run('git config user.name "Yas (Colab)" && git config user.email "transfer@colab"', cwd=CLONE)


def send(DRIVE_FOLDER_LINK, name=""):
    TRANSFER_NAME = name
    clone()
    from google.colab import auth
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload

    auth.authenticate_user()
    drive = build("drive", "v3")

    m = re.search(r"folders/([\w-]+)", DRIVE_FOLDER_LINK) or re.search(r"id=([\w-]+)", DRIVE_FOLDER_LINK)
    folder_id = m.group(1) if m else DRIVE_FOLDER_LINK.strip()
    root = drive.files().get(fileId=folder_id, fields="name", supportsAllDrives=True).execute()
    slug = re.sub(r"[^A-Za-z0-9-]+", "-", TRANSFER_NAME or root["name"]).strip("-").lower()
    dest_name = f"{datetime.date.today().isoformat()}_{slug}"
    stage = f"{WORK}/stage/{dest_name}"
    shutil.rmtree(stage, ignore_errors=True); os.makedirs(stage)

    EXPORTS = {  # Google-native files have no binary; export them
        "application/vnd.google-apps.document": ("application/vnd.openxmlformats-officedocument.wordprocessingml.document", ".docx"),
        "application/vnd.google-apps.spreadsheet": ("application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", ".xlsx"),
        "application/vnd.google-apps.presentation": ("application/vnd.openxmlformats-officedocument.presentationml.presentation", ".pptx"),
        "application/vnd.google-apps.drawing": ("image/png", ".png"),
    }

    def walk(fid, rel=""):
        token = None
        while True:
            res = drive.files().list(q=f"'{fid}' in parents and trashed=false", pageToken=token,
                fields="nextPageToken, files(id,name,mimeType,shortcutDetails)",
                supportsAllDrives=True, includeItemsFromAllDrives=True).execute()
            for f in res["files"]:
                mt = f["mimeType"]
                if mt == "application/vnd.google-apps.shortcut":
                    f = {"id": f["shortcutDetails"]["targetId"], "name": f["name"], "mimeType": f["shortcutDetails"]["targetMimeType"]}
                    mt = f["mimeType"]
                path = os.path.join(rel, f["name"])
                if mt == "application/vnd.google-apps.folder":
                    yield from walk(f["id"], path)
                else:
                    yield f, path
            token = res.get("nextPageToken")
            if not token: break

    def download(f, path):
        mt = f["mimeType"]
        if mt.startswith("application/vnd.google-apps."):
            if mt not in EXPORTS:
                print("skipped (can't export):", path); return None
            out_mt, ext = EXPORTS[mt]; path += ext
            req = drive.files().export_media(fileId=f["id"], mimeType=out_mt)
        else:
            req = drive.files().get_media(fileId=f["id"], supportsAllDrives=True)
        target = os.path.join(stage, path); os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, "wb") as fh:
            dl = MediaIoBaseDownload(fh, req, chunksize=50 << 20); done = False
            while not done: _, done = dl.next_chunk()
        return path

    manifest = {"name": dest_name, "source": root["name"], "created": datetime.datetime.now().isoformat(timespec="seconds"), "files": []}
    limit = PART_MB << 20
    for f, path in walk(folder_id):
        path = download(f, path)
        if not path: continue
        full = os.path.join(stage, path); size = os.path.getsize(full)
        item = {"path": path, "bytes": size, "sha256": sha256(full)}
        if size > limit:
            item["parts"] = []
            with open(full, "rb") as r:
                n = 1
                while chunk := r.read(limit):
                    part = f"{path}.part{n:03d}"
                    with open(os.path.join(stage, part), "wb") as w: w.write(chunk)
                    item["parts"].append(part); n += 1
            os.remove(full)
        manifest["files"].append(item)
        print(f"{size/1e6:8.1f} MB  {path}" + (f"  (split into {len(item['parts'])})" if item.get("parts") else ""))
    json.dump(manifest, open(os.path.join(stage, "manifest.json"), "w"), indent=2)

    # copy into the repo and push in batches of about 400 MB so no single push gets too big
    target_dir = os.path.join(CLONE, "inbox", dest_name)
    pending, batch_bytes, batch_no = [], 0, 1
    def push_batch(msg):
        run("git add -A && git commit -q -m " + json.dumps(msg) + " && git push -q origin HEAD", cwd=CLONE)
    for dirpath, _, files in os.walk(stage):
        for name in sorted(files):
            src = os.path.join(dirpath, name)
            dst = os.path.join(target_dir, os.path.relpath(src, stage))
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)
            batch_bytes += os.path.getsize(src)
            if batch_bytes > 400 << 20:
                push_batch(f"inbox: {dest_name} (part {batch_no})"); batch_no += 1; batch_bytes = 0
    push_batch(f"inbox: {dest_name}" + (f" (part {batch_no})" if batch_no > 1 else ""))

    total = sum(i["bytes"] for i in manifest["files"])
    print(f"\nDone: {len(manifest['files'])} files, {total/1e6:.1f} MB")
    print("Tell Claude this folder name:  inbox/" + dest_name)
    return dest_name

def get(OUTBOX_FOLDER):
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    clone()
    src = os.path.join(CLONE, "outbox", OUTBOX_FOLDER.replace("outbox/", "").strip("/"))
    dst = os.path.join("/content/drive/MyDrive/file-transfer", os.path.basename(src))
    mf = os.path.join(src, "manifest.json")
    os.makedirs(dst, exist_ok=True)
    if os.path.exists(mf):
        manifest = json.load(open(mf))
        for item in manifest["files"]:
            out = os.path.join(dst, item["path"]); os.makedirs(os.path.dirname(out), exist_ok=True)
            if item.get("parts"):
                with open(out, "wb") as w:
                    for part in item["parts"]:
                        with open(os.path.join(src, part), "rb") as r: shutil.copyfileobj(r, w)
            else:
                shutil.copy2(os.path.join(src, item["path"]), out)
            print(("ok   " if sha256(out) == item["sha256"] else "BAD  ") + item["path"])
    else:
        shutil.copytree(src, dst, dirs_exist_ok=True)
    print("Saved to", dst)


def send_godot(VERSION="4.7.2"):
    """Download the Linux build of Godot straight from GitHub in Colab and drop it in the inbox,
    so Claude can run the game headless and catch script errors before sending files back."""
    import urllib.request
    clone()
    api = f"https://api.github.com/repos/godotengine/godot/releases/tags/{VERSION}-stable"
    rel = json.loads(urllib.request.urlopen(api).read().decode())
    asset = next((a for a in rel["assets"] if a["name"].endswith("_linux.x86_64.zip") and "mono" not in a["name"]), None)
    if not asset:
        print("No Linux build found for", VERSION, "- names seen:", [a["name"] for a in rel["assets"]][:12]); return
    dest_name = f"{datetime.date.today().isoformat()}_godot-{VERSION.replace('.', '-')}-linux"
    stage = f"{WORK}/stage/{dest_name}"
    shutil.rmtree(stage, ignore_errors=True); os.makedirs(stage)
    path = asset["name"]; full = os.path.join(stage, path)
    print("Downloading", path, f"({asset['size']/1e6:.0f} MB)")
    urllib.request.urlretrieve(asset["browser_download_url"], full)
    size = os.path.getsize(full); item = {"path": path, "bytes": size, "sha256": sha256(full)}
    limit = PART_MB << 20
    if size > limit:
        item["parts"] = []
        with open(full, "rb") as r:
            n = 1
            while chunk := r.read(limit):
                part = f"{path}.part{n:03d}"
                with open(os.path.join(stage, part), "wb") as w: w.write(chunk)
                item["parts"].append(part); n += 1
        os.remove(full)
    manifest = {"name": dest_name, "source": asset["browser_download_url"], "created": datetime.datetime.now().isoformat(timespec="seconds"), "files": [item]}
    json.dump(manifest, open(os.path.join(stage, "manifest.json"), "w"), indent=2)
    target_dir = os.path.join(CLONE, "inbox", dest_name)
    shutil.copytree(stage, target_dir, dirs_exist_ok=True)
    run("git add -A && git commit -q -m " + json.dumps(f"inbox: {dest_name}") + " && git push -q origin HEAD", cwd=CLONE)
    print("Done. Tell Claude this folder name:  inbox/" + dest_name)
    return dest_name


# ---------------------------------------------------------------------------
# Download straight from the internet in Colab (added 29 Nov 2026 for Room Service).
# Colab's connection does the heavy lifting; Yas's own connection only runs the cell.

def _split_and_manifest(stage, dest_name, source):
    limit = PART_MB << 20
    manifest = {"name": dest_name, "source": source, "created": datetime.datetime.now().isoformat(timespec="seconds"), "files": []}
    for dirpath, _, files in os.walk(stage):
        for fname in sorted(files):
            full = os.path.join(dirpath, fname); path = os.path.relpath(full, stage)
            size = os.path.getsize(full); item = {"path": path, "bytes": size, "sha256": sha256(full)}
            if size > limit:
                item["parts"] = []
                with open(full, "rb") as r:
                    n = 1
                    while chunk := r.read(limit):
                        part = f"{path}.part{n:03d}"
                        with open(os.path.join(stage, part), "wb") as w: w.write(chunk)
                        item["parts"].append(part); n += 1
                os.remove(full)
            manifest["files"].append(item)
    json.dump(manifest, open(os.path.join(stage, "manifest.json"), "w"), indent=2)
    return manifest

def _push_stage(stage, dest_name):
    target_dir = os.path.join(CLONE, "inbox", dest_name)
    batch_bytes, batch_no = 0, 1
    def push_batch(msg):
        run("git add -A && git commit -q -m " + json.dumps(msg) + " && git push -q origin HEAD", cwd=CLONE)
    for dirpath, _, files in os.walk(stage):
        for fname in sorted(files):
            src = os.path.join(dirpath, fname)
            dst = os.path.join(target_dir, os.path.relpath(src, stage))
            os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copy2(src, dst)
            batch_bytes += os.path.getsize(src)
            if batch_bytes > 400 << 20:
                push_batch(f"inbox: {dest_name} (part {batch_no})"); batch_no += 1; batch_bytes = 0
    push_batch(f"inbox: {dest_name}" + (f" (part {batch_no})" if batch_no > 1 else ""))

def _fetch(url, target, mirrors=(), tries=4):
    """Download one file with retries; tries each mirror in turn."""
    import urllib.request, time
    os.makedirs(os.path.dirname(target), exist_ok=True)
    for u in [url, *mirrors]:
        for attempt in range(tries):
            try:
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (file-transfer)"})
                with urllib.request.urlopen(req, timeout=120) as r, open(target, "wb") as w:
                    shutil.copyfileobj(r, w, 8 << 20)
                return True
            except Exception as e:
                print(f"   retry {attempt + 1} for {os.path.basename(target)}: {e}")
                time.sleep(3 * (attempt + 1))
    return False

def send_urls(items, name="downloads"):
    """items: a list of URLs, or (url, "sub/folder/file.ext") pairs, or dicts
    {"url":..., "path":..., "mirrors": [...]}. Downloads each in Colab and drops them in the inbox."""
    clone()
    slug = re.sub(r"[^A-Za-z0-9-]+", "-", name).strip("-").lower()
    dest_name = f"{datetime.date.today().isoformat()}_{slug}"
    stage = f"{WORK}/stage/{dest_name}"
    shutil.rmtree(stage, ignore_errors=True); os.makedirs(stage)
    failed = []
    for it in items:
        if isinstance(it, str): it = {"url": it}
        elif isinstance(it, (tuple, list)): it = {"url": it[0], "path": it[1]}
        path = it.get("path") or os.path.basename(it["url"].split("?")[0])
        print("Downloading", path)
        if not _fetch(it["url"], os.path.join(stage, path), it.get("mirrors", [])):
            failed.append(it["url"]); print("   FAILED", it["url"])
    manifest = _split_and_manifest(stage, dest_name, "urls")
    _push_stage(stage, dest_name)
    total = sum(i["bytes"] for i in manifest["files"])
    print(f"\nDone: {len(manifest['files'])} files, {total/1e6:.1f} MB")
    if failed: print("These failed, send them again later:", *failed, sep="\n  ")
    print("Tell Claude this folder name:  inbox/" + dest_name)
    return dest_name

def mpfb_packs(packs):
    """MakeHuman/MPFB asset packs by name, e.g. ["makehuman_system_assets", "skins01"]. Tries both mirrors."""
    out = []
    for p in packs:
        lic = "ccby" if p.endswith("_ccby") else "cc0"
        p = p.replace("_ccby", "")
        f = f"{p}_{lic}.zip"
        out.append({"url": f"https://files.makehumancommunity.org/asset_packs/{p}/{f}",
                    "mirrors": [f"https://files2.makehumancommunity.org/asset_packs/{p}/{f}"],
                    "path": f"mpfb/{f}"})
    return out

def polyhaven_models(ids, res="2k"):
    """Poly Haven (CC0) models as glTF with their textures, e.g. ["lemon", "yellow_onion"].
    Uses the API when it answers; otherwise reads the .gltf straight from dl.polyhaven.org. A failed model is skipped."""
    import urllib.request, posixpath
    ua = {"User-Agent": "Mozilla/5.0 (file-transfer colab)"}
    def get(u):
        return urllib.request.urlopen(urllib.request.Request(u, headers=ua), timeout=60).read()
    out = []
    for mid in ids:
        try:
            g = json.loads(get(f"https://api.polyhaven.com/files/{mid}").decode()).get("gltf", {})
            r = res if res in g else sorted(g)[0]
            main = g[r]["gltf"]
            out.append({"url": main["url"], "path": f"polyhaven/{mid}/{os.path.basename(main['url'])}"})
            for rel, inc in main.get("include", {}).items():
                out.append({"url": inc if isinstance(inc, str) else inc["url"], "path": f"polyhaven/{mid}/{rel}"})
            print("api ok  ", mid)
            continue
        except Exception as e:
            print("api fail", mid, "->", e, "| trying direct files")
        try:
            base = f"https://dl.polyhaven.org/file/ph-assets/Models/gltf/{res}/{mid}/"
            name = f"{mid}_{res}.gltf"
            doc = json.loads(get(base + name).decode())
            out.append({"url": base + name, "path": f"polyhaven/{mid}/{name}"})
            for item in doc.get("buffers", []) + doc.get("images", []):
                u = item.get("uri")
                if u and not u.startswith("data:"):
                    out.append({"url": base + u, "path": f"polyhaven/{mid}/" + posixpath.normpath(u)})
            print("direct ok", mid)
        except Exception as e:
            print("SKIPPED ", mid, "->", e)
    print(len(out), "files to fetch")
    return out
