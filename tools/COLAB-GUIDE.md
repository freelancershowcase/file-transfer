# Colab guide for Yas

Colab is a computer in Google's data centre with fast internet and, if you ask for it, a GPU. Everything heavy can happen there. Only the result you want to look at has to come down your connection, and most results land in your Google Drive, where you can open them on your phone or let Drive sync them overnight.

## Every session

1. Open the transfer notebook.
2. For GPU jobs: Runtime > Change runtime type > T4 GPU.
3. Run the paste-in cell. It loads `tools/colab_transfer.py` from the repo, so new tools I add appear without you changing anything.

## The commands

| What you want | Run this | Where the result goes |
| --- | --- | --- |
| Send me files from your Drive | `send("drive folder link")` | the repo, for me |
| Put my files in your Drive | `get("2026-12-06_cast-and-room-v06")` | My Drive/file-transfer/ |
| Render characters or shots on the GPU | `render("outbox folder name")` | the repo, for me (PNGs) |
| Run one of my Blender scripts | `blender_job("outbox folder", "script.py", "{job}/file.blend {out}")` | the repo, for me |
| Build the game to play | `godot_build("2026-12-06_nights-we-tell-slice", "Windows Desktop")` | My Drive/file-transfer/builds/ |
| Build the game for a browser | `godot_build("2026-12-06_nights-we-tell-slice", "Web")` | My Drive/file-transfer/builds/ |
| Watch the game without downloading it | `godot_movie("2026-12-06_nights-we-tell-slice")` | My Drive/file-transfer/movies/ (small MP4) |

After `render`, `blender_job`, `send` and anything else that says "the repo", send me the folder name it prints.

## What to use when your internet is bad

- Watch progress as a movie. `godot_movie` plays the game on autoplay at reading speed and records it. The MP4 is about 20 to 40 MB, and you can stream it from Drive on your phone.
- Look at renders, not files. `render` sends back PNGs a few MB each. The .blend and .glb files stay in the cloud until you really need them.
- Let Drive do the downloading. Builds and big files go to My Drive. If Drive for desktop is installed, mark the folder "Available offline" before you sleep.
- Never paste the GitHub token into a cell. It lives in Colab's secrets as `GITHUB_TOKEN`.

## What Colab is good at for this game

- GPU rendering of characters and room shots (Cycles), about 10 to 20 times faster than my machine.
- Baking materials to textures for Godot (`export_game.py`), which needs the GPU for high resolution.
- Building the Godot game for Windows or the web, including the 1 GB of export templates that would take hours on your line.
- Recording playthrough videos of the game.
- Long jobs: a Colab session can run a job for up to about 12 hours while you do something else. Keep the tab open.

## Limits

- A free session ends after some idle time or about 12 hours, and anything not saved to Drive or the repo is gone.
- The T4 GPU is shared. Some days Colab says no GPU is available; try again later or run on CPU (slower).
- Playing the game still needs the build on your computer, about 150 to 250 MB. The movie is the low-bandwidth way to review it.
