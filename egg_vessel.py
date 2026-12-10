#!/usr/bin/env python3
"""
Egg-shaped water vessel, after Schauberger's egg-shaped storage containers,
plus a slip-on lid.

The egg outline is an ellipse made lopsided: one end is wider than the other.
We draw the whole 2D egg, shrink a copy inward by the wall thickness (an
"offset"), spin both around the centre line and subtract the inside from the
outside. A short neck at the top takes the lid.

Printing: the bottom of the egg is cut flat so it stands on the bed, at a
height where the side leans no more than about 60 degrees, which a 0.4 mm
nozzle bridges layer by layer. The lid prints top-down. No supports.

A display piece: it holds water, but there is nothing to measure.

Output: egg_vessel.stl and egg_lid.stl
Run with the project's virtual environment:  .venv/bin/python egg_vessel.py
"""

import math                       # for sin, cos, pi, atan, degrees
import sys                        # for error exits
import manifold3d as mf           # solid modelling
from vortex_funnel import write_stl, spin

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
EGG_HEIGHT     = 150.0   # height of the full egg shape (before the flat cut)
EGG_WIDTH      = 105.0   # widest diameter
LOPSIDED       = 0.15    # how much wider one end is (0 = plain ellipse)
POINTY_END_UP  = True    # True: wide end at the bottom, pointy end up
WALL           = 2.4     # wall thickness (6 lines of a 0.4 mm nozzle)
FLOOR          = 3.0     # floor thickness
MAX_LEAN       = 60.0    # cut the bottom where the side leans this much (degrees)
NECK_RADIUS    = 15.0    # inside radius of the opening at the top
NECK_HEIGHT    = 12.0    # how far the neck sticks up out of the egg
LID_FIT        = 0.3     # gap between lid and neck (per side)
PRINTER_SIZE   = 180.0
STEPS          = 240     # points around the egg outline
SEG            = 160     # slices around circles


def egg_outline():
    """Points (x, z) around the whole 2D egg, centred on (0, 0)."""
    a, b = EGG_HEIGHT / 2, EGG_WIDTH / 2
    k = LOPSIDED if POINTY_END_UP else -LOPSIDED
    pts = []
    for i in range(STEPS):
        t = 2 * math.pi * i / STEPS
        z = -a * math.cos(t)                         # bottom (t = 0) to top (t = pi) and back
        x = b * math.sin(t) * (1 + k * math.cos(t))  # cos(t) > 0 near the bottom -> wider there
        pts.append((x, z))
    # Scale x so the widest point really is EGG_WIDTH.
    widest = max(abs(p[0]) for p in pts)
    return [(x * b / widest, z) for x, z in pts]


def right_half(outline):
    """(radius, z) points on the right-hand side, bottom to top."""
    side = [(x, z) for x, z in outline if x >= 0]
    return sorted(side, key=lambda p: p[1])


def cut_height(outline):
    """Lowest height where the side leans no more than MAX_LEAN from vertical."""
    side = right_half(outline)
    for (r1, z1), (r2, z2) in zip(side, side[1:]):
        lean = math.degrees(math.atan2(abs(r2 - r1), abs(z2 - z1) or 1e-9))
        if r2 > r1 and lean <= MAX_LEAN:             # still on the lower, widening part
            return z1
    sys.exit("Couldn't find a printable place to cut the bottom: raise MAX_LEAN.")


def vessel():
    outline = egg_outline()
    outer_2d = mf.CrossSection([outline])
    inner_2d = outer_2d.offset(-WALL, mf.JoinType.Round)
    outer = mf.Manifold.revolve(outer_2d, SEG)       # revolve keeps only x >= 0
    inner = mf.Manifold.revolve(inner_2d, SEG)
    z_cut = cut_height(outline)
    top = max(z for _, z in outline)

    # The neck starts where the egg has narrowed to the neck's outside width,
    # so it grows smoothly out of the shell.
    neck_out = NECK_RADIUS + WALL
    z_neck = max(z for r, z in right_half(outline) if r >= neck_out) - 1.0
    neck_len = top + NECK_HEIGHT - z_neck
    neck = mf.Manifold.cylinder(neck_len, neck_out, neck_out, SEG).translate((0.0, 0.0, z_neck))
    bore = mf.Manifold.cylinder(neck_len + 1.0, NECK_RADIUS, NECK_RADIUS, SEG).translate(
        (0.0, 0.0, z_neck))
    hollow = inner.trim_by_plane((0.0, 0.0, 1.0), z_cut + FLOOR)  # keep only above the floor
    body = (outer + neck) - hollow - bore
    body = body.trim_by_plane((0.0, 0.0, 1.0), z_cut)            # flat bottom
    return body.translate((0.0, 0.0, -z_cut)), hollow.volume(), z_cut


def lid():
    """A cap that slips over the neck: flat top + skirt. Printed top-down."""
    inner = NECK_RADIUS + WALL + LID_FIT
    outer = inner + WALL
    skirt = 8.0
    return spin([(0.0, 0.0), (outer, 0.0), (outer, WALL + skirt),
                 (inner, WALL + skirt), (inner, WALL), (0.0, WALL)], SEG)


def report(name, part):
    lo, hi = part.bounding_box()[:3], part.bounding_box()[3:]
    size = [hi[i] - lo[i] for i in range(3)]
    if max(size) > PRINTER_SIZE:
        sys.exit(f"{name} is {max(size):.0f} mm: too big for the printer.")
    print(f"Saved {name}: size {size[0]:.0f} x {size[1]:.0f} x {size[2]:.0f} mm, "
          f"one piece: {len(part.decompose()) == 1}")


if __name__ == "__main__":
    body, capacity, z_cut = vessel()
    write_stl("egg_vessel.stl", body)
    report("egg_vessel.stl", body)
    print(f"Flat foot cut {z_cut + EGG_HEIGHT / 2:.0f} mm up the egg; "
          f"holds about {capacity / 1e6:.2f} litres.")
    cap = lid()
    write_stl("egg_lid.stl", cap)
    report("egg_lid.stl", cap)
