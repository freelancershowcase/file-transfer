# Python learning pack

Downloaded 8 December 2026. 45 free resources, all open-licensed or published free by their authors. Everything here works offline once you have Python installed.

Zips are whole GitHub projects with the git history removed. Unzip one when you get to it.

## Map of the pack

```
00 Read first ............ books and slides you can open right now (PDF, HTML)
   |
   +-- 01 Courses ........ step-by-step lessons with exercises
   +-- 02 Books .......... full book sources, notebooks and code
   +-- 03 Visual ......... cheat sheets, turtle drawing, Thonny editor
   |
   +-- 04 Learn by playing ... robot game, small games to read and change
   +-- 05 Make games ......... Pygame Zero, Pygame, Arcade
   |
   +-- 06 Practice ....... exercises and project ideas
   +-- 07 Big lists ...... curated lists to explore later
```

Think of it as a building. 00 to 03 is the foundation, 04 and 05 are the rooms where you play, 06 and 07 are the roof you add once the rest stands.

## Setup, once

1. Install Python 3 from python.org (Windows: tick "Add python.exe to PATH" on the first screen).
2. Install Thonny, a beginner editor that shows your variables and steps through code line by line. Either get the installer from thonny.org, which comes with its own Python, or install the file in folder 03: open a terminal in that folder and run `pip install thonny-5.0.1-py3-none-any.whl`, then `thonny`.
3. For games later: `pip install pgzero` and `pip install pygame-ce`.

## Suggested path for a visual learner

| Step | Weeks | Use | Why |
|---|---|---|---|
| 1 | 1 | 04 Reeborgs World: unzip, open `reeborg_offline.html` in a browser | You move a robot with Python. Loops and if-statements become something you see. |
| 2 | 1 | 03 Turtle drawing tutorial, in Thonny | Code draws shapes, so every mistake is visible. |
| 3 | 2 to 4 | 01 30 Days of Python, with 00 Python Crash Course cheat sheets printed next to you | One short illustrated lesson a day. |
| 4 | alongside 3 | 00 Python for Everybody book and lecture slides | Slides are diagram-heavy. The book explains the same chapters in plain English. |
| 5 | 2 | 04 Free Python Games and Small text games | Open a game (snake, pong, tic-tac-toe), change one number, run it, see what changed. |
| 6 | 2 | 05 Pygame Zero, then Clear Code Ultimate Pygame intro | Your first game from scratch. Close to how you think in Godot. |
| 7 | ongoing | 06 100 Python exercises and Exercism | Short drills to make it stick. |
| 8 | later | 00 Think Python notebooks, 01 Practical Python | Deeper understanding once the basics feel normal. |

## What is in each folder

### 00 Read first
- Python for Everybody - book.pdf: Charles Severance's free textbook. Very beginner friendly.
- Python for Everybody - lecture slides.zip: the slides for every chapter as PDFs.
- A Byte of Python - book.html: short classic beginner book. Opens in any browser, no internet needed.
- 100 Page Python Intro - book.html: compact intro by Sundeep Agarwal. Exercises are in folder 02.
- Python Crash Course - cheat sheets.pdf: colour cheat sheets for every topic. Good to print.
- Think Python - glossary by chapter.pdf
- Think Python 3rd edition - full book as notebooks.zip: the whole book as Jupyter notebooks, so you can run each example.

### 01 Courses
- 30 Days of Python: one illustrated lesson per day with exercises.
- Learn Python playground: small files, each one teaches one idea and has tests to check yourself.
- Akuli Python tutorial: a gentle text tutorial.
- Learn Python 3 notebooks: topic notebooks with exercises.
- Practical Python - David Beazley: a real course used to train programmers. Do it after the basics.
- Complete Python 3 Bootcamp notebooks: the notebooks from a popular video course.
- Python for Everybody - code files: example code for the book in folder 00.

### 02 Books
Book sources and code: Think Python (2nd and 3rd editions), A Byte of Python, 100 Page Python Intro with exercises, Whirlwind Tour of Python, The Hitchhikers Guide to Python, code for Automate the Boring Stuff, code for Cracking Codes with Python.

### 03 Visual and cheat sheets
- Comprehensive Python cheatsheet: everything on one long page. Open `index.html`.
- Python Crash Course 3rd edition: code for every chapter plus colour and black-and-white cheat sheets.
- Turtle drawing tutorial
- Python is cool: short tricks with pictures.
- Thonny editor (the .whl file, see setup).

### 04 Learn by playing
- Reeborgs World: robot puzzle game. Open `reeborg_offline.html`.
- Free Python Games: snake, pong, maze, memory and more, each a short file written for learners. Run with `python -m freegames.snake` after `pip install freegames`, or open the files in Thonny.
- Big Book of Small Python Projects: 81 small games and toys by Al Sweigart.
- Small text games: more of Al Sweigart's short games.
- Exercism Python exercises: practice problems with tests.

### 05 Make games
- Pygame Zero: the easiest way to make a game in Python. See the `examples` and `doc` folders.
- Ultimate Pygame intro - Clear Code: code for the well-known YouTube tutorial (a runner game).
- KidsCanCode Pygame tutorials: platformer, shooter and tile-map games built step by step.
- Python Arcade - docs and examples: another game library with good tutorials in `doc`.

### 06 Practice and projects
100 Python exercises with answers, Interactive coding challenges, Python mini projects, Project ideas list, Project based learning list, Build your own X, WTF Python (surprising things Python does).

### 07 Big lists and roadmaps
Awesome Python, Awesome Python applications, OSSU free computer science degree.

## Online only

These work in a browser and can't be downloaded. I didn't check them today, and some US sites block Iranian connections or need a VPN.

- Python Tutor, pythontutor.com: paste code and watch every variable and arrow move. The best visual tool there is. No account.
- futurecoder.io: free interactive course with built-in visual debuggers. No account needed.
- CodeCombat (codecombat.com) and CheckiO (checkio.org): coding games with free levels.
- Codewars and exercism.org: practice with other people's solutions to compare.
- CS50's Introduction to Programming with Python (cs50.harvard.edu/python): free Harvard course with videos.
- Kaggle Learn Python: short free lessons, needs a Google account.
- roadmap.sh/python: a visual map of what to learn in what order.
- YouTube: Corey Schafer, Clear Code, Bro Code.

## Licences

Each zip keeps its project's LICENSE file. Most are MIT or Creative Commons. Some Creative Commons ones (Think Python, Python for Everybody) don't allow commercial use: fine for learning, but don't resell them.
