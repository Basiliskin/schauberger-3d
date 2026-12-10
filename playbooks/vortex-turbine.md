# Playbook: Vortex turbine (`vortex_turbine.py`)

A small rotor with spiral blades that sits in the throat of the vortex funnel
and is turned by the spinning water. It's inspired by Schauberger's suction
turbine, which was meant to be driven by a vortex instead of a jet.

**Needs:** a printed funnel from `vortex_funnel.py` with the **same settings**.

## 1. Generate the models

```bash
.venv/bin/python vortex_turbine.py
```

**You should see:**
```
collision rotor / funnel: 0.000 mm^3
collision shaft / funnel: 0.000 mm^3
collision bridge / funnel: 0.000 mm^3
collision rotor / shaft: 0.000 mm^3
collision shaft / bridge: 0.000 mm^3
Saved turbine_rotor.stl: size 55 x 55 x 24 mm, one piece: True
Saved turbine_shaft.stl: size 12 x 12 x 68 mm, one piece: True
Saved turbine_bridge.stl: size 134 x 134 x 8 mm, one piece: True
```

The script places all parts in their working positions inside the funnel and
checks they don't collide. **0 means no collision.** If any value is above 0,
the script stops and names the two parts that hit each other.

## 2. The three parts

| Part | Job |
|---|---|
| **Bridge** | Bar resting across the funnel rim. A ring hugs the outside of the collar to keep it centred (shallow enough to clear the inlet pipe). A slot in the bar holds the shaft. |
| **Shaft** | The axle. Its thin neck slides sideways into the slot; the head rests on top of the bar. A 45° cone near the bottom carries the rotor. |
| **Rotor** | Hub + 6 twisted blades. Spins freely on the shaft. The blade tips follow the funnel's curve at a fixed gap from the wall. |

**Blade direction:** the inlet pipe makes the water swirl **counter-clockwise
seen from above**. A positive `BLADE_TWIST` angles the blades so that water
running down them pushes the rotor in that same direction.

## 3. Settings

All in millimetres, at the top of `vortex_turbine.py`:

| Setting | Default | What it changes |
|---|---|---|
| `ROTOR_BOTTOM`, `ROTOR_TOP` | 64, 88 | Where the rotor sits, measured from the funnel's foot |
| `GAP` | 2 | Space between blade tips and the funnel wall |
| `BLADES` | 6 | Number of blades |
| `BLADE_THICK` | 2.4 | Blade thickness |
| `BLADE_TWIST` | 45 | Blade twist, bottom to top. `0` = straight paddles |
| `SHAFT_RADIUS` | 4 | Axle radius |
| `CLEARANCE` | 0.5 | Play between moving parts (per side) |
| `HUB_RADIUS` | 7.5 | Rotor hub radius |
| `NECK_RADIUS` | 2 | Thin part of the axle in the slot |
| `BAR_WIDTH`, `BAR_THICK` | 16, 4 | Size of the bridge bar |
| `RING_DEPTH`, `RING_WALL` | 3.5, 2.4 | Centring ring around the collar |
| `FIT` | 0.4 | Gap between the ring and the collar |

The funnel's own sizes are read from `vortex_funnel.py`. **After changing the
funnel, re-run both scripts and reprint both.**

## 4. Print

All three parts are saved **upside down**, flat face on the bed, so **no
supports are needed**.

1. Import all three STL files onto one plate.
2. 0.2 mm layers, 3 walls, PETG.
3. **Brim on the shaft only** (tall and thin).
4. **Check the preview:** the rotor stands on its wide face, the shaft on its
   head, the bridge lies flat with the ring standing up. No supports.

| Problem | Fix |
|---|---|
| Supports appear | A part was rotated on import. Lay it on its flat face |

## 5. Assemble

1. Slide the **rotor onto the shaft** from the head end until it rests on the cone.
2. Slide the **shaft's neck into the slot** from the open edge of the bar.
3. Set the **bridge on the funnel** so the ring drops around the collar.
4. **Spin the rotor by finger.** It should turn freely without touching the wall.

| Problem | Fix |
|---|---|
| Rotor won't slide onto the shaft | `CLEARANCE = 0.7`, regenerate, reprint the rotor |
| Blades rub on the funnel wall | `GAP = 3.0`, regenerate, reprint the rotor |
| Neck tight in the slot | Clean the slot edges with a hobby knife |

## 6. Run it

1. Connect the hose and turn the tap on **gently**.
2. The rotor should turn **counter-clockwise** (seen from above) as the vortex forms.

| What you see | Try |
|---|---|
| Water overflows the rim | Less flow. The rotor slows the drain a little |
| Rotor barely moves | Print a second rotor with `BLADE_TWIST = 0` and compare |
| Rotor turns clockwise | Unexpected. Note it and try `BLADE_TWIST = -45` |

**Handle the neck gently:** it's 4 mm thick, enough to carry the rotor but easy
to snap if knocked.

## 7. Experiments

- Compare twisted (`45`) and straight (`0`) blades: count turns per 10 seconds
  in a slow-motion video (mark one blade with a marker pen).
- Try `BLADES = 3` vs `BLADES = 6`.
- Move the rotor higher (`ROTOR_BOTTOM = 74`, `ROTOR_TOP = 96`), where the
  water moves slower but over a wider circle.

Tip: the script always writes `turbine_rotor.stl`. Rename it before generating a
variant so you keep both.
