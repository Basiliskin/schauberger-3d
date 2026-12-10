#!/usr/bin/env python3
"""
Spiral impeller, inspired by the curved channels of Schauberger's "Repulsine".

A flat disc with raised vanes that follow a logarithmic spiral - the curve of
snail shells and whirlpools, which Schauberger saw everywhere in nature. The
vanes are tallest at the hub and slope down toward the rim. A hole in the hub
fits a 6 mm dowel or rod, so you can spin it by hand or with a drill.

A display piece: the Repulsine's claimed effects (levitation, free energy) have
never been demonstrated. This one is for looking at and spinning.

Prints flat: disc on the bed, vanes growing up. No supports.

Output: spiral_impeller.stl
Run with the project's virtual environment:  .venv/bin/python spiral_impeller.py
"""

import math                       # for exp, cos, sin, pi
import sys                        # for error exits
import manifold3d as mf           # solid modelling
from vortex_funnel import write_stl, spin

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
DISC_RADIUS   = 75.0    # 150 mm across
DISC_THICK    = 3.0     # thickness of the base disc
VANES         = 12      # number of spiral vanes
VANE_THICK    = 2.0     # vane thickness (5 lines of a 0.4 mm nozzle)
VANE_HIGH_HUB = 18.0    # vane height at the hub
VANE_HIGH_RIM = 4.0     # vane height at the rim
SPIRAL_TURN   = 150.0   # how far each vane sweeps round from hub to rim (degrees)
HUB_RADIUS    = 12.0    # radius of the solid centre
SHAFT_HOLE    = 6.4     # hole diameter: a 6 mm dowel slides in
CLOCKWISE     = False   # spiral direction seen from above
PRINTER_SIZE  = 180.0
STEPS         = 80      # points along each vane
SEG           = 160     # slices around circles


def vane_outline():
    """2D outline of one vane: a thick strip along a logarithmic spiral.

    Log spiral: r = r0 * e^(b * angle). We pick b so the vane runs from the hub
    to the rim while sweeping SPIRAL_TURN degrees.
    """
    r0, r1 = HUB_RADIUS - 1.0, DISC_RADIUS - 1.0
    sweep = math.radians(SPIRAL_TURN) * (-1 if CLOCKWISE else 1)
    b = math.log(r1 / r0) / sweep
    centre = []
    for i in range(STEPS + 1):
        th = sweep * i / STEPS
        r = r0 * math.exp(b * th)
        centre.append((r * math.cos(th), r * math.sin(th)))
    left, right = [], []
    for i, (x, y) in enumerate(centre):
        # Direction along the curve, then step sideways by half the thickness.
        x0, y0 = centre[max(i - 1, 0)]
        x1, y1 = centre[min(i + 1, STEPS)]
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        nx, ny = -dy / n * VANE_THICK / 2, dx / n * VANE_THICK / 2
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    outline = left + right[::-1]
    # Make sure the points go round counter-clockwise (positive area).
    area = sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(outline, outline[1:] + outline[:1]))
    return outline if area > 0 else outline[::-1]


def impeller():
    disc = mf.Manifold.cylinder(DISC_THICK, DISC_RADIUS, DISC_RADIUS, SEG)
    one = mf.CrossSection([vane_outline()])
    all_vanes = mf.CrossSection.batch_boolean(
        [one.rotate(360.0 * i / VANES) for i in range(VANES)], mf.OpType.Add)
    vanes = mf.Manifold.extrude(all_vanes, DISC_THICK + VANE_HIGH_HUB)
    # Slope the tops: keep only what is under a cone from hub height to rim height.
    cone = spin([(0.0, 0.0),
                 (DISC_RADIUS, 0.0),
                 (DISC_RADIUS, DISC_THICK + VANE_HIGH_RIM),
                 (HUB_RADIUS, DISC_THICK + VANE_HIGH_HUB),
                 (0.0, DISC_THICK + VANE_HIGH_HUB)], SEG)
    vanes = vanes ^ cone
    hub = mf.Manifold.cylinder(DISC_THICK + VANE_HIGH_HUB, HUB_RADIUS, HUB_RADIUS, SEG)
    hole = mf.Manifold.cylinder(DISC_THICK + VANE_HIGH_HUB + 2, SHAFT_HOLE / 2,
                                SHAFT_HOLE / 2, 48).translate((0.0, 0.0, -1.0))
    return (disc + vanes + hub) - hole


if __name__ == "__main__":
    part = impeller()
    lo, hi = part.bounding_box()[:3], part.bounding_box()[3:]
    size = [hi[i] - lo[i] for i in range(3)]
    if max(size) > PRINTER_SIZE:
        sys.exit(f"The impeller is {max(size):.0f} mm: too big for the printer.")
    write_stl("spiral_impeller.stl", part)
    print(f"Saved spiral_impeller.stl: size {size[0]:.0f} x {size[1]:.0f} x "
          f"{size[2]:.0f} mm, one piece: {len(part.decompose()) == 1}, "
          f"genus {part.genus()} (1 = just the shaft hole)")
