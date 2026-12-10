# Playbook: Rifled vs. smooth pipes (`rifled_pipes.py`)

Two test pipes for one fair experiment. One pipe has spiral ridges inside, like
Schauberger's spiral pipes; the other is smooth. Each has a pouring cup on top.
The question: **does the spiral change how water flows?**

## 1. Generate the models

```bash
.venv/bin/python rifled_pipes.py
```

**You should see:**
```
Saved pipe_rifled.stl: opening area 177.3 mm^2, size 77 x 77 x 177 mm, one piece: True, genus 1.
Saved pipe_smooth.stl: opening area 177.2 mm^2, size 77 x 77 x 177 mm, one piece: True, genus 1.
Smooth pipe inside diameter: 15.03 mm
```

The two **opening areas must match**. That is what makes the test fair (see below).

## 2. Why the smooth pipe is narrower

The ridges take up space inside the rifled pipe. If both pipes had the same
diameter, the smooth one would have a bigger opening and would "win" just by
being wider. So the script measures the rifled pipe's real open area and makes
the smooth pipe exactly that open. The **only** difference is the spiral.

This is called **changing one thing at a time**. It applies to every setting
below: the smooth pipe is recalculated automatically.

## 3. Settings

All in millimetres, at the top of `rifled_pipes.py`:

| Setting | Default | What it changes |
|---|---|---|
| `BORE_RADIUS` | 8 | Inside radius of the rifled pipe, to the wall |
| `RIDGES` | 4 | Number of spiral ridges |
| `RIDGE_HEIGHT` | 2 | How far each rounded ridge sticks in |
| `TURN_LENGTH` | 120 | Length for one full spiral turn (smaller = tighter) |
| `RIGHT_HANDED` | `True` | Spiral direction |
| `PIPE_LENGTH` | 150 | Length of the straight pipe |
| `WALL` | 2.4 | Wall thickness (6 lines of a 0.4 mm nozzle) |
| `CUP_RADIUS` | 35 | Inside radius at the top of the pouring cup |
| `SEGMENTS` | 96 | Roundness |

## 4. Print

1. Import **both** STL files onto one plate, **upright**, cup on top.
2. 0.2 mm layers, 3 walls, PETG or PLA.
3. **No supports.** The cup flares at 45°, which prints cleanly.
4. **Add a brim.** The pipes are tall and thin with a wide top.
5. **Check the preview:** drag the layer slider and look inside the rifled pipe;
   the 4 ridges should rotate slowly as you go up.

## 5. Run the experiment

1. Hold a pipe upright over a sink. **Block the bottom with a finger.**
2. Fill the cup to the rim.
3. Start a **slow-motion video** on your phone, then remove your finger.
4. Read the drain time from the video.
5. **Repeat 5 times per pipe** and average. Single pours are too noisy.
6. Also note the **outflow shape**: a rifled pipe is likely to give a spinning,
   spreading cone; the smooth pipe a straight stream.

**Record your results** in a simple table:

| Pipe | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Average | Outflow shape |
|---|---|---|---|---|---|---|---|
| Smooth | | | | | | | |
| Rifled | | | | | | | |

**Honest expectation:** ridges add friction, so the rifled pipe may be slower or
about the same. Any result is a real result.

## 6. Follow-up experiments

| Variant | Setting |
|---|---|
| Tighter spiral | `TURN_LENGTH = 60` |
| More, finer ridges | `RIDGES = 8`, `RIDGE_HEIGHT = 1.0` |
| Opposite twist | `RIGHT_HANDED = False` |

Tip: the script always writes `pipe_rifled.stl`. Rename the file before
generating the next variant so you don't overwrite it (e.g. `pipe_rifled_tight.stl`).
