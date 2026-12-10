# Worked example: 214t_town3 "My Town Right Now vs. My Town If You Help" (31.4 s, published)

Real files are in `example/` and `code/`. Paths are relative to the project root. `[UNVERIFIED]` = the exact command was not recorded; the value given is our best reconstruction.
Our original used an imported Roblox R6 rig (`anim_work/r6_work.blend`, not included). You: build people with `chars_v2.py` instead; everything else is the same.

## A. Script and voice

**1.** Create `videos/214t_town3/script.txt` (verbatim, 134 words; copy in `example/script.txt`):
```
This is my town right now. One road, one tree, and me.
And this is my town if you help me. Rollercoasters, pools, a whole skyline.
Here's how it works. Every follow plants a brand new house, with your name on the door.
Every like turns on a light, so nobody's window is ever dark.
Every share builds a road to your best friend's house, so you can walk over in your pajamas.
Every comment picks the next build. A skate park? A castle? A gym, so we can huss! Huss! Huss!
At one thousand, we get a beach with a giant slide.
At ten thousand, a stadium, with all your names on the seats.
Right now, it's just me and this tree. And the tree doesn't talk much.
Follow to join my town!
```
(For new videos add repost to the call-to-action list: rule added after this video.)

**2.** Script gate: `python studio_work/system/pipe.py script videos/214t_town3` -> `example/gate_script.json` (pass; est 29.8 s; one warning "weak callback", allowed for town videos).

**3.** Narration (local TTS, Chatterbox zero-shot voice clone + faster-whisper word timing):
```
cd videos/214t_town3 && OMP_NUM_THREADS=2 NARR_SPEED=1.7 python ../../narrate_local.py "$(cat script.txt)" narration.mp3 --voice clone
```
Settings inside narrate_local.py: exaggeration 0.5, cfg 0.3, temperature 0.8, 3 takes per chunk (best by whisper WER), chunks <= 180 chars, 0.15 s between chunks, 0.3 s after each sentence, then sped up 1.7x (pitch rises), -16 LUFS, -1.5 dBFS limit. Word times: faster-whisper small.en aligned onto the script words.
[UNVERIFIED] result.json says this video was then slowed 0.95x with 0.26 s sentence pauses to land at 31 s; the exact command is not recorded. You may use any clear young male TTS voice; what matters is pace 4.3-5.0 words/s and the word file in step 5.

**4.** Tighten gaps (gaps > 0.15 s cut to 0.15 s, after commas 0.08 s, first word moved to 0.00 s; keeps `narration.raw.*`):
```
python studio_work/audio.py tighten videos/214t_town3        # code/audio_tighten.py, function tighten()
```

**5.** Word timing file `narration.words.json` = `[[word, start_s, end_s], ...]`, script tokens with punctuation. First entries (full file: `example/narration.words.json`):
```
[["This", 0.0, 0.114], ["is", 0.114, 0.211], ["my", 0.211, 0.373], ["town", 0.373, 0.632], ["right", 0.632, 0.794], ["now.", 0.794, 1.068], ...]
```
Result: 134 words, 31.4 s, 4.29 words/s.

## B. Shot plan

**6.** Build the plan from the word times (shot starts = word times via `at("word")`):
```
python anim_work/bs/plan214t3.py videos/214t_town3        # code/bs/plan214t3.py -> bplan.json + capstyle.json
```
**7.** `bplan.json`: header (people, looks, lights) + 28 shots. Header + first 12 shots verbatim: `example/bplan_first12.json`. Shot fields: `t` start s, `light` preset, `cam.at` target (xyz or "Mayor.head"), `cam.fill` world units visible across the frame at the target (distance = fill x lens / 36), `az`/`el` degrees around the target, `lens` mm, `move` spiral|in|out|orbit+|rise|track (no move = static), `cast[]` = c character, p xy, yaw, a animation clip, f face, `show[]` = set pieces visible.

| shot | t (s) | light | cam move, lens | cast (anim, face) | shows |
|---|---|---|---|---|---|
| s01 | 0.000 | gold | spiral from 27 m, 30 mm | Mayor (wave, happy) | MY TOWN letters, 3 empty lots |
| s02 | 1.296 | dawn | track, 22 | - | MY TOWN |
| s03 | 1.882 | dawn | rise, 24 | - | MY TOWN |
| s04 | 2.338 | dawn | in on Mayor.head, 40 | Mayor (shrug, grin) | MY TOWN (face close-up by 3 s) |
| s05 | 2.903 | day | orbit+, 22 | - | 20 houses, coaster, pools, city, statue |
| s06 | 4.473 | day | in, 24 | - | full town |
| s07 | 4.962 | day | orbit+, 24 | - | full town |
| s08 | 5.322 | day | rise, 24 | - | full town |
| s09 | 6.097 | dawn | in, 28 | Mayor (present_t, happy) | 3 lots |
| s10 | 6.985 | day | in, 24 | Mayor (cheer_t, happy) | - |
| s11 | 8.459 | day | in, 42 | - | house5 |
| s12 | 9.704 | glow | in, 26 | - | house5 + its YOUR NAME plate |

Shot 1 verbatim:
```json
{"id": "s01", "t": 0.0, "set": "town", "light": "gold_t", "cam": {"at": [0.0, -3.0, 4.4], "fill": 14, "az": 0, "el": 8, "lens": 30, "move": "spiral", "center": [10.2, -3.0], "R0": 10.2, "h0": 27.0, "ground": 0.0, "lens0": 28, "drift": 2.5, "lookp": 0.05, "cands": [[12.0, -3.0], [10.2, -1.0]]}, "cast": [{"c": "Mayor", "p": [0.0, -3.0], "yaw": -90, "a": "wave", "f": "happy", "talk": 0}], "show": ["board.mytown", "lot1", "lot2", "lot3"], "ex": 0.35, "sky": "dawn", "amb": "amb/birds_dawn"}
```

## C. Render (Blender 5.2.3, headless)

**8.** Preview: one mid-shot still per shot, look at all 28 before the full render:
```
blender -b anim_work/r6_work.blend --python anim_work/bshort.py -- videos/214t_town3 preview 540x960 4      # -> bprev/s01.jpg ...
```
Args after `--`: video dir, mode (preview | bench = 10 timed frames | full | probe | save), resolution WxH, EEVEE samples (default 4). bshort.py execs the plan's `ext` files (`ext212t.py`, `ext214t3.py`: town set, houses, lamps, letters) before building shots.

**9.** Full render, resumable (frames that exist are skipped; rerun until all frames exist):
```
BS_STEP=2 blender -b anim_work/r6_work.blend --python anim_work/bshort.py -- videos/214t_town3 full 1080x1920 > full_r1.log
```
Our log: run 1 rendered 943/943 frames in 1313 s, run 2 confirmed 943/943. [UNVERIFIED] BS_STEP=2 renders every other frame; the odd frames were filled by frame interpolation to 1885 frames before assembly (tool not recorded); samples not recorded (default 4). You: use `BS_STEP=1` (all 1885 frames) and 16 samples; no interpolation needed.

**10.** Render settings set by bshort.py (code/bshort.py lines ~1414-1446): engine `BLENDER_EEVEE` (5.x) / `BLENDER_EEVEE_NEXT` (4.2-4.5); `taa_render_samples` = arg; 1080x1920 at 100%; fps 60; frames 0..round(narration_s x 60)-1; view transform Standard, look None; JPEG quality 92 to `bframes/f_####.jpg`; shadows on, shadow pool 1024; compositor Glare node Type Bloom, Quality Medium, Threshold 0.9, Size 0.35, Strength 0.8. Warm-up: render 2 throwaway frames first (as in `hello_scene.py`). [UNVERIFIED] bshort full mode has no explicit warm-up; check f_0000-f_0002 for rainbow bloom and delete/re-render them if bad.

## D. Sound, captions, assembly

**11.** Sound plan (CC0 library from LaSonotheque/BigSoundBank, "Réalisme" category only; not included):
```
python anim_work/bs/sfxplan.py videos/214t_town3      # reads bplan.json, words, capstyle.json, sfx_extra.json -> sfx.json
```
Hand-placed extras: `example/sfx_extra.json` (e.g. 0.00 cine/boom_02 vol 0.75 "hit on frame 0"; 1.296 amb/wind 0.3; 2.903 crowd/teens_cheer 0.4). Result: voice -17.2 dB, 6 ambience beds (birds_dawn / country_morning), 35 cues = 1 spot effect per 1.1 s, motif magic/musicbox_do, whoosh on 74% of cuts, music drop 29.70-30.13 s before the last line.

**12.** Caption style `capstyle.json` (`example/capstyle.json`):
```json
{"red": ["follow", "join", "huss", "comment", "me"], "font": "Arial Rounded MT Bold", "scale": 1.3, "outline": 11, "y": 0.62, "pop": 130}
```
assemble_b.py turns it into `captions.ass` (one word per event):
```
Style: Cap,Arial Rounded MT Bold,120,&H0000E6FF,&H00000000,&H70000000,1,1,11,5,5,0
Dialogue: 0,0:00:00.00,0:00:00.11,Cap,,0,0,0,,{\an5\pos(540,1190)\fscx130\fscy130\t(0,90,\fscx100\fscy100)}this
```
Red words get `\c&H002020FF&` and pop 153%.

**13.** Assemble (frames + narration + music + SFX + captions + grade):
```
MUSIC=<track>.mp3 python anim_work/bs/assemble_b.py videos/214t_town3 2.2 -0.09 1.15      # args: saturation brightness contrast
```
[UNVERIFIED] which music track (we use Kevin MacLeod instrumentals; not included). Core of the ffmpeg graph it builds:
- video: `-framerate 60 -i bframes/f_%04d.jpg`, `hqdn3d=4:3:5:4,scale=1080:1920:flags=lanczos,eq=saturation=2.2:brightness=-0.09:contrast=1.15,subtitles=captions.ass`, `libx264 -crf 18 -preset medium -pix_fmt yuv420p -r 60`
- music: `loudnorm=I=-20:TP=-3`, then `sidechaincompress=threshold=0.05:ratio=2:attack=20:release=400` keyed by the narration
- SFX bus: each cue `atrim/afade/volume/adelay`, `amix normalize=0`, then sidechain-ducked (attack 25, release 300) under the voice
- master: `amix narration+music+sfx`, `loudnorm=I=-12.6:TP=-1.5:LRA=11`, `alimiter=limit=0.8`, then a gain pass to -14 LUFS (log: "loudness -14.8 -> gain +0.8 dB")

## E. Gates (all passed for this video)

**14.** `python studio_work/system/pipe.py gate videos/214t_town3` -> `example/gate.json`: pass, 4.29 words/s (max 5.05), 31.4 s (town range 20-45), first cut 0.50 s, luma 124, saturation 44.8, first word <= 0.3 s, no flat/blocked frame run >= 0.3 s.
**15.** Make gate (from the assembly log): mean shot 1.12 s (0.9-1.7), motion 6.1 (>= 6), LUFS -14.3 (-14 +-1), true peak -1.7 (<= -0.9), music 10.2 dB under the voice, SFX on 74% of cuts, 0 voice gaps > 0.4 s.

## F. What the finished frames look like (`refs/ex_*.jpg`, from the published video)

| still | notice |
|---|---|
| `ex_00s.jpg` 0 s | Bird's-eye spiral start: giant 3D MY TOWN letters fill the upper half, hero waving small below, word caption "this". No title bar. |
| `ex_01s.jpg` 1 s | Low drone angle, hero waving big (>40% height), dawn gradient sky, streetlights lead the eye. |
| `ex_03s.jpg` 3 s | The "if you help" town: crowd, houses with lit windows, giant statue, confetti, skyline. Busy but readable, hard sun shadows. |
| `ex_06s.jpg` 6 s | Skyline with lit windows on a saturated blue sky: one idea per shot. |
| `ex_10s.jpg` 10 s | Night "like = a light": navy sky, warm glowing windows + bloom, YOUR NAME plate over the door, mailbox. |
| `ex_15s.jpg` 15 s | Friend character close, happy face readable, house + porch + YOUR NAME behind. |
| `ex_22s.jpg` 22 s | Crowd on the beach build: many small people, bright cyan water. |
| `ex_30s.jpg` 30 s | Back to the start: hero alone by the tree at dusk, the final line. Ends where it began. |
