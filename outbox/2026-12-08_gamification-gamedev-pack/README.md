# Gamification and game dev pack

Downloaded 8 December 2026, for planning a game or gamified app that teaches Python on Android. Pairs with the Python learning pack (2026-12-08_python-learning-pack).

Start with the research file in folder 00. It covers competitors, learner complaints, gamification evidence, ways to run Python on a phone, 12 ideas and the questions to settle first. The .html version opens in any browser; the .md version opens in any text editor or Obsidian.

## Map

```
00 Read first ............ research report, Game Programming Patterns (free book)
   |
   +-- 01 Learning apps to study ..... open-source apps that already teach code
   +-- 02 Code input on phones ....... Parsons puzzle library
   +-- 03 Python on Android and web .. ways to actually run Python on a phone
   |
   +-- 04 Story and dialogue tools ... for a story-driven game
   +-- 05 Game ideas and code ........ 100 classic small games in Python and more
   +-- 06 Big lists .................. curated lists to explore later
```

## What is in each folder

### 00 Read first
- Research - Python learning game for Android (.html and .md)
- Game Programming Patterns - full book.zip: Robert Nystrom's free book on how game code is structured. Unzip and open `html/index.html`. Licence CC BY-NC-ND: fine to read and share unchanged, not to sell.

### 01 Learning apps to study
- Learn GDScript From Zero: GDQuest's free coding course, built as a Godot 4 app. Open `project.godot` in Godot 4.7 or later. Look at `course/` for how lessons are written and `script_checking/` for how it checks the learner's code. The closest model for your project if you build in Godot.
- Hedy: teaches Python in levels that get stricter one at a time. See `content/` for the level texts and `grammars-Total/` for how each level's language is defined.
- futurecoder: a full Python course with built-in visual debuggers. See `core/chapters` for lessons.
- Rustlings and Git-it: two small exercise apps people love. Worth copying for how they give feedback after each step.
- Reeborg's World, the robot game, is already in the Python pack.

### 02 Code input on phones
- js-parsons: the open-source library for drag-to-order code puzzles. Open `examples/` in a browser to try it.

### 03 Python on Android and web
- Chaquopy console: a starter Android Studio app that runs Python.
- BeeWare Briefcase template: the template behind BeeWare's Python-to-Android packaging.
- pygbag: runs pygame games in a browser, including on phones.
- Pyxel: a small retro game engine in Python with web export. Try `python/pyxel/examples` first.
- py4godot examples: Python inside Godot. Works on Windows, Linux and Mac only, not Android, so it's useful for tools and prototypes, not for the phone build.

### 04 Story and dialogue tools
- ink: inkle's scripting language for branching stories (used in 80 Days and Heaven's Vault).
- Dialogic and Godot Dialogue Manager: the two main dialogue systems for Godot.
- Godot Open RPG: GDQuest's open project showing how a story game in Godot is structured.

### 05 Game ideas and code
- BASIC Computer Games: the 1978 book's 100+ small games, ported to Python and other languages. Each folder is one game, so they work as quick ideas for puzzles.
- Game Programming Patterns code samples.

### 06 Big lists
Games that teach coding (useful as a competitor list), Awesome Godot, Magic tools, GameDev resources, Awesome gamedev (free tools and assets), Open source games, Learn to program.

## What I couldn't download

My workspace can only reach GitHub and the Python package site, so these are links only. I haven't checked any of them from Iran.

- The Farmer Was Replaced (Steam, PC): play it if you can. It's the closest existing game to this idea.
- Human Resource Machine and while True: learn() on Google Play.
- GDC Vault free talks (gdcvault.com/free) and the Game Maker's Toolkit YouTube channel.
- Octalysis framework overview: yukaichou.com
- MDA paper: users.cs.northwestern.edu/~hunicke/MDA.pdf
- Learn GDScript From Zero in the browser: gdquest.github.io/learn-gdscript

## Licences

Each zip keeps its project's LICENSE file. Most are MIT. Hedy is EUPL 1.2. Check the licence before reusing any code or art in something you sell.
