# Ink & Cel Caricature (墨线赛璐璐漫画) — Style Prompt

Made from a blank page; techniques from Mid-century Cartoon (midcentury-toon) and the reel finish of 1930s Rubber Hose Cartoon (rubber-hose) in Lemo-Opuscar.
Default size: 1080×1920, 30 fps.

> A vertical cartoon short that looks hand-drawn with a dip pen, inked on cels, painted in flat colour and pulled off
> an old cartoon reel. Caricatured people with oversized, uneven heads act out a story line by line. Everything is
> drawn in code: no image generators, video generators, stock art or photos.

## 1. Essence, and what it is not

Thin, swelling dip-pen ink (≈3–5 px at 1080 wide, tapered to a point, a slight wobble) around flat colour fills.
Each surface gets one shadow tone and one light tone, split by hard diagonal edges. Caricatures: big uneven heads,
small features crowded toward the middle, age and weight shown in the face. Every line of narration is acted on
screen. The camera never stops moving. Whip transitions, no hard cuts. An old-reel finish (gate weave, flicker,
dust, a scratch now and then, vignette, grain); captions burned crisp on top.

Not a sticker style (no thick uniform outlines), not a limited-animation info card, and not a retro filter over
smooth vector art.

## 2. Materials & rendering

- **Ink**: one ink function draws every line: a list of points becomes a filled, variable-width polygon (Catmull-Rom
  centre line, pressure swell plus more pressure on downstrokes, tapered ends, a slow wobble, jittered edges). Main
  ink is warm sepia-black `#170b08`; the finest marks (wrinkles, creases, grain, pores) are translucent dark red
  `#4d140a`. No SVG strokes.
- **Fills**: flat, hand-cut (jittered) edges. Skin: one darker shade for cast shadows, one lighter where bone or
  flesh catches light.
- **Texture, small**: pores and ticks on skin; bristles for stubble; rows of short dashes for fur, wool, knits and
  straw; real plaid, florals, brocade scrolls or medallions on patterned cloth; stone in courses with branching
  cracks; wood with plank seams and grain marks. No long hatch strokes.
- **Faces**: hooded lids, lilac whites, heavy lash line. Second chins, stacked eye bags, folds from nose to jowl,
  wrinkles that follow the skull. Facial hair is solid black or pale shapes with barbed edges. Mouths have a lip
  rim, dark inside, tongue, both rows of individual teeth, and gums on a big grin; the moustache clears it.
  Jaw, chin, jowls and beard move together through one jaw-drop warp.
- **Hands**: drawn separately, one lit and one shaded; padded joints, knuckle bumps, tiny creases, short dark nails
  that stop before the fingertip; a ring where it belongs.
- **Leads in full detail**; extras with the same pen and fewer marks.
- **Rig**: jointed cut-out (body, each arm, shoulders, one head per expression, hands, extra poses). Every part has
  its own transparent layer and pivot, rasterised (rsvg-convert) a little above display size and drawn with ONE
  affine transform per frame. Reseed randomness per part so nothing shimmers.
- **Sets**: layered (sky, far, back, mid, fore) for parallax. Props drawn in the same ink and flat colour; lamps,
  coins and blades get a single glint. Soften the set behind close-ups.
- **Finish**: gate weave (±1 px), flicker (±2%), lifted warm blacks, a soft vignette, light softening, dust specks,
  a hair now and then, a drifting scratch in some stretches, coarse grain. Captions go on after the finish.

## 3. Colour logic

Lock four or five story-specific colours before drawing: a cobalt or periwinkle blue, one warm skin colour for the
whole cast (hot pink, salmon or orange-red), a cream or lilac pale, and one or two accents. Each gets at most one
darker and one lighter shade.
- Day: pale blue sky, warm lit surfaces, blue-violet shadows.
- Night: salmon or pink light against cobalt shadow, a pale moon with a soft halo.
- Indoors: a single window, doorway or lamp throws a warm patch across a cool room.
- Never put a subject on its own colour.

## 4. Type & subtitles

Burned-in captions of 2–4 words, timed to the voice word by word (about 1.1 s per chunk without voice). Heavy slab
serif (e.g. Alfa Slab One, OFL), cream letters, sepia-black outline, a soft drop shadow; the spoken word lifts to an
accent colour. Each shot uses a top or bottom band chosen to stay off faces and hands. Export an `.srt` as well.

## 5. Motion quality

- Snap into a new pose in one frame, overshoot about 14%, settle (a damped spring). Characters on twos, camera on
  ones.
- Each emotion has its own timing. Calm: breathes and blinks. Smug: chin up, head tilt, silent chuckle. Shock: head
  back, hands thrown off whatever they hold. Anger: head forward, fist up, chest heaving. Grief: head lowers first,
  then the shoulders drop, slowly.
- Change the face every 0.3–0.8 s while a character is on screen (gaze, brows, blinks, mouth).
- A fresh action about every second; movement in ≥95% of frames; something always moves behind the lead (smoke,
  water, birds, flags, one person in a crowd).

## 6. Camera grammar

A picture change about every 2.3 s; cycle close-up → wide → prop insert → reaction; change the framing every shot.
A second character reacting in at least one shot in four. Pull wide enough to see the hands when the hands act.
The camera always moves: drift, push-in, orbit, quick punch-in on a reveal. Connect shots with 4–6 frame zoom-whips
or blur-whips inside the shot files; no hard cuts. Keep the camera inside the set.

## 7. Sound palette

The voice on top (a recording or a clean narrator; word timings from Whisper). One effect per event, landed on its
impact frame and kept under the voice: a whoosh on a whip, a sting on a shock, a hit under an impact, a chime on a
reveal, about 8 every 10 seconds. An ambience bed per location, brought in early (J-cut). A small period band in the
score rather than piano-and-strings, ducked under the voice. A reel character on music and effects: band-limited,
lightly saturated, hiss and crackle. One near-silence before the turn. −14 LUFS.

## 8. Native moves

- **The nose enters first**: a caricature feature leads the character into frame.
- **Caught**: a lilac-disc shock face with pinprick pupils, snapped in one frame.
- **The reel is physical**: weave, dust and a scratch carry across the whips.
- **The prop insert as punchline**: a coin, a seal or a stamp lands with one glint and one hit.

## 9. Pitfalls of the medium

- Thick, uniform outlines make it look like stickers. Keep the pen thin and tapered.
- Normal face proportions look generic: blow up the head, shrink and crowd the features.
- Two characters with the same silhouette get mixed up.
- A nail past the fingertip turns a hand into a claw.
- If the whole drawing shimmers between expressions, a part isn't being reseeded.
- Never reuse a cast or set from one story in the next.
- Captions on faces or hands; a camera clamp that ignores the sky layer (frames jump down).
- Caricature heads make shoulders sit low: raise a character standing behind a desk.

## 10. Engine

Python writes SVG, rsvg-convert rasterises, Pillow and NumPy composite, FFmpeg encodes (CRF 17 per shot, concat
demuxer, sound last). Reference implementation: `films/pig-war/` → `kit/` (ink, draw, tex, face, hands, rig, anim,
raster, finish, captions), `engine.py` (camera, layers, whips, compositor), `stage.py` (acting helpers),
`shots.py` (a film as code).

## 11. Variation space

Free in every film: story, era, cast, sets, palette (within the logic above), structure, opening, ending, music.
Proven structure: open in the middle of the strangest moment (present tense), rewind to who / what they wanted /
where it went sideways / what the twist changes, and land on one line.
