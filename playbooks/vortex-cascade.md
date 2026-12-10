# Playbook: Two-tier vortex cascade (`vortex_cascade.py`)

Two smaller funnels stacked on one centre line. The hose feeds the upper
funnel; its drain falls onto a **swirl plate** that sets the lower funnel
spinning too. Every part fits a 180 × 180 × 180 mm printer (Bambu A1 mini).

```
      hose --> [ upper funnel ]      in the tall stand (legs reach down
                     |                 outside the whole lower tier)
                     v  water falls 18 mm
              [ swirl plate ]
              [ lower funnel ]       in the short stand
                     |
                     v  into a tray or sink
```

## 1. Generate the models

```bash
.venv/bin/python vortex_cascade.py
```

**You should see** ten collision lines, all `0.000 mm^3`, then:
```
Upper funnel's drain is 18 mm above the plate's floor; the whole cascade is 207 mm tall.
Saved cascade_upper_funnel.stl: size 97 x 86 x 84 mm
Saved cascade_tall_stand.stl: size 117 x 110 x 156 mm
Saved cascade_swirl_plate.stl: size 86 x 86 x 13 mm
Saved cascade_lower_funnel.stl: size 86 x 86 x 80 mm
Saved cascade_lower_stand.stl: size 79 x 74 x 63 mm
```

The script assembles the whole tower, checks **every pair** of parts for
collisions, checks that each part fits `PRINTER_SIZE`, and only then saves.

## 2. Why the swirl plate is needed

A vortex forms only when water enters **sideways along the wall**. Water
falling from a drain hits the **centre** and just drains straight through. The
swirl plate catches it and lets it out through slots that lean 45° sideways,
so the water enters the lower funnel moving along the wall. See
[swirl-plate.md](swirl-plate.md).

## 3. The five parts

| Part | Notes |
|---|---|
| Upper funnel | Smaller funnel (80 mm opening) **with** the hose inlet. Hose pipe stays full size (12.5 mm) |
| Lower funnel | Same shape, **no** inlet, slightly wider drain (12 mm vs 10 mm) so it can keep up with the upper one |
| Swirl plate | Hangs in the lower funnel's collar; a 45° cone rests on the rim |
| Lower stand | Short, straight legs, 30 mm of space under the lower funnel |
| Tall stand | Legs stand outside the whole lower tier and carry the upper funnel |

## 4. Settings

At the top of `vortex_cascade.py`:

| Setting | Default | What it changes |
|---|---|---|
| `PRINTER_SIZE` | 180 | Largest part your printer can make. The script refuses bigger parts |
| `SMALL` | see file | Shared shape of both funnels (opening, heights, foot, wall) |
| `UPPER`, `LOWER` | see file | Drain size, collar height, inlet yes/no for each funnel |
| `LOWER_SPACE` | 30 | Space under the lower funnel |
| `DROP_GAP` | 10 | Gap between the upper funnel's foot and the plate |
| `SEAT_LOW`, `SEAT_HIGH` | 25, 33 | Where both stands grip their funnel |
| `LOWER_RING`, `LOWER_LEG` | 6, 5 | Short stand's ring and leg size |
| `TALL_LEG` | 7 | Tall stand's leg radius |
| `CLEARANCE` | 5 | Space between the tall stand's legs and the lower tier |
| `FIT` | 0.3 | Ring-to-funnel gap in both stands |

The swirl plate's own settings (slots, depth, tilt) live in `swirl_plate.py`.
The tall stand's position is calculated, not set: change the lower tier and it
adapts.

## 5. Print

| Part | On the bed | Supports | Notes |
|---|---|---|---|
| Upper funnel | Upright | **Tree, build plate only** (under the inlet pipe) | |
| Lower funnel | Upright | None | |
| Swirl plate | Floor down | None | Slots lean at 45° |
| Lower stand | Upside down (ring on bed) | None | |
| Tall stand | Upside down (ring on bed) | None | 156 mm tall. **Add a brim** |

All parts: 0.2 mm layers, 3 walls, 15 % infill. PETG for the funnels and plate;
PLA is fine for the stands.

## 6. Assemble

1. Put the **lower stand** in a tray or sink. Drop the **lower funnel** in.
2. Set the **swirl plate** on the lower funnel's rim (it centres itself).
3. Place the **tall stand** over the lower tier; its legs go around it.
4. Drop the **upper funnel** into the tall stand.
5. Look down through the upper funnel: its drain should be over the plate's centre.

## 7. Run it

1. Connect the hose to the upper funnel. Turn on **very gently**: the drains are
   small (10 mm and 12 mm).
2. Upper funnel: vortex as before. Lower funnel: water drops through the plate
   slots and should start turning counter-clockwise.

| What you see | Try |
|---|---|
| Upper funnel overflows | Less flow |
| Plate overflows | Less flow, or more / bigger slots in `swirl_plate.py` |
| Lower funnel overflows | Bigger lower drain: `outlet_radius=7.0` in `LOWER` |
| Lower funnel doesn't spin | Expected to be gentler than the hose. Try `SLOT_TILT = 55` (steeper lean, needs checking for print quality) |
| Tower wobbles | The tall stand is light; set it on a flat surface, or raise `TALL_LEG` |

**Honest note:** the swirl from the plate is untested. It should spin the lower
funnel, likely more gently than the hose inlet does.
