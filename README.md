# file-transfer

A drop box for moving files between Yas and Claude when uploads don't work directly.

## Folders

- `inbox/` holds files Yas sends to Claude. One dated folder per transfer, like `inbox/2026-11-23_buddies-sets/`.
- `outbox/` holds files Claude sends back, in the same dated format.
- `tools/` holds the helpers.

Every transfer folder has a `manifest.json` listing each file, its size and its SHA-256, so the receiver can check nothing got lost. Files over 90 MB are split into `.part001`, `.part002`… because GitHub refuses files over 100 MB. `tools/reassemble.py` puts them back together.

## Send files to Claude

1. Open a blank notebook at https://colab.new
2. First time in each notebook: click the key icon in the left sidebar, add a secret named `GITHUB_TOKEN` with your fine-grained token, and switch on notebook access. Never paste the token into a cell.
3. Paste this cell, put your Drive folder link in the last line, and run it:

```python
import urllib.request
from google.colab import userdata
req = urllib.request.Request(
    "https://api.github.com/repos/freelancershowcase/file-transfer/contents/tools/colab_transfer.py",
    headers={"Authorization": "Bearer " + userdata.get("GITHUB_TOKEN"), "Accept": "application/vnd.github.raw"})
exec(urllib.request.urlopen(req).read().decode())

send("PASTE_DRIVE_FOLDER_LINK_HERE")
```

4. Colab asks you to sign in to Google once so it can read your Drive. At the end it prints a folder name like `inbox/2026-11-23_buddies-sets`. Send Claude that name.

## Get files from Claude

Use the same cell, but replace the last line with the folder name Claude gives you:

```python
get("2026-11-23_some-folder")
```

The files land in `My Drive/file-transfer/<folder name>`, with split files put back together and checked.

`transfer.ipynb` does the same with form fields. It only opens from GitHub if Colab's GitHub sign-in has access to this private repo, so the paste-in cell is the easier route.

## Token

Fine-grained token scoped to this repo only, with **Contents: read and write**. Nothing else is needed. If it expires, make a new one and replace the Colab secret.
