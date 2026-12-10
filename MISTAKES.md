# Top 8 mistakes (each one has shipped before)

1. **Flat or decal faces** (two black squares, painted mouth). Guard: faces only from `chars_v2.build_character`; check a close-up with `set_expression` + `set_viseme(..., "open")`.
2. **Mustache/beard on or under the mouth** (rigid boxes at a fixed height while the mouth moves). Guard: never place facial hair by hand; chars_v2 keeps the mouth inside a protected band, mustache above it, beard below, all parented to the head. Run `chars_v2.py -- audit` -> `AUDIT OK`.
3. **Rainbow / garbage bloom on the first frames** (Blender 5.2 bloom + fog bug). Guard: after the compositor and fog are set, render 2 throwaway frames, then the real ones (see `hello_scene.py`). Look at frame 0 and frame 1 before the full render.
4. **T-pose, floating feet, limbs through bodies.** Guard: every character gets a pose every shot; root z = 0 on flat ground; check side and front views; keep 0.5 units between characters.
5. **Flat grey or pitch-black lighting.** Guard: warm sun key + cool fill + rim; saturated sky; night = navy sky with warm lit windows, never black. Gate: frame 0-2 s saturation >= 25 and luma >= 75.
6. **Slow or wrong opening.** Guard: frame 0 = wide setting + one big object >= 1/3 frame, NO title bar, first cut <= 1.0-1.3 s, face close-up by 3 s, first word at <= 0.3 s.
7. **Wrong pace.** Guard: 4.3-5.0 words/s (hard max 5.05); tighten gaps > 0.15 s; no gap > 0.4 s.
8. **Wrong ending.** Guard: classic story = echo-flip (last line re-reads line 1, nothing after). Town video = `Follow to join my town!`; every call-to-action list also asks to repost.

# 15-item pre-render checklist (all must be yes)

1. Every person built with `build_character`; `AUDIT OK` printed.
2. Each shot has a pose (no zero pose) and an expression that matches its line.
3. Visemes only while that character speaks; mouth closed in pauses; blinks every 2-4 s.
4. Feet at z = 0, nothing floating, no limb inside another body or a wall.
5. Facial hair above/below the mouth in a mouth-open close-up.
6. Frame 0: wide setting + one object >= 1/3 frame, no title bar.
7. Shot 1 moves (spiral for town videos); first cut <= 1.3 s; face close-up by 3 s.
8. Mean shot 1.1-1.5 s; no two moving shots on the same subject back to back.
9. Subject >= 40% frame height, nobody cut off by the frame edge.
10. Light preset set per shot; no grey or black frame; frame 0-2 s saturated and bright.
11. EEVEE, 1080x1920, 60 fps, bloom on, 2 warm-up renders done.
12. Preview stills (one per shot) rendered and looked at before the full render.
13. Narration 4.3-5.0 words/s, first word <= 0.3 s, word timing file matches the audio.
14. Captions one word at a time, y 62%, yellow + black outline, key words red.
15. Audio: real SFX only on on-screen actions, music under the voice, -14 LUFS, true peak <= -1 dB.
