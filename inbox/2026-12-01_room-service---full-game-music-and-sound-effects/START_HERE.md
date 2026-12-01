# Room Service | Full-game audio library

The pack contains 280 audio files across seven nights: 29 score cues, eight music stems, 217 one-shot effects, 15 cooking loops and 11 ambience loops. Every file was decoded and loaded in a clean Godot 4.7.2 test project.

Original score and designed sound effects for the seven-night story. Every cue, loop and variation is a separate audio file. This is an audio delivery for editing and integration. The current Godot project uses its existing Night One audio.

## Open the pack

| Folder | Contents |
| --- | --- |
| `Music/` | One folder per night with a work loop, an after-hours loop and scene or ending cues. Nights 1, 3, 6 and 7 include separate after-hours motif and harmony stems. |
| `Sound_Effects/Cooking/` | Three subfolders for prep, heat and tools, and plating and dessert. Repeat-heavy sounds have alternate takes. |
| `Sound_Effects/Cooking_Loops/` | Frying, oil bath, poach, simmer, boil, gas, steam, oven, fan and sink beds. |
| `Sound_Effects/Ambience/` | Kitchen tones, fridge, corridor, levante wind, port, Tangier traffic and radio hiss. |
| `Sound_Effects/Hotel/`, `Lift_and_Phone/`, `Port/` | Physical story clues, lift and handset mechanics, printer, message cues, radio idents and separate ferry horns. |
| `Audio_Asset_Index.csv` and `.json` | Every asset with cue ID, path, suggested bus gain, scene, type, duration, channels, loop flag and measured audio levels. Paths are relative to this folder. |
| [Story_Cue_Sheet.md](Story_Cue_Sheet.md) | Spotting by scripted scene, including cue timing, placement and branch notes. Contains story spoilers. |
| [Godot_Audio_Mapping.md](Godot_Audio_Mapping.md) | Event-by-event mapping from the current cooking controls, suggested mixing rules and loop setup. |

The music and ambience loops are 44.1 kHz Ogg Vorbis. Foley is 44.1 kHz 16-bit PCM mono WAV, ready for spatial placement. Stereo cues are identified in the index. Set loop playback explicitly when importing or loading OGGs flagged as loops. Play foley and transitions once. The two optional stems for a cue replace its stereo mix when used; they start together with the same gain reference. Only the paired stems are intended to play in phase.

The score uses original composition rendered with the TimGM6mb instrument bank. The kitchen, hotel and port sounds were digitally designed. The contact and material give each sound its identity. Close-up foils, grains and bubbles are slightly emphasized so the player can read a change in the food. Use the index’s suggested levels as a starting mix and confirm by ear in the game.

Voice recordings are a separate production pass. The pack provides the phone and radio signal surroundings and the timing notes for the authored lines.

[Seven-night chapter scripts](https://drive.google.com/drive/folders/1Eot14vKPHjKKRa4E79-rOHp5isIpy2TJ) · [Current Episode One build](https://drive.google.com/drive/folders/1qNay57hYYiKXSj3Rs0lv5TIPJTE3Ac5d)
