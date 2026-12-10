# deepseek-handoff

Goal: make a vertical Roblox-style story Short in Blender in our exact style. Read these in order. Do not skip.

| # | File | Time | Why |
|---|---|---|---|
| 1 | `STYLE.md` | 5 min | The look, the camera, the audio, the captions. Binding. |
| 2 | `MISTAKES.md` | 3 min | Top 8 mistakes + the 15-item pre-render checklist. |
| 3 | `hello_scene.py` + `refs/hello_scene.jpg` | 5 min | Smallest correct scene: 2 characters, pose, face, sun, bloom, warm-ups, still. Run it first. |
| 4 | `chars_v2.py` | skim | Character kit. Build EVERY person with `build_character`. Never model a face yourself. |
| 5 | `WORKED_EXAMPLE.md` | 15 min | One real finished video (214t_town3, 31.4 s), every step as one command or one file. |
| 6 | `refs/` | 2 min | What correct frames look like. Match this quality. |

## First run (5 minutes)
```
blender -b --factory-startup --python hello_scene.py -- out.png 540x960 16
```
Expect `HELLO_SCENE OK out.png`. Compare with `refs/hello_scene.jpg` (rendered with the defaults: 1080x1920, 32 samples, Blender 5.2.3, about 70 s on a laptop GPU/CPU).
Face check: `blender -b --factory-startup --python chars_v2.py -- audit` must print `AUDIT OK`.

## Layout
```
README.md  STYLE.md  MISTAKES.md  WORKED_EXAMPLE.md
chars_v2.py          character kit (bpy only, standalone)
hello_scene.py       tested minimal scene
example/             real files of video 214t_town3 (script, word timings, first 12 plan shots, captions style, gates)
code/                the real renderer + plan + assembly scripts used for 214t_town3 (paths replaced by <PROJECT_ROOT>)
refs/                reference stills (<=200 KB each)
```

## Not included (on purpose)
No video, audio, music, fonts, sound effects or .blend files. Where a step needs one, WORKED_EXAMPLE.md says what to use instead.
The real video used an imported Roblox R6 rig (`r6_work.blend`, binary). Use `chars_v2.py` instead: it is the newer, better character kit.
