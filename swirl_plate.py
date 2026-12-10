#!/usr/bin/env python3
"""
Swirl plate: turns water falling straight down into a spinning vortex.

A funnel only forms a vortex when water enters sideways along its wall. Water
poured (or dripping from another funnel) into the centre just drains. The swirl
plate fixes that: it is a shallow cup that hangs in the funnel's collar. Water
lands in the middle, spreads out, and drops through slanted slots near the
edge. Each slot leans 45 degrees sideways, so every jet leaves moving along
the wall - counter-clockwise seen from above, like the hose inlet.

A 45-degree cone around the top rests on the funnel's rim and centres the plate.

Prints upright (floor on the bed). The slots and the cone lean at 45 degrees,
so no supports are needed.

Used by vortex_cascade.py for the lower tier. Run on its own, it makes a plate
for the funnel in vortex_funnel.py, so you can pour a jug in without a hose.

Run with the project's virtual environment:  .venv/bin/python swirl_plate.py
"""

import sys                        # for error exits
import manifold3d as mf           # solid modelling
import vortex_funnel as fn        # the funnel blueprint
from vortex_funnel import write_stl, spin

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
CUP_DEPTH   = 10.0    # how far the cup hangs down into the collar
FLOOR       = 5.0     # floor thickness (longer slots steer the water better)
CUP_WALL    = 2.0     # cup wall thickness
FIT         = 0.4     # gap between the cup and the collar wall (per side)
SLOTS       = 8       # number of slanted slots
SLOT_WIDTH  = 4.0     # slot size across (toward the centre)
SLOT_LENGTH = 6.0     # slot size along the wall
SLOT_TILT   = 45.0    # sideways lean of the slots (degrees). 45 prints cleanly


def make_plate(funnel, cup_depth=CUP_DEPTH, floor=FLOOR, cup_wall=CUP_WALL,
               fit=FIT, slots=SLOTS, slot_width=SLOT_WIDTH,
               slot_length=SLOT_LENGTH, slot_tilt=SLOT_TILT):
    """Build the plate in its working position on `funnel` (funnel foot at z = 0)."""
    if funnel.collar_height < cup_depth + 2:
        sys.exit("The cup is deeper than the collar: make CUP_DEPTH smaller.")
    r_cup = funnel.top_radius - fit               # outside of the cup
    z_bottom = funnel.z_top - cup_depth           # underside of the floor
    # The cone starts `fit` below the rim so it touches the rim's inner edge exactly.
    z_cone = funnel.z_top - fit
    z_rim = z_cone + (funnel.outer_top_radius - r_cup)   # 45 degrees: rise = spread
    cup = spin([
        (0.0, z_bottom),                          # centre of the floor, underneath
        (r_cup, z_bottom),                        # edge of the floor
        (r_cup, z_cone),                          # up the outside of the cup
        (funnel.outer_top_radius, z_rim),         # 45-degree cone resting on the rim
        (r_cup - cup_wall, z_rim),                # flat top of the rim
        (r_cup - cup_wall, z_bottom + floor),     # down the inside of the cup
        (0.0, z_bottom + floor),                  # centre of the floor, on top
    ])
    # Slanted slots near the edge of the floor.
    r_slot = r_cup - cup_wall - slot_width / 2 - 1.0
    cutters = []
    for i in range(slots):
        s = mf.Manifold.cube((slot_width, slot_length, 3 * floor), True)
        # Lean the slot sideways. +tilt about X makes water going down move
        # toward +y here, which is counter-clockwise seen from above.
        s = s.rotate((slot_tilt, 0.0, 0.0)).translate((r_slot, 0.0, z_bottom + floor / 2))
        cutters.append(s.rotate((0.0, 0.0, 360.0 * i / slots)))
    return cup - mf.Manifold.batch_boolean(cutters, mf.OpType.Add)


def plate_top(funnel, fit=FIT):
    """Height of the plate's rim above the funnel's foot."""
    return funnel.z_top - fit + (funnel.outer_top_radius - (funnel.top_radius - fit))


def set_on_bed(part):
    """Move a part so its lowest point sits on the print bed (z = 0)."""
    return part.translate((0.0, 0.0, -part.bounding_box()[2]))


if __name__ == "__main__":
    funnel = fn.DEFAULT
    plate = make_plate(funnel)
    hit = (plate ^ funnel.solid()).volume()
    print(f"collision plate / funnel: {hit:.3f} mm^3")
    if hit > 0.01:
        sys.exit("The plate hits the funnel: change the settings.")
    p = set_on_bed(plate)
    write_stl("swirl_plate.stl", p)
    lo, hi = p.bounding_box()[:3], p.bounding_box()[3:]
    print(f"Saved swirl_plate.stl: size {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x "
          f"{hi[2]-lo[2]:.0f} mm, one piece: {len(p.decompose()) == 1}, "
          f"{SLOTS} slots (genus {p.genus()})")
