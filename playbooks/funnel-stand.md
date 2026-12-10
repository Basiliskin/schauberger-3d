# Playbook: Funnel stand (`funnel_stand.py`)

A three-legged stand that holds the vortex funnel level, with open space below
its foot for a glass or jar to catch the water and for watching the outflow.

**Needs:** a printed funnel from `vortex_funnel.py` with the **same settings**.

## 1. Generate the model

```bash
.venv/bin/python funnel_stand.py
```

**You should see:**
```
collision stand / funnel: 0.000 mm^3
The funnel settles 0.8 mm into the ring, leaving 79 mm of space under its foot.
Saved funnel_stand.stl: size 138 x 148 x 130 mm, one piece: True
```

- **collision 0.000**: the stand doesn't cut into the funnel anywhere.
- **settles 0.8 mm**: the ring is made a little wider than the funnel (`FIT`),
  so the funnel sinks slightly until it touches the sloped seat.

## 2. How it works

| Part | Job |
|---|---|
| **Ring** | Its inside slopes exactly like the outside of the funnel's cone, so the funnel drops in and centres itself |
| **Legs** | Three legs splay outward. Three legs never wobble, even on an uneven table |

The ring holds the funnel low on its cone, well below the inlet pipe, so the
hose is free.

## 3. Settings

All in millimetres, at the top of `funnel_stand.py`:

| Setting | Default | What it changes |
|---|---|---|
| `SPACE_BELOW` | 80 | Free height under the funnel's foot. Measure your glass or jar |
| `SEAT_LOW`, `SEAT_HIGH` | 40, 50 | Where on the funnel's cone the ring grips, from its foot |
| `RING_WALL` | 8 | Ring thickness |
| `FIT` | 0.3 | Gap between ring and funnel |
| `LEGS` | 3 | Number of legs |
| `LEG_RADIUS` | 6 | Leg thickness (radius) |
| `LEG_SPLAY` | 12 | Outward lean of the legs, degrees. More = steadier but wider |

The funnel's sizes are read from `vortex_funnel.py`. **After changing the
funnel, re-run this script too.**

## 4. Print

It prints as **one piece, upside down**: the ring lies flat on the bed and the
legs grow upward. **No supports needed.**

1. Import `funnel_stand.stl`. Keep the orientation (ring on the bed).
2. 0.2 mm layers, 3 walls, 15 % infill. PLA is fine (it stays mostly dry).
3. **Check the preview:** ring flat on the bed, three legs leaning outward,
   no supports.
4. Size is 138 × 148 × 130 mm. Check that it fits your printer's bed.

| Problem | Fix |
|---|---|
| Too big for the bed | Lower `SPACE_BELOW` or `LEG_SPLAY` |
| Supports appear | The part was rotated. Put the ring back on the bed |

## 5. Use it

1. Stand it on a table, in a sink, or in a tray.
2. Drop the funnel into the ring. It should sit level without rocking.
3. Put a glass or jar under the drain. Connect the hose and turn on gently.

| What you see | Try |
|---|---|
| Funnel rocks or sits crooked | Clean any blobs inside the ring |
| Funnel sits too loose | `FIT = 0.15`, reprint |
| Funnel won't go in far enough | `FIT = 0.5`, reprint |
| Stand tips with a full funnel | `LEG_SPLAY = 18` for wider feet |
| Glass doesn't fit underneath | Raise `SPACE_BELOW` |
