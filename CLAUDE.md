# Notes for Claude

This repo is Yas's file drop box. Uploads from her side often fail, so she sends files through Colab using the paste-in cell in the README, which loads `tools/colab_transfer.py` (`send()` / `get()`).

- Receiving: she gives a folder name like `inbox/2026-11-23_buddies-sets`. Pull, then run `python tools/reassemble.py <folder> <output_dir>` to rebuild split files and verify every SHA-256 against `manifest.json`.
- Sending back: put files in `outbox/<YYYY-MM-DD>_<short-name>/` with a `manifest.json` in the same format (path, bytes, sha256, optional parts). Split anything over 90 MB into `.part001`, `.part002`… Then tell her the folder name; section 2 of the notebook copies it to `My Drive/file-transfer/`.
- Never commit tokens, font files with unclear licences, or anything unrelated to a transfer.
