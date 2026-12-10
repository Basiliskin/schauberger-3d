#!/usr/bin/env python3
"""
Vortex turbine for the Schauberger funnel (vortex_funnel.py).

Three printed parts:
  turbine_bridge.stl - a bar that rests across the funnel's rim, with a ring
                       that hugs the outside of the collar to keep it centred.
                       A slot in the bar holds the shaft.
  turbine_shaft.stl  - the axle. Its thin "neck" slides sideways into the
                       bar's slot; its head rests on top of the bar; a cone at
                       the bottom carries the rotor.
  turbine_rotor.stl  - a hub with spiral blades. It spins freely on the shaft
                       inside the funnel's throat. Its outside follows the
                       funnel's own curve, kept GAP mm away from the wall.

Assembly: slide the rotor onto the shaft from the top (head end), slide the
shaft's neck into the bar's slot, then set the bridge on the funnel.

All sizes come from vortex_funnel.py, so if you change the funnel and re-run
both scripts, the turbine still fits.

Run with the project's virtual environment:  .venv/bin/python vortex_turbine.py
"""

import sys                        # for error exits
import manifold3d as mf           # solid modelling
import vortex_funnel as fn        # the funnel's settings and shapes
from vortex_funnel import write_stl

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
ROTOR_BOTTOM  = 64.0   # height of the rotor's bottom, measured from the funnel's foot
ROTOR_TOP     = 88.0   # height of the rotor's top
GAP           = 2.0    # space between blade tips and the funnel wall
BLADES        = 6      # number of blades
BLADE_THICK   = 2.4    # blade thickness
BLADE_TWIST   = 45.0   # how far each blade turns from bottom to top (degrees).
                       # Positive suits the funnel's counter-clockwise swirl
                       # (seen from above). Set 0 for straight paddles.

SHAFT_RADIUS  = 4.0    # axle radius (8 mm thick)
CLEARANCE     = 0.5    # extra space so moving parts don't stick (per side)
HUB_RADIUS    = 7.5    # outside radius of the rotor's hub
NECK_RADIUS   = 2.0    # thin part of the axle that sits in the bar's slot

BAR_WIDTH     = 16.0   # width of the bar across the rim
BAR_THICK     = 4.0    # thickness of the bar
RING_DEPTH    = 3.5    # how far the centring ring reaches down the collar
RING_WALL     = 2.4    # thickness of the centring ring
FIT           = 0.4    # gap between the ring and the collar (per side)

SEG = 96               # slices around circles

Z_RIM = fn.Z_TOP       # top of the funnel's rim = underside of the bar


def wall_radius(z):
    """Inner radius of the funnel's curved wall at height z (same formula as
    vortex_funnel.py: height = A - B / r**POWER)."""
    z0, z1 = fn.BASE_HEIGHT, fn.Z_CURVE_TOP
    inv_out = 1.0 / fn.OUTLET_RADIUS ** fn.POWER
    inv_top = 1.0 / fn.TOP_RADIUS ** fn.POWER
    B = (z1 - z0) / (inv_out - inv_top)
    A = z0 + B * inv_out
    return (B / (A - z)) ** (1.0 / fn.POWER)


def spin(outline):
    """Spin a (radius, height) outline around the vertical axis."""
    return mf.Manifold.revolve(mf.CrossSection([outline]), SEG)


def rotor():
    """Hub + twisted blades, trimmed to the funnel's shape minus GAP."""
    height = ROTOR_TOP - ROTOR_BOTTOM
    # The trimming shape: the funnel's inside, shrunk by GAP, between the two heights.
    steps = 40
    edge = [(wall_radius(ROTOR_BOTTOM + height * i / steps) - GAP,
             ROTOR_BOTTOM + height * i / steps) for i in range(steps + 1)]
    envelope = spin([(0.0, ROTOR_BOTTOM)] + edge + [(0.0, ROTOR_TOP)])
    # Blades: flat plates sticking out from the centre, twisted as they rise.
    reach = wall_radius(ROTOR_TOP) + 5.0           # longer than needed; trimmed later
    plates = [mf.CrossSection.square((reach, BLADE_THICK))
              .translate((0.0, -BLADE_THICK / 2)).rotate(360.0 * i / BLADES)
              for i in range(BLADES)]
    blades_2d = mf.CrossSection.batch_boolean(plates, mf.OpType.Add)
    blades = mf.Manifold.extrude(blades_2d, height, int(height * 2), BLADE_TWIST)
    blades = blades.translate((0.0, 0.0, ROTOR_BOTTOM)) ^ envelope   # ^ = keep the overlap
    hub = mf.Manifold.cylinder(height, HUB_RADIUS, HUB_RADIUS, SEG).translate(
        (0.0, 0.0, ROTOR_BOTTOM))
    hole = mf.Manifold.cylinder(height + 2, SHAFT_RADIUS + CLEARANCE,
                                SHAFT_RADIUS + CLEARANCE, SEG).translate(
        (0.0, 0.0, ROTOR_BOTTOM - 1))
    return (hub + blades) - hole


def shaft():
    """The axle, as an outline spun around the centre line (installed position).
    Every step is a 45-degree cone so it prints head-down without supports."""
    r, n = SHAFT_RADIUS, NECK_RADIUS
    head_bottom = Z_RIM + BAR_THICK               # the head rests on top of the bar
    neck_bottom = Z_RIM - 2.0                     # neck reaches a little below the bar
    seat = ROTOR_BOTTOM + CLEARANCE               # cone meets the rotor hole at ROTOR_BOTTOM
    return spin([
        (0.0, seat - 2.0 - 3.0),                  # bottom centre
        (r + 2.0, seat - 2.0 - 3.0),              # flange
        (r + 2.0, seat - 2.0),
        (r, seat),                                # 45-degree cone the rotor sits on
        (r, neck_bottom - (r - n)),               # long straight axle
        (n, neck_bottom),                         # 45-degree step down to the neck
        (n, head_bottom),                         # neck, through the bar's slot
        (r, head_bottom),                         # head
        (r, head_bottom + 3.0),
        (0.0, head_bottom + 3.0),
    ])


def bridge():
    """Bar across the rim + centring ring around the collar + slot for the neck."""
    ring_in = fn.OUTER_TOP_RADIUS + FIT
    ring_out = ring_in + RING_WALL
    bar = mf.Manifold.cube((2 * ring_out, BAR_WIDTH, BAR_THICK)).translate(
        (-ring_out, -BAR_WIDTH / 2, Z_RIM))
    bar = bar ^ mf.Manifold.cylinder(BAR_THICK, ring_out, ring_out, SEG).translate(
        (0.0, 0.0, Z_RIM))                        # round off the bar's ends
    ring = spin([(ring_in, Z_RIM - RING_DEPTH), (ring_out, Z_RIM - RING_DEPTH),
                 (ring_out, Z_RIM + BAR_THICK), (ring_in, Z_RIM + BAR_THICK)])
    slot_w = 2 * (NECK_RADIUS + CLEARANCE / 2)
    slot = mf.Manifold.cube((slot_w, BAR_WIDTH, BAR_THICK + 2)).translate(
        (-slot_w / 2, 0.0, Z_RIM - 1))            # from the centre out to one edge
    slot = slot + mf.Manifold.cylinder(BAR_THICK + 2, slot_w / 2, slot_w / 2,
                                       SEG).translate((0.0, 0.0, Z_RIM - 1))  # round end
    return (bar + ring) - slot


def flip_for_print(part):
    """Turn a part upside down and set it on the print bed (z = 0)."""
    p = part.rotate((180.0, 0.0, 0.0))
    return p.translate((0.0, 0.0, -p.bounding_box()[2]))


def overlap(a, b):
    """Volume shared by two parts; 0 means they don't collide."""
    return (a ^ b).volume()


if __name__ == "__main__":
    funnel_pipe, funnel_bore = fn.inlet()
    funnel = (fn.outer_body() + funnel_pipe) - fn.cavity() - funnel_bore
    parts = {"rotor": rotor(), "shaft": shaft(), "bridge": bridge()}

    # Fit checks in the assembled position: nothing may collide.
    checks = [("rotor", "funnel"), ("shaft", "funnel"), ("bridge", "funnel"),
              ("rotor", "shaft"), ("shaft", "bridge")]
    everything = dict(parts, funnel=funnel)
    for a, b in checks:
        v = overlap(everything[a], everything[b])
        print(f"collision {a} / {b}: {v:.3f} mm^3")
        if v > 0.01:
            sys.exit(f"{a} hits {b}: change the settings.")
    pipe_top = fn.Z_CURVE_TOP + fn.COLLAR_HEIGHT / 2 + fn.PIPE_OUTER_DIAMETER / 2
    if Z_RIM - RING_DEPTH <= pipe_top:
        sys.exit("Centring ring would hit the inlet pipe: make RING_DEPTH smaller.")

    # All three print upside down (flat face on the bed, no supports).
    for name, part in parts.items():
        p = flip_for_print(part)
        write_stl(f"turbine_{name}.stl", p)
        lo, hi = p.bounding_box()[:3], p.bounding_box()[3:]
        print(f"Saved turbine_{name}.stl: size {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f}"
              f" x {hi[2]-lo[2]:.0f} mm, one piece: {len(p.decompose()) == 1}")
