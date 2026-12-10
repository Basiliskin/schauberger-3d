# Playbook: Spiral impeller (`spiral_impeller.py`)

A disc with 12 vanes that follow a logarithmic spiral, inspired by the curved
channels of Schauberger's "Repulsine". A display piece: the Repulsine's
claimed effects (levitation, free energy) have never been demonstrated.

## 1. Generate the model

```bash
.venv/bin/python spiral_impeller.py
```

**You should see:**
```
Saved spiral_impeller.stl: size 150 x 150 x 21 mm, one piece: True, genus 1 (1 = just the shaft hole)
```

## 2. How it's made

- **Logarithmic spiral**: `r = r0 × e^(b × angle)`, the curve of snail shells
  and whirlpools. Each vane follows it from the hub to the rim.
- Each vane is the spiral thickened to `VANE_THICK`, copied 12 times around.
- A cone trims the vane tops so they're tallest at the hub and slope down to
  the rim.
- The hub has a 6.4 mm hole: a 6 mm wooden dowel or metal rod slides in.

## 3. Settings

| Setting | Default | What it changes |
|---|---|---|
| `DISC_RADIUS`, `DISC_THICK` | 75, 3 | Disc size |
| `VANES` | 12 | Number of vanes |
| `VANE_THICK` | 2 | Vane thickness |
| `VANE_HIGH_HUB`, `VANE_HIGH_RIM` | 18, 4 | Vane height at the hub and at the rim |
| `SPIRAL_TURN` | 150 | How far each vane curls round (degrees). More = tighter curl |
| `HUB_RADIUS` | 12 | Solid centre |
| `SHAFT_HOLE` | 6.4 | Hole diameter |
| `CLOCKWISE` | `False` | Spiral direction seen from above |
| `PRINTER_SIZE` | 180 | The script refuses bigger parts |

## 4. Print

1. Disc flat on the bed, vanes up. No supports.
2. 0.2 mm layers, 3 walls, 15 % infill. Any material; try a silk PLA for looks.
3. **Check the preview:** 12 curved vanes rising from the disc, tallest at the centre.

| Problem | Fix |
|---|---|
| Dowel won't fit | `SHAFT_HOLE = 6.6` |
| Vanes too thin / wobbly | `VANE_THICK = 2.4` |
| Disc corners lift off the bed | Use a brim |

## 5. Play with it

- Push it onto a dowel and spin it by hand, or chuck the dowel in a drill
  (slow speed) and watch the spiral pattern.
- Spin it just under the surface of a bowl of water and watch the flow it makes.
