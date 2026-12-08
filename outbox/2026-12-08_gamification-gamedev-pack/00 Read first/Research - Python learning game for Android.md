# A game or gamified app for learning Python on Android

Research notes, 8 December 2026. Written for planning your own project: who is already doing this, what learners complain about, what the research says about gamification, how to run Python on a phone, and 12 ideas to react to.

How sure each claim is: lines with a source link were checked today. Lines marked [not checked] come from general knowledge and need a quick check before you rely on them.

## The short version

1. The market is full of short-lesson apps (Mimo, Sololearn, Enki, Coddy, Programiz). They all copy Duolingo: tiny lessons, XP, streaks, a subscription.
2. The games that teach programming well (Human Resource Machine, while True: learn(), The Farmer Was Replaced) either don't use Python or aren't on phones. The Farmer Was Replaced is the closest thing to what you describe, and it is PC only.
3. Learners keep raising the same problems: the sandbox isn't real Python, nothing works offline, typing code on a phone is painful, and they finish every lesson but still can't build anything.
4. The research on gamification says levels and progression help learning. Points, badges and leaderboards matter much less. Streaks keep people opening the app, which is a different thing from learning.
5. A story-driven, choice-based Python game on Android, with real Python, offline, and phone-friendly code input, is a real gap as far as I could find.

## 1. Who you'd be competing with

### Lesson apps

| App | Approach | Money | What people say |
|---|---|---|---|
| Mimo | Short lessons, XP, streaks, AI help, portfolio projects. Google Play Editor's Choice. | Free tier, Pro and Max plans. Web access needs Max. | Polished. Many reviews praise clear explanations. |
| Sololearn | 20+ languages, community, code playground, head-to-head coding battles. | Free basics, Pro about $48 to $80 a year. | Paywall complaints. One reviewer calls it "a game with coding elements". |
| Enki | AI coach builds a short daily workout. | Learn Mode about $39 to $60 a year. | Aimed at working professionals. |
| Coddy | Real code from the first lesson, markets itself as "Duolingo for coding", 18+ languages. | Free, cheap Pro (US $9.99 a year for its Python app). | Newer, pushing hard on price. |
| Programiz Learn Python | Python only. | Cheap one-off upgrade. | Budget pick. |
| Programming Hub | Run real examples. | Pro $6.99 a month. | Called "too basic" by advanced users. |
| Brilliant | Concepts through puzzles and visuals. | Subscription. | Good for understanding, no real coding environment. |
| Pydroid 3 | A Python editor, not a course. Rated 4.4. | Free with ads. | Where people go after the lesson apps. |
| Grasshopper (Google) | Puzzle-style JavaScript lessons. | Was free. | Shut down 15 June 2023 after 1.6 million installs. |

Sources: Coddy's comparison (https://coddy.tech/vs/best-coding-apps), Mimo's own comparisons (https://mimo.org/blog/coding-apps-for-beginners, https://mimo.org/blog/mimo-vs-sololearn), Play Store search results, Product Hunt reviews of Sololearn, Chrome Unboxed on Grasshopper. Mimo and Coddy each wrote their own comparison, so treat their rankings as marketing.

The Grasshopper shutdown matters for you in two ways. It showed demand (1.6 million installs for a free, puzzle-like app), and Google's exit left free beginner learners with fewer options.

### Games that teach programming

| Game | Platforms | Language | Notes |
|---|---|---|---|
| Human Resource Machine | Android ($4.99), iOS, PC, Switch | Visual, assembly-like commands | Rated 4.8 on Play. You automate an office worker. Teaches logic, not Python. |
| while True: learn() | Android ($3.49), iOS, PC, consoles | Prepared visual blocks, no typing | Machine-learning theme with a cat. Players complain about bugs. |
| The Farmer Was Replaced | PC only (Steam) | Python-like subset, saved as .py files | Overwhelmingly Positive, about 8,600 reviews. Continuous progression instead of levels. A tech tree unlocks new commands. |
| Bitburner | Free, PC and browser | JavaScript | Idle hacker game with real code. |
| AlgoRun | Android, iOS, free | Visual commands | Simple algorithm puzzles. |
| Rodocodo | Android, iOS, web | Kids' visual coding | For schools. |
| TIS-100, Exapunks, Shenzhen I/O | PC | Made-up assembly | For people who already like programming [not checked for mobile]. |
| CodeCombat | Browser | Python and JavaScript | Fantasy RPG where you type real code. Open source. |

The Farmer Was Replaced is worth studying closely. It proves people will pay for and love a calm, systems-based game where you write Python-like code. Its creator, Timon Herzog, is a solo developer. It has no phone version.

### Open-source learning apps (in this pack, so you can open them and see how they're built)

- Learn GDScript From Zero by GDQuest: a free app that teaches coding inside Godot. It's a Godot 4 project, so you can open it in your engine and see how lessons, code checking and the practice screen are put together. The closest technical model for you if you build in Godot.
- Hedy: Python taught in gradual levels, where the syntax gets stricter level by level. A good model for "fading" difficulty.
- futurecoder: a full Python course with built-in visual debuggers, free, no account.
- Rustlings and Git-it: small exercise apps people love. Look at how they give feedback.

## 2. Gaps: what learners say is missing

| Complaint | Evidence | What it means for your design |
|---|---|---|
| The sandbox isn't real Python, and nothing works offline | A developer who quit Mimo wrote that most apps run code in "a fake little sandbox" and are useless on a bus or in a dead zone (https://dev.to/xmadmaxdx/why-i-stopped-using-mimo-and-built-my-own-python-app-5dld). | Run real Python on the device (see section 5). This matters even more in Iran, with unstable internet. |
| Typing code on a phone is painful | Autocorrect fights syntax; commenters say you need the muscle memory of typing to really learn (SitePoint, AlgoCademy). | Don't make people type everything. Use tiles, blanks and a code keyboard (section 4). |
| Tutorial hell | Learners finish every guided exercise and still can't start their own project (dev.to roundup). | Every chapter should end with something the player built and can keep or share. |
| Game layer without learning | "Now it's just a game with coding elements" (Product Hunt, Sololearn). | The game mechanics must be the code. Points stuck on top of quizzes don't count. |
| Paywalls and subscriptions | Repeated in reviews of Sololearn and others. | A one-off price, or free with fair limits, would stand out. |
| Streak pressure | See section 3. | Keep a gentle habit tracker, but drop the guilt. |

## 3. What the research says about gamification

### Effect sizes

- Programming specifically: a 2023 multi-level meta-analysis of gamification in programming courses found a medium effect (Cohen's d = 0.4). The gain came mainly from levels. Points, badges, avatars and leaderboards didn't carry it. Costa, Computer Applications in Engineering Education. Free PDF: https://repositorio.iscte-iul.pt/bitstream/10071/29213/1/article_95533.pdf
- All education: Sailer and Homner (2020) found gamification helps learning, and that effects on behaviour were stronger when the design included game fiction (a story world) and social interaction. Competition combined with collaboration worked better than competition alone. https://link.springer.com/article/10.1007/s10648-019-09498-w
- Other meta-analyses: g = 0.46 in formal education (https://link.springer.com/10.1007/s11423-020-09807-z) and g = 0.82 across 41 studies (https://pmc.ncbi.nlm.nih.gov/articles/PMC10591086/), both open.
- Intrinsic motivation: only a small effect (g = 0.26 across 35 interventions). Gamification helps people do the work. It doesn't reliably make them love it. https://link.springer.com/article/10.1007/s11423-023-10337-7

What to take from it: build progression and story into the structure. Treat badges and leaderboards as decoration.

### Streaks

- A study in the Journal of Consumer Research found people start caring more about the streak than the activity, and people who break a streak are more likely to quit the platform entirely (summarised by The Decision Lab: https://thedecisionlab.com/insights/consumer-insights/streak-creep-the-perils-of-too-much-gamification).
- Mobbin studied 859 streak designs. Almost all count days opened, not learning. Duolingo itself found that lowering the bar to one lesson kept over 40% more people on a 7-day streak, which shows the streak protects itself more than the learning (https://mobbin.com/blog/streaks-are-about-losing-a-study-of-859-streak-designs).
- Duolingo openly says its streak uses loss aversion (https://blog.duolingo.com/how-duolingo-streak-builds-habit).

Here I disagree with copying the market. Every competitor uses a fear-based streak. A game that rewards progress in the story instead, and doesn't punish a missed day, is both kinder and a clearer point of difference. The case for streaks is that they do raise daily opens, and daily practice helps memory. A middle option: count weekly practice, with built-in rest days.

### Frameworks worth reading

- MDA (Mechanics, Dynamics, Aesthetics), Hunicke, LeBlanc and Zubek, 2004. Short and free: https://users.cs.northwestern.edu/~hunicke/MDA.pdf [not checked today]
- Self-Determination Theory: people stay motivated when they feel autonomy, competence and relatedness. Most gamification research uses it as the lens.
- Octalysis by Yu-kai Chou: 8 "core drives". Its split between "white hat" drives (meaning, creativity, mastery) and "black hat" drives (scarcity, loss, unpredictability) is a useful ethics check. Overview: https://yukaichou.com/gamification-examples/octalysis-complete-gamification-framework/ [not checked today]
- Player motivation models: Quantic Foundry (already in your 1001 Nights research).

## 4. Typing code on a phone

| Method | How it works | Evidence or example |
|---|---|---|
| Parsons problems | Drag mixed-up lines of real code into the right order (and indent them). | Systematic review: Ericson et al. 2022 (https://acris.aalto.fi/ws/portalfiles/portal/131069230/Parsons_Problems_and_Beyond_-_Systematic_Literature_Review_and_Empirical_Study_Designs_.pdf). Offering a Parsons version when students are stuck cut the time to solve write-code problems (ICER 2022, https://par.nsf.gov/servlets/purl/10432947). |
| Parsons plus "why" menus | After ordering the code, pick from a menu why it works. | PyKinetic, a mobile Python tutor from the University of Canterbury: effective, especially for beginners with low prior knowledge (Fabic, Mitrovic and Neshatian 2019). Thesis free at https://core.ac.uk/download/237503305.pdf |
| Fill in the blank | Real code with a gap; tap a token chip to fill it. | Used by Mimo and Sololearn. |
| Code keyboard | Extra row with `:` `()` `[]` `=` and indent/outdent keys, autocorrect off. | DataCamp's mobile app has one. |
| Blocks that turn into text | Start with blocks, show the Python text under them, then fade the blocks. | Common in kids' tools [not checked]. |

Suggested ladder for your game: read code, then reorder it (Parsons), then fill blanks, then write short lines with the code keyboard. Each new idea climbs the ladder again. The js-parsons library in this pack is open source and works in a web view.

## 5. How to run Python on Android

Android has no Python built in. The Python docs say the only way is to embed an interpreter inside your app (https://docs.python.org/using/android.html).

| Route | How | Good | Bad |
|---|---|---|---|
| A. Web app with Pyodide | Real CPython compiled to WebAssembly, running in the browser. Make it an installable web app (PWA) that caches itself for offline use, or wrap it as an Android app. | Real Python, works offline once cached, one codebase for Android, iOS and desktop. A demo of an installable offline PyScript app: https://www.github.com/jhanley-com/pyscript_pwa_demo_1. An iOS app built on Pyodide (Pyodios) reached the App Store in April 2026. | First load is heavy (tens of MB). Game feel depends on your web skills. |
| B. Godot game plus Pyodide in a web view | Godot draws the game; a web view plugin on Android (or JavaScriptBridge in a web export) runs the Python. | You stay in your engine. | Wiring Godot to a web view is fiddly [not checked: which Android web view plugins are current]. py4godot, the Python plugin for Godot, only works on Windows, Linux and Mac, not Android (https://godotengine.org/asset-library/asset/3234). |
| C. Your own mini-Python inside Godot | Write a small interpreter for a Python subset in GDScript, as The Farmer Was Replaced does with its own language. | Full control, tiny app, works offline, you decide what errors say. | Not real Python, and building an interpreter is real work. A subset of variables, if, for, while and functions is doable with an AI coding partner. |
| D. Native Android with Chaquopy | Android Studio app (Kotlin) with Python embedded. Starter app in this pack (chaquopy-console). | Real Python, native performance. | Means learning Android Studio and Kotlin. Farthest from your current tools. |
| E. Make the game in Python | Pyxel (retro engine, web export) or pygame via pygbag, which runs pygame games in a mobile browser. Both in this pack. | The whole thing is Python, good for your own learning. | Harder to make it feel like a polished mobile product. |

My recommendation, open to debate: prototype with route A or C. If the game is mostly story and puzzles, C in Godot keeps everything in one tool you know, and The Farmer Was Replaced shows a subset is enough. If "real Python" is your main selling point, go with A. B sounds like the best of both, but it's the most likely to eat weeks in plumbing.

Publishing: Google Play Console has not accepted developers based in Iran because of sanctions; Iranian stores such as Cafe Bazaar and Myket are the local route [not checked today]. If you register from the UAE, Play should be open to you.

## 6. Twelve ideas to react to

| # | Idea | Core loop | Code input | Hook | Gap it fills |
|---|---|---|---|---|---|
| 1 | Stories within stories | A storyteller survives by telling tales. Each nested tale is a function call, and the call stack is drawn as tales inside tales. Recursion becomes a story that tells itself. | Parsons, then blanks | Frame narrative as a visual model of the call stack | Story-driven Python on mobile. Links to your 1001 Nights research. |
| 2 | Kitchen tickets | Orders arrive; you write recipes as functions with ingredients as parameters; loops run the line. | Tiles, then code keyboard | Watching your function cook a full service | Visual mental model for functions and loops |
| 3 | Case files | A detective game where evidence is data. Filter logs with `if` and `for` to find the lie. Choices change who you accuse. | Blanks, then short lines | Detroit-style branching with consequences | Problem solving rather than syntax drills |
| 4 | The phone in the drawer | You find someone's old phone; its apps are broken Python scripts. Fix them to unlock messages and the story. | Code keyboard inside a fake phone OS | Diegetic UI: the phone you hold is the game | Learning that feels like a story, not a course |
| 5 | Pocket garden | A mobile, story-light take on The Farmer Was Replaced: automate a garden with real Python. | Tiles that turn into text | Calm automation, things keep growing | The Farmer Was Replaced has no phone version |
| 6 | Code to canvas | Python draws posters, patterns and type experiments. Each lesson ends with art you can export. | Fill in the blank with sliders for numbers | Shareable output | Designers learning Python; tutorial hell |
| 7 | Memory house | Variables are labelled boxes in rooms of a house; lists are shelves; watch them change line by line. | Read and predict, then edit | Python Tutor turned into a cosy space | Visual learners |
| 8 | Bug of the day | A daily five-minute broken snippet. Fix it, then pick why it was broken from a menu. | Parsons with "why" menus | Small daily habit without a guilt streak | Based directly on the PyKinetic evidence |
| 9 | Town of scripts | An idle game: automations you write keep running while you're away and grow a town. | Short lines | Your code works for you overnight | Idle loop with real code |
| 10 | Two-player relay | Two learners each write half a program to solve a shared puzzle. | Tiles | Collaboration instead of leaderboards | Research says social play plus collaboration helps |
| 11 | Persian-first Python | A beginner path with Persian explanations and English code. | Any | A large audience with few native options [not checked] | Local market gap, if it's real |
| 12 | Learn by modding | Start with a tiny finished game; each lesson changes one rule in its Python code. | Edit numbers, then logic | You break and fix a real game | Gets people past lessons and into their own projects |

## 7. Questions to untangle before you start

1. Who is it for first: you, absolute beginners in general, designers, or Persian speakers? Each one leads to a different first chapter.
2. Is "real Python" a must, or is a Python-like subset enough for version 1? This one decides your technical route.
3. Game first or app first? A game sells on story and feel; an app sells on curriculum and progress.
4. How much story can you write and draw alongside your other games (A Toast to Whom?, Room Service, The Nights We Tell)? Could this become a mechanic inside one of them instead of a new project?
5. What is the smallest thing you could test in two weeks? For example, one chapter of idea 1 or 8 with five Parsons puzzles, played by three beginners.

## Sources

All links appear next to the claims above. Main ones:

- Coddy, Best coding apps 2026: https://coddy.tech/vs/best-coding-apps
- Mimo blog comparisons: https://mimo.org/blog/coding-apps-for-beginners and https://mimo.org/blog/mimo-vs-sololearn
- Why I stopped using Mimo: https://dev.to/xmadmaxdx/why-i-stopped-using-mimo-and-built-my-own-python-app-5dld
- Grasshopper shutdown: https://chromeunboxed.com/google-shutting-down-grasshopper-coding-app
- The Farmer Was Replaced on Steam: https://store.steampowered.com/app/2060160/The_Farmer_Was_Replaced/
- Human Resource Machine and while True: learn() on Android: https://www.bluestacks.com/blog/bluestacks-roundups/top-programmers-android-games-en.html
- Costa 2023 meta-analysis: https://repositorio.iscte-iul.pt/bitstream/10071/29213/1/article_95533.pdf
- Sailer and Homner 2020: https://link.springer.com/article/10.1007/s10648-019-09498-w
- Streak research summary: https://thedecisionlab.com/insights/consumer-insights/streak-creep-the-perils-of-too-much-gamification
- Mobbin streak study: https://mobbin.com/blog/streaks-are-about-losing-a-study-of-859-streak-designs
- Parsons problems review: https://acris.aalto.fi/ws/portalfiles/portal/131069230/Parsons_Problems_and_Beyond_-_Systematic_Literature_Review_and_Empirical_Study_Designs_.pdf
- PyKinetic thesis: https://core.ac.uk/download/237503305.pdf
- Python on Android (official docs): https://docs.python.org/using/android.html
- py4godot: https://godotengine.org/asset-library/asset/3234
- Offline PyScript app demo: https://www.github.com/jhanley-com/pyscript_pwa_demo_1
