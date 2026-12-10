# Playbook: Egg vessel (`egg_vessel.py`)

An egg-shaped water vessel with a slip-on lid, after Schauberger's egg-shaped
storage containers. A display piece: it holds water, but there is nothing to
measure.

## 1. Generate the models

```bash
.venv/bin/python egg_vessel.py
```

**You should see:**
```
Saved egg_vessel.stl: size 105 x 105 x 156 mm, one piece: True
Flat foot cut 6 mm up the egg; holds about 0.74 litres.
Saved egg_lid.stl: size 40 x 40 x 10 mm, one piece: True
```

## 2. How it's made

1. Draw a 2D egg: an ellipse made lopsided so one end is wider.
2. Shrink a copy inward by the wall thickness. That's the inside.
3. Spin both around the centre line and subtract inside from outside.
4. Add a short neck at the top and cut the bottom flat so it stands up.

**Where the bottom is cut:** at the very bottom of an egg the side is nearly
flat, which a printer can't build in mid-air. The script cuts at the lowest
point where the side leans no more than `MAX_LEAN` (60°), giving a ~51 mm
flat foot.

## 3. Settings

| Setting | Default | What it changes |
|---|---|---|
| `EGG_HEIGHT` | 150 | Height of the full egg shape |
| `EGG_WIDTH` | 105 | Widest diameter |
| `LOPSIDED` | 0.15 | How much wider one end is (0 = plain ellipse) |
| `POINTY_END_UP` | `True` | `False` puts the pointy end down |
| `WALL`, `FLOOR` | 2.4, 3 | Wall and floor thickness |
| `MAX_LEAN` | 60 | Steepest lean allowed at the cut. Lower = wider foot, less egg |
| `NECK_RADIUS`, `NECK_HEIGHT` | 15, 12 | Opening size and neck length |
| `LID_FIT` | 0.3 | Gap between lid and neck |
| `PRINTER_SIZE` | 180 | The script refuses bigger parts |

## 4. Print

| Part | On the bed | Supports |
|---|---|---|
| Egg | Upright, flat foot down | None |
| Lid | Flat top down | None |

0.2 mm layers, 3 walls. PETG if it will hold water for long.

**Check the preview:** the slicer may mark the inside of the top dome (just
below the neck) as a steep overhang. Thanks to the 2.4 mm wall, each layer
still rests mostly on the one below, so it should print, maybe a little rough
inside. If the preview shows big red areas, lower the layer height to 0.12 mm
for that part.

| Problem | Fix |
|---|---|
| Lid too tight / loose | `LID_FIT = 0.5` / `0.15`, reprint the lid |
| Foot too small, egg tips over | `MAX_LEAN = 50` (wider foot) |
| Leaks | 4 walls, or a slower outer wall speed |
