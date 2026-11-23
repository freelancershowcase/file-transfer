"""Rebuild files that were split into .partNNN chunks and check them against manifest.json.

Usage: python tools/reassemble.py inbox/2026-11-23_buddies-sets [output_dir]
Without output_dir, rebuilt files are written next to their parts.
"""
import hashlib, json, os, shutil, sys

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()

def main(folder, out=None):
    manifest = json.load(open(os.path.join(folder, "manifest.json")))
    bad = 0
    for item in manifest["files"]:
        target = os.path.join(out or folder, item["path"])
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if item.get("parts"):
            with open(target, "wb") as w:
                for part in item["parts"]:
                    with open(os.path.join(folder, part), "rb") as r:
                        shutil.copyfileobj(r, w)
        elif out:
            shutil.copy2(os.path.join(folder, item["path"]), target)
        ok = sha256(target) == item["sha256"]
        bad += not ok
        print(("ok   " if ok else "BAD  ") + item["path"])
    print(f"{len(manifest['files']) - bad} of {len(manifest['files'])} files verified")
    return bad == 0

if __name__ == "__main__":
    sys.exit(0 if main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) else 1)
