# Playbook: Vortex funnel (`vortex_funnel.py`)

A funnel whose inside follows a hyperbola, with a pipe that feeds water in
sideways along the wall. The water spins by itself and spirals down into a
vortex with a hollow air core.

## 1. Generate the model

```bash
.venv/bin/python vortex_funnel.py
```

**You should see:**
```
Saved vortex_funnel.stl: 45840 triangles, 582 cm^3 of solid, size 128 x 128 x 120 mm, one piece: True, genus 2.
```

- **one piece: True**: the model is a single solid.
- **genus 2**: the solid has two tunnels (top-to-drain, and the inlet pipe that
  joins it). If you see `genus 1`, the inlet doesn't open into the funnel.

Optional: give a different output name: `.venv/bin/python vortex_funnel.py my_funnel.stl`

## 2. Shape of the part

| Part | Description |
|---|---|
| Foot | Flat, 50 mm across, sits on the print bed |
| Drain | 12 mm hole straight through the foot |
| Hyperbolic wall | Steep narrow throat, flaring to a wide bowl |
| Collar | Straight vertical ring at the top that the inlet feeds |
| Inlet pipe | Tangential, 12.5 mm outside (fits a ½-inch hose), 8.5 mm channel |

The outside is a plain cone. The part is solid between the cone and the curved
inside, because a thin shell would overhang into mid-air near the top and
couldn't be printed cleanly.

## 3. Settings

All in millimetres, at the top of `vortex_funnel.py`:

| Setting | Default | What it changes |
|---|---|---|
| `TOP_RADIUS` | 60 | Inside radius of the collar / opening |
| `OUTLET_RADIUS` | 6 | Drain radius. Smaller = slower, longer-lasting vortex |
| `FUNNEL_HEIGHT` | 90 | Height of the curved section |
| `BASE_HEIGHT` | 8 | Length of the straight drain through the foot |
| `BASE_RADIUS` | 25 | Radius of the foot |
| `WALL` | 4 | Collar wall thickness and rim width |
| `COLLAR_HEIGHT` | 22 | Height of the straight collar |
| `POWER` | 1 | Curve shape: `1` = hyperbolic funnel, `2` = true free-vortex surface (narrower, deeper throat) |
| `PIPE_OUTER_DIAMETER` | 12.5 | Match to your hose |
| `PIPE_INNER_DIAMETER` | 8.5 | Water channel |
| `PIPE_STICK_OUT` | 30 | How far the pipe reaches beyond the funnel |
| `CURVE_STEPS`, `SEGMENTS` | 120, 180 | Smoothness (higher = smoother, bigger file) |

**The script stops with a message** if the wall would be thinner than 1.2 mm,
the pipe wall would be too thin, or the collar is too short for the pipe.

## 4. Print

1. Import `vortex_funnel.stl` into the slicer. Keep it **upright**, wide end up.
2. 0.2 mm layers, 3 walls, 15 % infill, PETG (or PLA for demos).
3. **Supports: tree, on build plate only.** Only the inlet pipe needs them.
4. **Check the preview:** supports only under the pipe, none inside the bowl.

| Problem | Likely cause / fix |
|---|---|
| Model looks tiny | Slicer read it as inches. Set units to mm / scale 100 % |
| Supports inside the bowl | "On build plate only" is off |
| Heavy / long print | It's a solid part. Check grams in the slicer |

## 5. Use it

1. Push a hose onto the pipe. Hold the funnel over a sink or bucket.
2. Turn the tap on **gently**.
3. Watch the water circle the collar and spiral down. A hollow air core should
   form in the throat.

No hose? Pour water **sideways along the inside wall**, not into the centre.

| What you see | Try |
|---|---|
| Water overflows the rim | Less flow, or larger `OUTLET_RADIUS` (e.g. 8) |
| No spin, water just gushes | Less flow; the vortex needs time to build |

## 6. Experiments

- Print `POWER = 1` and `POWER = 2` versions and compare the vortex shape.
- Halve `OUTLET_RADIUS` and time how long a full collar takes to drain.

> If you change the funnel, also re-run `vortex_turbine.py`,
> `funnel_stand.py` and `swirl_plate.py` so those parts still fit. See
> [vortex-turbine.md](vortex-turbine.md), [funnel-stand.md](funnel-stand.md)
> and [swirl-plate.md](swirl-plate.md).
