# frames (bframes/f_####.jpg, 60 fps) + narration + looped music + gneef captions -> <dir>/video.mp4
# python anim_work/bs/assemble_b.py <video_dir> [saturation] [brightness] [contrast]
# sfx.json {"lib": "sfx2", "amb": [...], "cues": [...], "drop": [[t0, t1]]} (anim_work/bs/sfxplan.py) -> sfx2/ library, ducked effects bus
# REMUX=<rendered.mp4> [OUT_NAME=video_sfx2.mp4]: audio-only re-mix onto an existing picture (video stream copied)
import sys, os, json, string, subprocess, wave
d = os.path.abspath(sys.argv[1]); SAT = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
BR = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0; CT = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
LAND = bool(os.environ.get('YS_LAND')); W, H, FPS = (1920, 1080, 60) if LAND else (1080, 1920, 60)
words = json.load(open(os.path.join(d, "narration.words.json")))
narr = os.path.join(d, "narration.mp3")
L = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", narr]))
plan = json.load(open(os.path.join(d, "bplan.json")))
def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
ev = []
# winners' caption style (09 Dogs / 26 Drawing / 29 Crosswalk): Montserrat Black 92 yellow, outline 8, shadow 5, 125% pop in 90 ms.
# optional capstyle.json {"red": [twist/stake words]} -> those words red (&H002020FF)
_cs = os.path.join(d, "capstyle.json"); CS = json.load(open(_cs)) if os.path.exists(_cs) else {}; RED = set(x.lower() for x in CS.get("red", [])); BIG = bool(CS.get("big"))  # big: extra-legible captions + overlays
for i, (w, a, b) in enumerate(words):
    stop = words[i + 1][1] if i + 1 < len(words) else min(L, b + 0.3)
    word = w.strip(string.punctuation + "“”’\"").lower()
    col = r"\c&H002020FF&" if word in RED else ""
    pk = round(CS.get("pop", 125) * (1.18 if (word in RED and "pop" in CS) else 1.0))   # capstyle "pop": start scale %; red (key) words pop bigger
    if word: ev.append(f"Dialogue: 0,{ts(a)},{ts(stop)},Cap,,0,0,0,," + r"{\an5\pos(" + f"{W // 2},{round(H * (0.80 if LAND else CS.get('y', 0.70)))}" + r")" + col + r"\fscx%d\fscy%d\t(0,90,\fscx100\fscy100)}" % (pk, pk) + word)
ass = os.path.join(d, "captions.ass")
open(ass, "w", encoding="utf-8").write(f"[Script Info]\nPlayResX: {W}\nPlayResY: {H}\n\n[V4+ Styles]\n"
    "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, MarginV\n"
    "Style: Cap," + CS.get("font", "Montserrat Black") + "," + ("132" if BIG else ("78" if LAND else str(round(92 * CS.get("scale", 1.0))))) + "," + CS.get("colour", "&H0000E6FF") + ",&H00000000,&H70000000,1,1," + ("12" if BIG else str(CS.get("outline", 8))) + ",5,5,0\n\n"
    "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n" + "\n".join(ev) + "\n")
# cut times for whooshes / booms
shots = plan["shots"]
t = []
for s in shots: t.append(s.get("t", words[s["w"]][1] if s.get("w") else 0.0))
SFX = os.path.join(ROOT, "sfx")
# audio critique 11-11: real whoosh (sfx/ re-synthesised by studio_work/audio.py) on every cut, whoosh+boom on frame 0 (first 100 ms loud),
# booms on tagged shots, spec SFX from sfx.json [{t, name, vol}]; music ~0.5 sidechain-ducked under the voice; master -14 LUFS / -1 dBTP
# reviewer it1: whoosh only on location/light changes and whips (peaks ~3 dB under the voice); in-scene cuts get a soft diegetic hit
_sp = os.path.join(d, "sfx.json"); SPEC = json.load(open(_sp)) if os.path.exists(_sp) else []
S2 = isinstance(SPEC, dict) and SPEC.get("lib") == "sfx2"   # 12-05 sfx2 (research/SFX_RULES.md): sfxplan.py owns every cue; no auto cut whoosh/tap/boom
if S2:
    SFX = os.path.join(ROOT, "sfx2"); X2 = SPEC.get("amb", []) + SPEC.get("cues", []); cues = [(c["name"], c["t"], c.get("vol", 0.8)) for c in X2]
else:
    cues = [("whoosh", 0.0, 0.5), ("boom", 0.0, 0.9)]
    for i in range(1, len(shots)):
        a_, b_ = shots[i - 1], shots[i]
        link = (a_.get("set"), a_.get("light")) != (b_.get("set"), b_.get("light")) or "whip" in b_.get("tags", [])
        cues.append(("whoosh", t[i] - 0.22, 0.45) if link else ("cuttap", t[i] - 0.02, 0.42))  # 11-20: soft real tap on in-scene cuts; "hit" (punch) stays for spec beats
    cues += [("boom", x, 0.9) for x, s in zip(t, shots) if "boom" in s.get("tags", [])]
    cues += [(c["name"], c["t"], c.get("vol", 0.8)) for c in SPEC]
os.makedirs(os.path.join(d, "build"), exist_ok=True)
json.dump([{"name": n, "t": round(at, 3)} for n, at, v in cues] + [{"name": "cut", "t": round(x, 3)} for x in t[1:]], open(os.path.join(d, "build", "cues.json"), "w"))
REMUX = os.environ.get("REMUX")   # re-mix the audio of an already rendered video (video stream copied, no captions/grade pass)
vin = ["-i", REMUX] if REMUX else ["-i", os.path.join(d, "vid60.mp4")] if not os.path.isdir(os.path.join(d, "bframes")) and os.path.exists(os.path.join(d, "vid60.mp4")) else ["-framerate", str(FPS), "-i", os.path.join(d, "bframes", "f_%04d.jpg")]
inp = [*vin, "-i", narr, "-stream_loop", "-1", "-i", os.path.join(ROOT, "music", os.environ.get("MUSIC", "Unseen_Horrors.mp3")), "-i", narr]
ch = []
# one ffmpeg input per distinct sfx file (asplit per use): 170 separate inputs ran out of memory on long-form
_un = list(dict.fromkeys(n for n, _, _ in cues)); _cnt = {n: sum(1 for c in cues if c[0] == n) for n in _un}; _used = {n: 0 for n in _un}
for u, n in enumerate(_un):
    inp += ["-i", os.path.join(SFX, n + ".wav")]
    ch.append(f"[{4 + u}:a]asplit={_cnt[n]}" + "".join(f"[x{u}_{j}]" for j in range(_cnt[n])) if _cnt[n] > 1 else f"[{4 + u}:a]anull[x{u}_0]")
for k, (n, at, v) in enumerate(cues):
    u = _un.index(n); j = _used[n]; _used[n] += 1; ms = max(0, int(at * 1000))
    if S2:   # extended entry: off (s into the file), loop, pitch (semitones, varispeed), dur (output s), fin / fade (s, equal-power)
        c = X2[k]; r = 2 ** (c.get("pitch", 0) / 12); off = c.get("off", 0)
        with wave.open(os.path.join(SFX, n + ".wav")) as w_: nfr = w_.getnframes()
        du = c.get("dur") or (nfr / 48000 - off) / r
        f_ = (f"atrim=start={off:.3f}," if off else "") + "asetpts=PTS-STARTPTS," + (f"aloop=loop=-1:size={nfr}," if c.get("loop") else "") + \
             (f"asetrate={48000 * r:.1f},aresample=48000," if r != 1 else "") + f"atrim=duration={du:.3f}," + \
             (f"afade=t=in:d={c['fin']}:curve=qsin," if c.get("fin") else "") + (f"afade=t=out:st={max(0, du - c['fade']):.3f}:d={c['fade']}:curve=qsin," if c.get("fade") else "")
        ch.append(f"[x{u}_{j}]{f_}aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay=delays={ms}:all=1[s{k}]")
    else: ch.append(f"[x{u}_{j}]volume={v},adelay={ms}|{ms}[s{k}]")
ap = ass.replace("\\", "/").replace(":", r"\:")
fonts = os.path.join(ROOT, "fonts").replace("\\", "/").replace(":", r"\:")  # Montserrat-Black.ttf
ends = t[1:] + [L]
rng = [(a_, b_) for a_, b_, s in zip(t, ends, shots) if s["set"] != "street"]
_m = []
for a_, b_ in rng:  # merge touching ranges (112 between() terms overflowed ffmpeg's expression evaluator on long-form)
    if _m and abs(_m[-1][1] - a_) < 1e-6: _m[-1] = (_m[-1][0], b_)
    else: _m.append((a_, b_))
rng = _m
en = "+".join(f"between(t,{a_:.3f},{b_:.3f})" for a_, b_ in rng) or "0"
# optional overlays.json: [{t0,t1,text}] big clock/counter text
DT = ""
_op = os.path.join(d, "overlays.json")
if os.path.exists(_op):
    for o in json.load(open(_op)):
        tx = o["text"].replace(":", r"\:").replace("'", "")
        from PIL import ImageFont  # auto-fit: card text never wider than 900 px
        mx = 190 if BIG else 140; fs_ = int(min(mx, mx * (1000 if BIG else 900) / (ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", mx).getlength(o["text"]) + 18)))
        DT += ",drawtext=fontfile='C\\:/Windows/Fonts/arialbd.ttf':text='" + tx + "':expansion=none:fontsize=" + str(fs_) + ":fontcolor=white:borderw=" + ("14" if BIG else "9") + ":bordercolor=black:shadowx=3:shadowy=3:x=(w-text_w)/2:y=h*0.07:enable='between(t," + str(o["t0"]) + "," + str(o["t1"]) + ")'"
MIX = f"[1:a][m]{''.join(f'[s{k}]' for k in range(len(cues)))}amix=inputs={2 + len(cues)}"
if S2 and cues:   # effects + beds on one bus, side-chain ducked under the voice (~5 dB); "drop" windows mute music + bus (silence before the echo-flip line)
    dv = "asetnsamples=n=256,volume='" + ("*".join(f"(1-0.94*min(1,max(0,(t-{a_:.3f})/0.05))*min(1,max(0,({b_:.3f}-t)/0.05)))" for a_, b_ in SPEC.get("drop", [])) or "1") + "':eval=frame"
    MIX = (f"{''.join(f'[s{k}]' for k in range(len(cues)))}amix=inputs={len(cues)}:duration=longest:normalize=0[fx];"
           f"[fx][key2]sidechaincompress=threshold=0.05:ratio=2:attack=25:release=300,{dv},asplit[fxd][fxstem];[m]{dv}[m2];[1:a][m2][fxd]amix=inputs=3")
g = ("" if REMUX else f"[0:v]hqdn3d=4:3:5:4:enable='{en}',scale={W}:{H}:flags=lanczos,eq=saturation={SAT}:brightness={BR}:contrast={CT}{DT},subtitles='{ap}':fontsdir='{fonts}'[v];") + \
    (f"[2:a]loudnorm=I=-20:TP=-3,aresample=48000[m0];[3:a]aformat=channel_layouts=stereo{',asplit[key][key2]' if S2 else '[key]'};[m0][key]sidechaincompress=threshold=0.05:ratio=2:attack=20:release=400,volume={os.environ.get('MUSIC_VOL', '1.0')},asplit[m][mstem];" + "".join(c + ";" for c in ch) +
     f"{MIX}:duration=first:normalize=0,loudnorm=I=-12.6:TP=-1.5:LRA=11,aresample=48000,alimiter=limit=0.8:level=0[a]")
gp = os.path.join(d, "graph_b.txt"); open(gp, "w", encoding="utf-8").write(g)
out = os.path.join(d, os.environ.get("OUT_NAME", "video.mp4"))
VO = ["-map", "0:v", "-c:v", "copy"] if REMUX else ["-map", "[v]", "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS)]
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inp, "-/filter_complex", gp, *VO, "-map", "[a]", "-c:a", "aac", "-b:a", "192k", "-t", f"{L:.3f}", out,
                "-map", "[mstem]", "-t", f"{L:.3f}", "-ac", "1", "-ar", "48000", os.path.join(d, "build", "music_stem.wav"),   # music stem for the audio gate
                *(["-map", "[fxstem]", "-t", f"{L:.3f}", "-ac", "1", "-ar", "48000", os.path.join(d, "build", "fx_stem.wav")] if S2 and cues else [])], check=True)  # sfx2: ducked effects+beds stem
print(out)
