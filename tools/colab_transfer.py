"""File transfer helpers for Colab. Load with the bootstrap cell in the README, then call:

    send("https://drive.google.com/drive/folders/...", name="optional-short-name")
    get("2026-11-23_some-folder")
    send_godot("4.7.2")   # Godot for Claude to test with
"""
REPO = "freelancershowcase/file-transfer"
PART_MB = 90



import time
import hashlib, io, json, os, re, shutil, subprocess, datetime
from google.colab import userdata

TOKEN = userdata.get("GITHUB_TOKEN")
WORK = "/content/ft"
CLONE = f"{WORK}/repo"

def run(cmd, cwd=None):
    """Run a shell command, hiding the token from anything printed."""
    shell = isinstance(cmd, str)
    p = subprocess.run(cmd, cwd=cwd, shell=shell, capture_output=True, text=True)
    out = (p.stdout + p.stderr).replace(TOKEN, "***")
    if p.returncode:
        shown = cmd if shell else " ".join(cmd)
        raise RuntimeError(f"Command failed: {shown.replace(TOKEN, '***')}\n{out}")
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


# ---------------------------------------------------------------------------
# Open-licence asset sources (added 2026-12-01). Secrets live in Colab's key panel, never in cells:
#   SKETCHFAB_TOKEN   your API token from sketchfab.com/settings/password
#   BLENDSWAP_EMAIL / BLENDSWAP_PASSWORD   or   BLENDSWAP_COOKIE (if you sign in with Google)
# Only CC0 and CC-BY models are taken; every download writes CREDITS.md so CC-BY attribution travels with it.


def _secret(name):
    try:
        return userdata.get(name)
    except Exception:
        return None

def _new_stage(name):
    clone()
    slug = re.sub(r"[^A-Za-z0-9-]+", "-", name).strip("-").lower()
    dest_name = f"{datetime.date.today().isoformat()}_{slug}"
    stage = f"{WORK}/stage/{dest_name}"
    shutil.rmtree(stage, ignore_errors=True); os.makedirs(stage)
    return dest_name, stage

def _finish(stage, dest_name, source):
    manifest = _split_and_manifest(stage, dest_name, source)
    _push_stage(stage, dest_name)
    total = sum(i["bytes"] for i in manifest["files"])
    print(f"\nDone: {len(manifest['files'])} files, {total/1e6:.1f} MB")
    print("Tell Claude this folder name:  inbox/" + dest_name)
    return dest_name

def _get_json(url, headers=None):
    import urllib.request
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (file-transfer)", **(headers or {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

def sketchfab_candidates(queries, per_query=12, max_faces=300000, name="sketchfab-candidates"):
    """Search Sketchfab (no login needed) for each query, keep downloadable CC0 / CC-BY models, and send Claude
    a contact sheet per query plus candidates.json, so Claude can pick before anything big is downloaded."""
    import urllib.parse
    from PIL import Image, ImageDraw
    dest_name, stage = _new_stage(name)
    found = {}
    for q in queries:
        url = "https://api.sketchfab.com/v3/search?" + urllib.parse.urlencode(
            {"type": "models", "q": q, "downloadable": "true", "count": 24, "sort_by": "-likeCount"})
        try:
            res = _get_json(url).get("results", [])
        except Exception as e:
            print("search failed", q, e); continue
        keep = []
        for m in res:
            lic = ((m.get("license") or {}).get("slug") or "").lower()
            if lic not in ("cc0", "by"): continue          # no NonCommercial, NoDerivs or ShareAlike
            if m.get("faceCount", 0) > max_faces: continue
            thumbs = sorted((m.get("thumbnails") or {}).get("images", []), key=lambda t: abs(t.get("width", 0) - 256))
            keep.append({"uid": m["uid"], "name": m["name"], "author": (m.get("user") or {}).get("displayName", ""),
                         "license": lic, "faces": m.get("faceCount"), "likes": m.get("likeCount"),
                         "url": m.get("viewerUrl"), "thumb": thumbs[0]["url"] if thumbs else None})
            if len(keep) >= per_query: break
        found[q] = keep
        # contact sheet
        cols, w, h = 4, 256, 200
        rows = max(1, (len(keep) + cols - 1) // cols)
        sheet = Image.new("RGB", (cols * w, rows * (h + 36)), "white"); d = ImageDraw.Draw(sheet)
        for i, m in enumerate(keep):
            x, y = (i % cols) * w, (i // cols) * (h + 36)
            if m["thumb"]:
                tp = os.path.join(WORK, "thumb.jpg")
                if _fetch(m["thumb"], tp, tries=2):
                    try:
                        im = Image.open(tp).convert("RGB"); im.thumbnail((w, h)); sheet.paste(im, (x, y))
                    except Exception: pass
            d.text((x + 3, y + h + 2), f"{i+1}. {m['name'][:30]}", fill="black")
            d.text((x + 3, y + h + 18), f"{m['license']}  {m['faces']} faces  {m['uid'][:8]}", fill="gray")
        slug = re.sub(r"[^a-z0-9]+", "_", q.lower()).strip("_")
        sheet.save(os.path.join(stage, f"{slug}.jpg"), quality=85)
        print(f"{q}: {len(keep)} open-licence candidates")
    json.dump(found, open(os.path.join(stage, "candidates.json"), "w"), indent=1)
    return _finish(stage, dest_name, "sketchfab search")

def send_sketchfab(uids, name="sketchfab-models"):
    """Download chosen Sketchfab models (GLB when offered, else glTF zip) with your SKETCHFAB_TOKEN secret."""
    token = _secret("SKETCHFAB_TOKEN")
    if not token:
        print("Add your Sketchfab API token as a Colab secret called SKETCHFAB_TOKEN first."); return
    dest_name, stage = _new_stage(name)
    credits = ["# Credits\n"]
    for uid in uids:
        try:
            meta = _get_json(f"https://api.sketchfab.com/v3/models/{uid}")
            lic = (meta.get("license") or {})
            dl = _get_json(f"https://api.sketchfab.com/v3/models/{uid}/download", {"Authorization": "Token " + token})
        except Exception as e:
            print("FAILED", uid, e); continue
        slug = re.sub(r"[^a-z0-9]+", "_", meta.get("name", uid).lower()).strip("_")[:40] + "_" + uid[:6]
        pick = dl.get("glb") or dl.get("gltf")
        ext = ".glb" if dl.get("glb") else ".zip"
        print("Downloading", meta.get("name"), f"({lic.get('label', '')})")
        if _fetch(pick["url"], os.path.join(stage, "sketchfab", slug + ext)):
            credits.append(f"- {meta.get('name')} by {(meta.get('user') or {}).get('displayName')} — {lic.get('label', '')} — {meta.get('viewerUrl')}")
    open(os.path.join(stage, "sketchfab", "CREDITS.md"), "w").write("\n".join(credits) + "\n")
    return _finish(stage, dest_name, "sketchfab")

def send_blendswap(ids, name="blendswap"):
    """Download Blend Swap blends by id (the number in blendswap.com/blend/<id>) using your account.
    Uses BLENDSWAP_COOKIE if set (copy the Cookie header from your logged-in browser), else signs in with
    BLENDSWAP_EMAIL and BLENDSWAP_PASSWORD. Only CC0 and CC-BY blends are kept."""
    import http.cookiejar, urllib.request, urllib.parse, html
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    ua = {"User-Agent": "Mozilla/5.0 (file-transfer)"}
    cookie = _secret("BLENDSWAP_COOKIE")
    def get(url, data=None, extra=None):
        h = dict(ua); h.update(extra or {})
        if cookie: h["Cookie"] = cookie
        return op.open(urllib.request.Request(url, data=data, headers=h), timeout=120)
    if not cookie:
        email, pw = _secret("BLENDSWAP_EMAIL"), _secret("BLENDSWAP_PASSWORD")
        if not (email and pw):
            print("Add BLENDSWAP_EMAIL and BLENDSWAP_PASSWORD (or BLENDSWAP_COOKIE) as Colab secrets first."); return
        page = get("https://blendswap.com/login").read().decode("utf-8", "ignore")
        form = next((f for f in re.findall(r"<form[^>]*>.*?</form>", page, re.S | re.I) if 'type="password"' in f), None)
        if not form:
            print("Couldn't find the login form; use BLENDSWAP_COOKIE instead."); return
        action = html.unescape(re.search(r'action="([^"]*)"', form).group(1) or "/login")
        fields = {}
        for inp in re.findall(r"<input[^>]*>", form, re.I):
            n = re.search(r'name="([^"]+)"', inp); t = re.search(r'type="([^"]+)"', inp); v = re.search(r'value="([^"]*)"', inp)
            if not n: continue
            t = (t.group(1) if t else "text").lower()
            if t == "password": fields[n.group(1)] = pw
            elif t in ("email",) or "email" in n.group(1).lower(): fields[n.group(1)] = email
            elif t in ("hidden", "checkbox") and v: fields[n.group(1)] = html.unescape(v.group(1))
        get(urllib.parse.urljoin("https://blendswap.com/login", action), urllib.parse.urlencode(fields).encode(),
            {"Content-Type": "application/x-www-form-urlencoded", "Referer": "https://blendswap.com/login"})
    dest_name, stage = _new_stage(name)
    credits = ["# Credits\n"]
    for bid in ids:
        page = get(f"https://blendswap.com/blend/{bid}").read().decode("utf-8", "ignore")
        title = html.unescape(re.search(r"<title>(.*?)</title>", page, re.S).group(1)).split(" - Free")[0].strip()
        lic = "CC-0" if re.search(r"CC-?0", page) else ("CC-BY" if re.search(r"CC-BY(?!-NC)", page) else "other")
        author = (re.search(r'/profile/\d+"[^>]*>\s*([^<]+)<', page) or [None, ""])[1].strip()
        if lic == "other":
            print("Skipping", bid, title, "(not CC0 or CC-BY)"); continue
        r = get(f"https://blendswap.com/blend/{bid}/download")
        if "text/html" in (r.headers.get("Content-Type") or ""):
            print("Login didn't work for", bid, "— try BLENDSWAP_COOKIE"); continue
        fname = re.search(r'filename="?([^";]+)', r.headers.get("Content-Disposition") or "")
        fname = fname.group(1) if fname else f"blend_{bid}.zip"
        os.makedirs(os.path.join(stage, "blendswap"), exist_ok=True)
        with open(os.path.join(stage, "blendswap", f"{bid}_{fname}"), "wb") as w: shutil.copyfileobj(r, w, 8 << 20)
        credits.append(f"- {title} by {author} — {lic} — https://blendswap.com/blend/{bid}")
        print("Got", bid, title, lic)
    open(os.path.join(stage, "blendswap", "CREDITS.md"), "w").write("\n".join(credits) + "\n")
    return _finish(stage, dest_name, "blendswap")


def _blender():
    """Blender 4.5 LTS for Linux, downloaded once per Colab session."""
    import urllib.request, glob
    found = glob.glob("/content/blender-4.5*/blender")
    if found: return found[0]
    idx = urllib.request.urlopen("https://download.blender.org/release/Blender4.5/").read().decode()
    vers = sorted(set(re.findall(r"blender-(4\.5\.\d+)-linux-x64\.tar\.xz", idx)), key=lambda v: [int(x) for x in v.split(".")])
    v = vers[-1]; tar = f"/content/blender-{v}.tar.xz"
    print("Downloading Blender", v, "...")
    run(f"wget -q -O {tar} https://download.blender.org/release/Blender4.5/blender-{v}-linux-x64.tar.xz")
    run(f"tar -xf {tar} -C /content && rm {tar}")
    return glob.glob("/content/blender-4.5*/blender")[0]

def render(OUTBOX_FOLDER, views=""):
    """Render the .blend Claude put in outbox/<OUTBOX_FOLDER> on Colab's GPU and send the PNGs back.
    In Colab pick Runtime > Change runtime type > T4 GPU first, or it falls back to the slow CPU."""
    folder = OUTBOX_FOLDER.replace("outbox/", "").strip("/")
    dest_name, stage = _new_stage(folder + "-renders")
    src = os.path.join(CLONE, "outbox", folder)
    jobs = os.path.join(WORK, "jobs", folder); os.makedirs(jobs, exist_ok=True)  # outside the clone, so nothing big gets committed
    blends = []
    mf = os.path.join(src, "manifest.json")
    for item in (json.load(open(mf))["files"] if os.path.exists(mf) else []):
        if not item["path"].endswith(".blend"): continue
        out = os.path.join(jobs, os.path.basename(item["path"]))
        with open(out, "wb") as w:
            for part in (item.get("parts") or [item["path"]]):
                with open(os.path.join(src, part), "rb") as r: shutil.copyfileobj(r, w)
        blends.append(out)
    if not blends:
        blends = [os.path.join(dp, f) for dp, _, fs in os.walk(src) for f in fs if f.endswith(".blend")]
    if not blends: raise RuntimeError("No .blend in outbox/" + folder)
    blender = _blender()
    for b in blends:
        out = os.path.join(stage, os.path.splitext(os.path.basename(b))[0])
        print("Rendering", os.path.basename(b), "...")
        p = subprocess.run([blender, "-b", b, "-P", os.path.join(CLONE, "tools", "render_job.py"), "--", out, views],
                           capture_output=True, text=True)
        for line in (p.stdout + p.stderr).splitlines():
            if line.startswith(("rendered", "GPU:", "Error", "Traceback")): print("  ", line)
    return _finish(stage, dest_name, "colab-render")


# ---------------------------------------------------------------- jobs that run on Colab (added for The Nights We Tell)
GODOT_VER = "4.4.1"


def _reassemble(OUTBOX_FOLDER):
    """Join split files from outbox/<folder> into /content/ft/jobs/<folder>, keeping their paths."""
    folder = OUTBOX_FOLDER.replace("outbox/", "").strip("/")
    src = os.path.join(CLONE, "outbox", folder)
    if not os.path.isdir(src):
        print("Downloading the outbox folder from GitHub ..."); clone()
    job = os.path.join(WORK, "jobs", folder); os.makedirs(job, exist_ok=True)
    mf = os.path.join(src, "manifest.json")
    items = json.load(open(mf))["files"] if os.path.exists(mf) else []
    for item in items:
        out = os.path.join(job, item["path"]); os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, "wb") as w:
            for part in (item.get("parts") or [item["path"]]):
                with open(os.path.join(src, part), "rb") as r: shutil.copyfileobj(r, w)
    return folder, job


def blender_job(OUTBOX_FOLDER, script, args="", gpu=True):
    """Run one of Claude's Blender scripts (from tools/ in the repo) on Colab, and send its output folder back.
    In args, {job} is the reassembled outbox folder and {out} is the folder that gets sent back.
    Example: blender_job("2026-12-06_nights-we-tell-slice", "export_game.py", "{job}/Chamber-v06-with-cast.blend {out} 2048")"""
    folder, job = _reassemble(OUTBOX_FOLDER)
    dest_name, stage = _new_stage(folder + "-" + os.path.splitext(script)[0])
    blender = _blender()
    env = dict(os.environ); env["GPU"] = "1" if gpu else ""
    cmd = [blender, "-b", "-P", os.path.join(CLONE, "tools", script), "--"] + args.format(job=job, out=stage).split()
    print("Running", script, "...")
    p = subprocess.run(cmd, capture_output=True, text=True, env=env)
    for line in (p.stdout + p.stderr).splitlines()[-40:]:
        if not line.startswith(("Fra:", "Info")): print("  ", line)
    return _finish(stage, dest_name, "colab-blender-job")


def _godot():
    """Godot editor binary and export templates, downloaded once per Colab session."""
    gd = os.path.join(WORK, "godot"); os.makedirs(gd, exist_ok=True)
    exe = os.path.join(gd, f"Godot_v{GODOT_VER}-stable_linux.x86_64")
    base = f"https://github.com/godotengine/godot/releases/download/{GODOT_VER}-stable/"
    if not os.path.exists(exe):
        run(["wget", "-q", base + f"Godot_v{GODOT_VER}-stable_linux.x86_64.zip", "-O", gd + "/g.zip"])
        run(["unzip", "-oq", gd + "/g.zip", "-d", gd]); os.chmod(exe, 0o755)
    tpl = os.path.expanduser(f"~/.local/share/godot/export_templates/{GODOT_VER}.stable")
    if not os.path.isdir(tpl):
        print("Downloading export templates (about 1 GB, Colab's internet, not yours) ...")
        run(["wget", "-q", base + f"Godot_v{GODOT_VER}-stable_export_templates.tpz", "-O", gd + "/t.zip"])
        run(["unzip", "-oq", gd + "/t.zip", "-d", gd])
        os.makedirs(os.path.dirname(tpl), exist_ok=True); shutil.move(os.path.join(gd, "templates"), tpl)
    return exe


def _godot_project(job):
    for dp, _, fs in os.walk(job):
        if "project.godot" in fs: return dp
    raise RuntimeError("No project.godot in the outbox folder")


def godot_build(OUTBOX_FOLDER, preset="Windows Desktop"):
    """Build the game from outbox/<folder> and put the zip in My Drive/file-transfer/builds/.
    preset: "Windows Desktop" or "Web". Nothing big goes through your connection."""
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    folder, job = _reassemble(OUTBOX_FOLDER); proj = _godot_project(job); exe = _godot()
    print("Importing assets ..."); subprocess.run([exe, "--headless", "--path", proj, "--import"], capture_output=True)
    sub = "web" if preset == "Web" else "windows"
    outdir = os.path.join(proj, "export", sub); os.makedirs(outdir, exist_ok=True)
    target = os.path.join(outdir, "index.html" if preset == "Web" else "TheNightsWeTell.exe")
    print("Exporting", preset, "...")
    p = subprocess.run([exe, "--headless", "--path", proj, "--export-release", preset, target], capture_output=True, text=True)
    for line in (p.stdout + p.stderr).splitlines()[-15:]: print("  ", line)
    dst = "/content/drive/MyDrive/file-transfer/builds"; os.makedirs(dst, exist_ok=True)
    zipbase = os.path.join(dst, f"{folder}-{sub}")
    shutil.make_archive(zipbase, "zip", outdir)
    print("Build saved to Drive:", zipbase + ".zip")
    return zipbase + ".zip"


def godot_movie(OUTBOX_FOLDER, seconds=240, fps=10, size="854x480"):
    """Play the game on autoplay and record it with Godot's movie maker. A small MP4 lands in
    My Drive/file-transfer/movies/, so you can watch progress without downloading the game."""
    from google.colab import drive as gdrive
    gdrive.mount("/content/drive")
    folder, job = _reassemble(OUTBOX_FOLDER); proj = _godot_project(job)
    print("Getting Godot ..."); exe = _godot()
    run(["bash", "-c", "which Xvfb >/dev/null || (apt-get -qq update && apt-get -qq install -y xvfb > /dev/null)"])
    print("Importing assets ..."); subprocess.run([exe, "--headless", "--path", proj, "--import"], capture_output=True)
    avi = os.path.join(WORK, f"{folder}.avi")
    frames = seconds * fps
    print(f"Recording {seconds} seconds of play at {size}, {fps} fps ({frames} frames). A progress line prints every 2 minutes.")
    w, h = size.split("x")
    gp = subprocess.Popen(["xvfb-run", "-a", "-s", f"-screen 0 {w}x{h}x24", exe, "--path", proj, "--rendering-driver", "opengl3",
                           "--resolution", size, "--write-movie", avi, "--fixed-fps", str(fps), "--quit-after", str(frames),
                           "--", "--autoplay", "--watch"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.time()
    while gp.poll() is None:
        time.sleep(120)
        mb = os.path.getsize(avi) // 1048576 if os.path.exists(avi) else 0
        print(f"  {int(time.time() - t0) // 60} min in, recording is {mb} MB so far", flush=True)
    dst = "/content/drive/MyDrive/file-transfer/movies"; os.makedirs(dst, exist_ok=True)
    mp4 = os.path.join(dst, f"{folder}.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", avi, "-vf", "scale=960:-2", "-c:v", "libx264", "-crf", "30", "-preset", "veryfast", mp4])
    print("Movie saved to Drive:", mp4, f"({os.path.getsize(mp4) // 1048576} MB)")
    return mp4
