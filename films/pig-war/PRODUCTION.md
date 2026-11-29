# Production contract: how assets plug into the renderer

Read with TREATMENT.md (shot list, cast table, palette) and the user's style brief. Everything is Python that
writes SVG through `kit/` (filled ink polygons only, never SVG strokes). It is rasterised by rsvg-convert and
composited by the renderer.

**Rules for every builder**
- Never edit `kit/*` (shared). If you need a helper, write it in your own module. If you find a kit bug, work
  around it locally and report it.
- All lines go through `d.ink` / `d.fine` / `d.outline` / `d.shape` / `tex.*`. Ink is about 3–5 px on screen
  (w=3..5; widths are in screen px, and the `pen` factor handles scale). Fine marks use `d.fine` (translucent
  #4d140a). No thick uniform outlines, and no long hatch strokes.
- Seed every mark with a stable `key` (each sub-part has its own key). Never use global randomness.
- Colours come ONLY from `kit.palette.P` (cobalt / salmon skin / cream-lilac / vermilion / ochre, plus their
  listed shades and ink). Day: pale sky, warm lit surfaces, blue-violet shadows (`P.violet`). Night: salmon/pink
  light (`P.salmon_light`, `P.pink_light`) against cobalt shadow, a pale lilac moon with a soft halo. Indoors: one
  window or door throws a warm patch across a cool room. Light and shadow are two flat tones with HARD DIAGONAL
  edges (`tex.hard_shadow`).
- Texture small: pores and ticks on skin, bristles for stubble, rows of short dashes for fur, wool, knits and
  straw. Real plaid, florals, brocade scrolls or medallions on patterned cloth. Stone in courses with branching
  cracks; wood with plank seams and little grain marks. Lamps, coins and blades get ONE glint (`d.glint`).
- Check your work by rendering with `tools/preview.py`, looking at the PNG, and fixing. Two or three rounds is
  enough; don't polish forever.
- Run Python as `/home/user/lemo-opuscar/.venv/bin/python` from `/home/user/lemo-opuscar/films/pig-war`.

## Leads (`cast/<name>.py`), same API as `cast/cutlar.py`

`NAME, HEAD_BOX, HEAD_PIVOT, head(d, e)` and `HIP, NECK, SH_NEAR, SH_FAR, LU, LL, HAND_U, BODY_BOX,
ARM_U_BOX, ARM_L_BOX, body(d), arm_u(d, side), arm_l(d, side)`. Optional: `collar(d)` (drawn over the head's
neck), `shoulder_near(d)` with `SHOULDER_BOX` (an epaulette or cap over the near shoulder joint), `cuff(d, side)`
(drawn in hand space at the wrist), `RING=(side, colour)`.

- The character faces RIGHT in 3/4 view (the renderer mirrors for facing left). Root = feet centre (0, 0); y grows
  down. The head is drawn with origin at the neck base; `HEAD_PIVOT` is the rotation point; `NECK` is where that
  pivot lands on the body.
- Heads oversized (≈ 35–40% of standing height), uneven, with the small features crowded toward the middle. Age
  and weight show in the face: second chins, stacked eye bags, folds from nose to jowl, wrinkles that follow
  the skull. Eyes: hooded lids, lilac whites, heavy lash line (`kit.face.eye`). Facial hair: solid black or pale
  shapes with barbed edges (`kit.tex.barbed`). Mouth: `kit.face.mouth` (lip rim, dark inside, tongue, both tooth
  rows, gums on a grin). The jaw, chin, jowls and beard all go through the same `jaw` warp. A moustache must clear
  the grin.
- `head(d, e)` must look right for every preset in `kit.face.PRESETS` (neutral, blink, anger, smug, joy, shock,
  fear, grief) and for open mouths (talk). Shock = big lilac discs with pinprick pupils; anger = brows down, small
  pupils, flared nostrils.
- Arms: the upper arm hangs down from the pivot (0, 0) with length `LU`; the forearm hangs from the elbow (0, 0)
  with length `LL`. The near side is lit, the far side shaded (darker fills). Hands come from `kit.hands`
  (lit/shaded automatically), with size `HAND_U`.
- Checks: `python tools/preview.py head <mod>` and `python tools/preview.py fig <mod>`.

## Human extras (`cast/extras.py`, dict `EXTRAS`)

`EXTRAS[name] = dict(draw=fn(d), box=(x0, y0, x1, y1), pivot=(0, 0), height=<units>)`: single drawings, origin at
the feet centre, facing right, at the same design scale as the leads (Cutlar is about 1150 units tall with his
hat). Use the same pen with fewer marks (`d.lod` is 1; draw fewer wrinkles and textures). The renderer adds a
breathing bob. Two-frame actions are `name_a` / `name_b`. Check with `python tools/preview.py extras extras`.

## Pig and animals (`cast/pig.py`, `cast/animals.py`)

Pig: `BODY_BOX`, `body(d, frame, ghost=False)` with frame in {'stand', 'trot_a', 'trot_b', 'root'};
`HEAD_BOX, HEAD_PIVOT, NECK` (where the head pivot sits on the body for each frame: `NECK[frame]`);
`head(d, e, potato=True, ghost=False)` using the face presets (neutral, blink, smug, shock, joy, plus
`e['open']` for chewing); `TAIL_BOX, TAIL` (attach point per frame), `tail(d, ghost=False)`; and `halo(d)` +
`HALO_BOX` for the ghost. Faces right. Origin at the feet centre. Body length ≈ 700 units (about 0.6 of Cutlar's
height). Black with white socks, snout tip and tail tip (Berkshire). Bristles as rows of short dashes in a cobalt
sheen. Animals: `ANIMALS[name] = dict(draw, box, pivot)`: sheep_a/b (wool as dash rows), crow_a/b (wing frames),
gull_a/b. Check with `python tools/preview.py extras animals` (`pig.py` may add its own `EXTRAS` dict for
previews).

## Props (`props/props.py`, dict `PROPS`)

`PROPS[name] = dict(draw=fn(d), box=(x0, y0, x1, y1), pivot=(px, py))`, at character design scale (1 m ≈ 620
units). The pivot is the hold point when a hand holds it. Check with `python tools/preview.py props`.

## Sets (`sets/<name>.py`)

```
NAME, LIGHTS = ('day',) or ('day', 'dusk') ...
REF = (cx, cy)                 # reference camera centre on the mid layer (world units = screen px at zoom 1)
CHAR_SCALE = 0.7               # world units per character design unit (Cutlar stands ~805 world units tall)
LAYERS = [dict(name, depth, box=(x0, y0, x1, y1), draw=fn(d, light), front=False), ...]   # back to front
SPOTS = {name: (x, y_ground)}  # mid-layer blocking marks used by the shot list
```
- Frame 1080×1920. At zoom 1 the camera sees ±540 × ±960 around its centre. Parallax: a layer with `depth k` is
  seen through centre `REF + (c − REF)·k` and zoom `z**k` (sky ≈ 0.1, far ≈ 0.35–0.5, mid = 1.0, foreground ≈
  1.3–1.5 with `front=True`, drawn over the characters). Every layer box must cover the view for the camera range
  of its shots: about ±700 × ±1150 around REF at zoom 0.85 for the mid layer, and more for sky and far
  layers (draw them big).
- Only the visible region is rasterised, so big boxes are fine. Keep the element count sensible (≈ under
  15k paths per layer).
- Leave flat, calm areas where captions can sit (a top band about y −960…−620 or a bottom band about
  +560…+900 relative to REF).
- Moving things (smoke, birds, flags, water glints, a person in the crowd) are added per frame by the shot code.
  The set must have the places for them, and you can expose helpers such as `flag(d, t)` for them.
- Check with `python tools/preview.py set <mod> <light> [zoom] [cx,cy]`.
