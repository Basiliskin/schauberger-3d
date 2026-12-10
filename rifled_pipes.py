#!/usr/bin/env python3
"""
Two test pipes for a fair experiment: one with spiral ridges inside (rifled,
after Schauberger's spiral pipes) and one smooth. Each pipe has a small
funnel-shaped cup on top so it is easy to pour into.

Fair test: ridges take up some of the space inside the pipe. To compare only
the *shape* and not the *size* of the opening, the smooth pipe is made just
wide enough that its opening has exactly the same area as the rifled one.

Output: pipe_rifled.stl and pipe_smooth.stl
Run with the project's virtual environment:  .venv/bin/python rifled_pipes.py
"""

import math                       # for pi and square roots
import manifold3d as mf           # solid modelling: extrude, twist, boolean cuts
from vortex_funnel import write_stl   # reuse the STL writer from the funnel script

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
BORE_RADIUS   = 8.0     # inside radius of the rifled pipe, measured to the wall (16 mm)
RIDGES        = 4       # number of spiral ridges inside
RIDGE_HEIGHT  = 2.0     # how far each rounded ridge sticks into the pipe
TURN_LENGTH   = 120.0   # pipe length for one full turn of the spiral (smaller = tighter)
RIGHT_HANDED  = True    # spiral direction; False twists the other way
PIPE_LENGTH   = 150.0   # length of the straight pipe part
WALL          = 2.4     # pipe wall thickness (6 lines of a 0.4 mm nozzle)
CUP_RADIUS    = 35.0    # inside radius at the top of the pouring cup (70 mm across)
SEGMENTS      = 96      # slices around circles (more = rounder)


def rifled_hole():
    """2D slice of the rifled opening: a circle with rounded ridges bitten out."""
    hole = mf.CrossSection.circle(BORE_RADIUS, SEGMENTS)
    for i in range(RIDGES):
        # A small circle centred on the wall makes a half-round ridge.
        bump = mf.CrossSection.circle(RIDGE_HEIGHT, SEGMENTS // 3)
        bump = bump.translate((BORE_RADIUS, 0.0)).rotate(360.0 * i / RIDGES)
        hole = hole - bump
    return hole


def bore_solid(hole, twisted):
    """Stretch the 2D opening along the pipe (with a twist for the rifled one).
    It runs 1 mm past both ends so the cut goes cleanly through."""
    height = PIPE_LENGTH + 2.0
    turns = height / TURN_LENGTH if twisted else 0.0
    twist = 360.0 * turns * (-1 if RIGHT_HANDED else 1)   # negative = clockwise going up
    solid = mf.Manifold.extrude(hole, height, int(height), twist)
    return solid.translate((0.0, 0.0, -1.0))


def cup(inner_radius):
    """Pouring cup on top: a 45-degree cone from the pipe opening out to CUP_RADIUS.
    45 degrees prints cleanly without supports."""
    z0 = PIPE_LENGTH
    rise = CUP_RADIUS - inner_radius        # 45 degrees: rise equals spread
    t = WALL * 1.5                          # horizontal thickness of a 45-degree wall
    outline = [
        (inner_radius, z0 - 1.0),           # 1 mm overlap with the pipe so they fuse
        (inner_radius + WALL, z0 - 1.0),
        (inner_radius + WALL, z0),
        (CUP_RADIUS + t, z0 + rise),        # outside of the cone, up to the rim
        (CUP_RADIUS, z0 + rise),            # across the rim
        (inner_radius, z0),                 # inside of the cone, back down
    ]
    return mf.Manifold.revolve(mf.CrossSection([outline]), SEGMENTS)


def pipe(hole, wall_radius, twisted):
    """Outer tube + cup, minus the opening."""
    tube = mf.Manifold.cylinder(PIPE_LENGTH, wall_radius + WALL,
                                wall_radius + WALL, SEGMENTS)
    return (tube + cup(wall_radius)) - bore_solid(hole, twisted)


def report(name, part, area):
    lo, hi = part.bounding_box()[:3], part.bounding_box()[3:]
    print(f"Saved {name}: opening area {area:.1f} mm^2, "
          f"size {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x {hi[2]-lo[2]:.0f} mm, "
          f"one piece: {len(part.decompose()) == 1}, genus {part.genus()}.")


if __name__ == "__main__":
    # Rifled pipe.
    hole = rifled_hole()
    area = hole.area()
    rifled = pipe(hole, BORE_RADIUS, twisted=True)
    write_stl("pipe_rifled.stl", rifled)
    report("pipe_rifled.stl", rifled, area)

    # Smooth pipe with the same opening area: area = pi * r^2  ->  r = sqrt(area / pi).
    r_smooth = math.sqrt(area / math.pi)
    smooth_hole = mf.CrossSection.circle(r_smooth, SEGMENTS)
    smooth = pipe(smooth_hole, r_smooth, twisted=False)
    write_stl("pipe_smooth.stl", smooth)
    report("pipe_smooth.stl", smooth, smooth_hole.area())
    print(f"Smooth pipe inside diameter: {2 * r_smooth:.2f} mm")
