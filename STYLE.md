# STYLE (binding)

## Format
- Vertical 1080x1920, 60 fps, H.264 yuv420p, AAC 48 kHz. 'In this town' videos: 20-45 s (example: 31.4 s). Classic story: 38-43 s, 180-200 words.
- Pace 4.3-5.0 words/s (hard max 5.05). First spoken word at 0.00-0.30 s.

## Characters
- R6 Roblox proportions: torso 2 wide x 1 deep x 2 tall, head 1.2 wide, arms/legs 1x1x2, feet at z=0, neck at z=4, face looks +Y, character right = +X.
- Build every person with `chars_v2.build_character(name, outfit, loc, yaw)`. Outfits: kid grandpa grandma guard villager_m villager_f elder.
- Faces are modeled geometry with shape keys (eyes, lids, brows, nose, lipped mouth). No decals, no flat image faces.
- Expression follows the line being spoken: `set_expression` (neutral happy sad scared shocked angry determined tearful worried awe). Return to neutral after the beat. Never one face for the whole video.
- Mouth: `set_viseme` open/o/ee only while that character speaks; closed or None in pauses. Blink every 2-4 s (`blink`).
- Never a T-pose or all-zero pose in a frame. Arms relaxed (5-15 deg), head tilted toward whoever they look at.

## Camera ("drone")
- Shot 1 of a town video: bird's-eye spiral descent onto the town and the hero (example: 1.3 s, from 27 m high).
- Frame 0: wide setting + ONE big readable object filling >= 1/3 of the frame (example: giant MY TOWN letters). NO title bar.
- First cut before 1.0 s for classic, <= 1.3 s for town. Face close-up (face >= 1/3 frame width) by 3 s.
- A cut or camera move every 0.5 s in the first 3 s; calmer after. Average shot 1.1-1.5 s (example: 28 shots, mean 1.13 s).
- Moves used: spiral, in (push), out, orbit+, rise, track, static. Never two moving shots on the same subject back to back.
- Subject >= 40% of frame height; nobody cut off at the head or feet unless it is a face close-up.

## Light and look
- EEVEE, bloom on (threshold 0.9, size 0.35, strength 0.8 on Blender 5.x). 2 throwaway warm-up renders before the real one.
- Light presets per shot: dawn (pink-gold horizon), gold, day (saturated blue sky, hard sun shadows), glow/night (deep navy sky + warm lit windows and streetlights). Never flat grey, never pitch black.
- Saturated: final grade in ffmpeg `eq=saturation=2.2:brightness=-0.09:contrast=1.15` for the example (1.8/-0.04/1.08 on the brighter 212t).
- Sets: houses with roofs, porches, fences, mailboxes, a name plate "YOUR NAME" over the door, streetlights, roads with yellow center line, trees, crowds of small Roblox people, skyline with lit windows.

## Audio
- Narration first-person, close, clean. Gaps > 0.15 s cut to 0.15 s (commas 0.08 s). No silence gap > 0.4 s.
- Music: one calm instrumental bed, ducked under the voice (music sits ~10 dB under the voice).
- Real recorded sound effects only (CC0), one per on-screen action, about 1 every 1.1 s, a whoosh on ~70-80% of cuts. Never synthesized beeps.
- Master: -14 LUFS (+-1), true peak <= -1 dB.

## Captions
- One word at a time, word-timed, centered at y = 62% of height, font Arial Rounded MT Bold 120 px (or any heavy rounded sans), yellow `&H0000E6FF`, black outline 11, shadow 5, pop 130% -> 100% in 90 ms.
- Key words red `&H002020FF` and pop bigger: follow, join, comment, huss, plus one story word.

## Story structure ('In this town')
Line 1 = the promise, same as the title and frame 0 (example: "This is my town right now. One road, one tree, and me."). Then the before/after picture, then the give-away: follow = a house with your name on the door, like = a light, share = a road / a neighbor, comment = picks the next build, repost = brings the whole street. Milestones 1,000 and 10,000. Final line `Follow to join my town!` Every call-to-action list also asks to repost. Classic (non-town) stories end on an echo-flip: the last line re-reads line 1, nothing after it.
