#!/usr/bin/env python3
"""
Stand for the Schauberger vortex funnel (vortex_funnel.py).

A ring with a sloped (conical) inside that matches the outside of the funnel's
cone, carried by legs that splay outward for stability. The funnel just drops
into the ring; the slope centres it. Below the funnel's foot there is open
space for a glass or jar to catch the water and to watch the outflow.

It prints as ONE piece, upside down: ring flat on the bed, legs growing upward.
That way every surface leans at a printable angle and no supports are needed.

All funnel sizes come from vortex_funnel.py, so if you change the funnel and
re-run both scripts, the stand still fits. vortex_cascade.py reuses
make_stand() to build the stands for the two tiers.

Run with the project's virtual environment:  .venv/bin/python funnel_stand.py
"""

import math                       # for tan and radians
import sys                        # for error exits
import manifold3d as mf           # solid modelling
import vortex_funnel as fn        # the funnel's settings and shapes
from vortex_funnel import write_stl

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
SPACE_BELOW  = 80.0    # free height between the table and the funnel's foot
SEAT_LOW     = 40.0    # the ring holds the funnel between these two heights,
SEAT_HIGH    = 50.0    #   measured up the funnel from its foot
RING_WALL    = 8.0     # thickness of the ring
FIT          = 0.3     # gap between ring and funnel (the funnel settles into it)
LEGS         = 3       # three legs never wobble, even on an uneven table
LEG_RADIUS   = 6.0     # legs are 12 mm thick
LEG_SPLAY    = 12.0    # how far the legs lean outward (degrees from vertical)
SEG          = 120     # slices around circles


def make_stand(funnel, space_below=SPACE_BELOW, seat_low=SEAT_LOW,
               seat_high=SEAT_HIGH, ring_wall=RING_WALL, fit=FIT, legs=LEGS,
               leg_radius=LEG_RADIUS, leg_splay=LEG_SPLAY):
    """Build a stand for `funnel` in the assembled position (funnel foot at z = 0,
    table at z = -space_below)."""
    if not 0 < seat_low < seat_high < funnel.z_curve_top:
        sys.exit("SEAT_LOW and SEAT_HIGH must be on the funnel's cone, low below high.")
    ring_out = funnel.cone_radius(seat_high) + fit + ring_wall   # outside of the ring
    table = -space_below

    # The seat: inside follows the funnel's cone (plus fit), outside is straight.
    ring = mf.Manifold.revolve(mf.CrossSection([[
        (funnel.cone_radius(seat_low) + fit, seat_low),
        (ring_out, seat_low),
        (ring_out, seat_high),
        (funnel.cone_radius(seat_high) + fit, seat_high),
    ]]), SEG)

    def leg(angle_deg):
        """One round leg, from the ring's outer edge down (and outward) to the
        table. Made as the 'hull' (a shrink-wrap) of a disc at each end."""
        drop = seat_low - table
        foot_r = ring_out + drop * math.tan(math.radians(leg_splay))
        top = mf.Manifold.cylinder(seat_high - seat_low, leg_radius, leg_radius,
                                   32).translate((ring_out, 0.0, seat_low))
        foot = mf.Manifold.cylinder(1.0, leg_radius, leg_radius, 32).translate(
            (foot_r, 0.0, table))
        return mf.Manifold.batch_hull([top, foot]).rotate((0.0, 0.0, angle_deg))

    parts = [ring] + [leg(360.0 * i / legs) for i in range(legs)]
    return mf.Manifold.batch_boolean(parts, mf.OpType.Add)


def settle_depth(funnel, fit=FIT):
    """How far the funnel sinks into the ring because of the fit gap."""
    return fit / ((funnel.outer_top_radius - funnel.base_radius) / funnel.z_curve_top)


def flip_for_print(part):
    """Turn upside down and set on the print bed (z = 0)."""
    p = part.rotate((180.0, 0.0, 0.0))
    return p.translate((0.0, 0.0, -p.bounding_box()[2]))


if __name__ == "__main__":
    funnel = fn.DEFAULT
    part = make_stand(funnel)

    # Fit check in the assembled position: the stand must not cut into the funnel.
    hit = (part ^ funnel.solid()).volume()
    print(f"collision stand / funnel: {hit:.3f} mm^3")
    if hit > 0.01:
        sys.exit("The stand hits the funnel: change the settings.")
    settle = settle_depth(funnel)
    print(f"The funnel settles {settle:.1f} mm into the ring, leaving "
          f"{SPACE_BELOW - settle:.0f} mm of space under its foot.")

    p = flip_for_print(part)
    write_stl("funnel_stand.stl", p)
    lo, hi = p.bounding_box()[:3], p.bounding_box()[3:]
    print(f"Saved funnel_stand.stl: size {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x "
          f"{hi[2]-lo[2]:.0f} mm, one piece: {len(p.decompose()) == 1}")
