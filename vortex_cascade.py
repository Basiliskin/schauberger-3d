#!/usr/bin/env python3
"""
Two-tier vortex cascade, sized for a 180 x 180 x 180 mm printer (Bambu A1 mini).

      hose --> [ upper funnel ]      sits in a tall stand whose legs reach
                     |                 down outside the whole lower tier
                     v  water falls
              [ swirl plate ]         turns the falling water into a swirl
              [ lower funnel ]        sits in a short stand
                     |
                     v  into a tray / sink

Everything is on one centre line, so the drain always lines up with the plate.

Five printed parts:
  cascade_upper_funnel.stl  smaller funnel WITH the hose inlet
  cascade_lower_funnel.stl  smaller funnel WITHOUT an inlet (fed from above)
  cascade_swirl_plate.stl   sits on the lower funnel's rim
  cascade_lower_stand.stl   short stand for the lower funnel
  cascade_tall_stand.stl    tall stand for the upper funnel

The script assembles every part in place, checks that no two parts collide
and that each part fits the printer, then saves them ready to print.

Run with the project's virtual environment:  .venv/bin/python vortex_cascade.py
"""

import itertools                  # for checking every pair of parts
import sys                        # for error exits
from vortex_funnel import Funnel, write_stl
from funnel_stand import make_stand, flip_for_print
from swirl_plate import make_plate, plate_top, set_on_bed, CUP_DEPTH, FLOOR

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
PRINTER_SIZE = 180.0   # largest part your printer can make, in every direction

# Both funnels share this shape (a smaller version of the main funnel).
SMALL = dict(top_radius=40.0, funnel_height=60.0, base_height=6.0,
             base_radius=18.0, wall=3.0)
UPPER = Funnel(**SMALL, outlet_radius=5.0, collar_height=18.0, has_inlet=True)
# The lower drain is a little wider so it can swallow everything the upper sends.
LOWER = Funnel(**SMALL, outlet_radius=6.0, collar_height=14.0, has_inlet=False)

LOWER_SPACE  = 30.0    # free height under the lower funnel (water runs out here)
DROP_GAP     = 10.0    # gap between the upper funnel's foot and the plate's rim
SEAT_LOW     = 25.0    # both stands grip their funnel between these heights,
SEAT_HIGH    = 33.0    #   measured up the funnel from its foot
LOWER_RING   = 6.0     # ring thickness of the short stand
LOWER_LEG    = 5.0     # leg radius of the short stand
TALL_LEG     = 7.0     # leg radius of the tall stand (thicker: it's tall)
CLEARANCE    = 5.0     # space between the tall stand's legs and the lower tier
FIT          = 0.3     # stand ring to funnel gap


def build():
    """Return every part in its assembled position (table at z = 0)."""
    # Lower tier.
    lower_foot = LOWER_SPACE
    lower_stand = make_stand(LOWER, space_below=LOWER_SPACE, seat_low=SEAT_LOW,
                             seat_high=SEAT_HIGH, ring_wall=LOWER_RING, fit=FIT,
                             leg_radius=LOWER_LEG, leg_splay=0.0)
    lower_reach = max(LOWER.outer_top_radius,                    # funnel / plate rim
                      LOWER.cone_radius(SEAT_HIGH) + FIT + LOWER_RING + LOWER_LEG)  # stand legs

    # Upper tier: its foot sits DROP_GAP above the plate's rim.
    upper_foot = lower_foot + plate_top(LOWER) + DROP_GAP
    leg_centre = lower_reach + CLEARANCE + TALL_LEG
    tall_ring = leg_centre - FIT - UPPER.cone_radius(SEAT_HIGH)
    tall_stand = make_stand(UPPER, space_below=upper_foot, seat_low=SEAT_LOW,
                            seat_high=SEAT_HIGH, ring_wall=tall_ring, fit=FIT,
                            leg_radius=TALL_LEG, leg_splay=0.0)

    up = lambda part, dz: part.translate((0.0, 0.0, dz))
    return {
        "upper_funnel": up(UPPER.solid(), upper_foot),
        "tall_stand":   up(tall_stand, upper_foot),
        "swirl_plate":  up(make_plate(LOWER), lower_foot),
        "lower_funnel": up(LOWER.solid(), lower_foot),
        "lower_stand":  up(lower_stand, lower_foot),
    }, upper_foot, lower_foot


# How each part lies on the bed: stands upside down, everything else upright.
PRINT_POSE = {"upper_funnel": set_on_bed, "lower_funnel": set_on_bed,
              "swirl_plate": set_on_bed, "lower_stand": flip_for_print,
              "tall_stand": flip_for_print}


if __name__ == "__main__":
    parts, upper_foot, lower_foot = build()

    # 1. No two parts may collide.
    for a, b in itertools.combinations(parts, 2):
        v = (parts[a] ^ parts[b]).volume()
        print(f"collision {a} / {b}: {v:.3f} mm^3")
        if v > 0.01:
            sys.exit(f"{a} hits {b}: change the settings.")

    # 2. A few heights worth knowing.
    drop = upper_foot - (lower_foot + LOWER.z_top - CUP_DEPTH + FLOOR)   # to the plate's floor
    total = upper_foot + UPPER.z_top
    print(f"Upper funnel's drain is {drop:.0f} mm above the plate's floor; "
          f"the whole cascade is {total:.0f} mm tall.")

    # 3. Every part must fit the printer, and be one piece. Then save.
    for name, part in parts.items():
        p = PRINT_POSE[name](part)
        lo, hi = p.bounding_box()[:3], p.bounding_box()[3:]
        size = [hi[i] - lo[i] for i in range(3)]
        if max(size) > PRINTER_SIZE:
            sys.exit(f"{name} is {max(size):.0f} mm: too big for the printer.")
        if len(p.decompose()) != 1:
            sys.exit(f"{name} came out in several pieces.")
        write_stl(f"cascade_{name}.stl", p)
        print(f"Saved cascade_{name}.stl: size {size[0]:.0f} x {size[1]:.0f} x "
              f"{size[2]:.0f} mm")
