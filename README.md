# file-transfer

A drop box for moving files between Yas and Claude when uploads don't work directly.

## Folders

- `inbox/` holds files Yas sends to Claude. One dated folder per transfer, like `inbox/2026-11-23_buddies-sets/`.
- `outbox/` holds files Claude sends back, in the same dated format.
- `tools/` holds the helpers.

Every transfer folder has a `manifest.json` listing each file, its size and its SHA-256, so the receiver can check nothing got lost. Files over 90 MB are split into `.part001`, `.part002`… because GitHub refuses files over 100 MB. `tools/reassemble.py` puts them back together.

## Send files to Claude

1. Open `transfer.ipynb` in Colab: https://colab.research.google.com/github/freelancershowcase/file-transfer/blob/main/transfer.ipynb
2. First time only: click the key icon in the left sidebar, add a secret named `GITHUB_TOKEN` with your fine-grained token, and switch on notebook access. Never paste the token into a cell.
3. In section 1, paste the Drive folder link, then Runtime › Run all.
4. Tell Claude the folder name it prints at the end.

## Get files from Claude

Claude pushes to `outbox/` and gives you the folder name. In section 2 of the same notebook, type that name and run it. The files land in `My Drive/file-transfer/<folder name>`, already put back together.

## Token

Fine-grained token scoped to this repo only, with **Contents: read and write**. Nothing else is needed. If it expires, make a new one and replace the Colab secret.
