# Playbook: Swirl plate (`swirl_plate.py`)

A shallow cup that hangs in a funnel's collar and turns water falling straight
down into a swirl. Used in the cascade's lower tier, and on its own it lets you
run the **main funnel without a hose**: just pour a jug into the plate.

## 1. Generate the model

```bash
.venv/bin/python swirl_plate.py
```

**You should see:**
```
collision plate / funnel: 0.000 mm^3
Saved swirl_plate.stl: size 128 x 128 x 14 mm, one piece: True, 8 slots (genus 8)
```

**genus 8** means all 8 slots go cleanly through the floor. (The cascade
builds its own smaller plate; see [vortex-cascade.md](vortex-cascade.md).)

## 2. How it works

1. Water lands in the middle of the cup and spreads outward.
2. Near the edge it drops through **slots that lean 45° sideways**.
3. Each jet leaves moving along the funnel wall, counter-clockwise from above,
   the same way the hose inlet pushes it. A vortex starts.

A **45° cone** around the top rests on the funnel's rim and centres the plate.
The cup hangs down into the collar, so it can't slide off.

With the main funnel, the cup covers the inlet pipe's opening, so use **either**
the plate **or** the hose, not both.

## 3. Settings

At the top of `swirl_plate.py`:

| Setting | Default | What it changes |
|---|---|---|
| `CUP_DEPTH` | 10 | How far the cup hangs into the collar |
| `FLOOR` | 5 | Floor thickness. Longer slots steer the water better |
| `CUP_WALL` | 2 | Cup wall thickness |
| `FIT` | 0.4 | Gap between cup and collar |
| `SLOTS` | 8 | Number of slots |
| `SLOT_WIDTH`, `SLOT_LENGTH` | 4, 6 | Slot size |
| `SLOT_TILT` | 45 | Sideways lean in degrees. Above 45 may print rough |

## 4. Print

1. **Floor down** on the bed. No supports.
2. 0.2 mm layers, 3 walls, PETG or PLA.
3. **Check the preview:** in the layer view, the slots shift sideways as they
   go up through the floor.

## 5. Use it

1. Set the plate on the funnel's rim.
2. Pour water steadily into the **centre** of the plate.
3. The water should drop through the slots and start circling the funnel.

| What you see | Try |
|---|---|
| Plate overflows | Pour slower, or `SLOTS = 12` |
| Water falls but doesn't spin much | `SLOT_TILT = 55`, or a thicker `FLOOR` |
| Plate rocks | Clean blobs off the cone |
