#!/usr/bin/env python3
"""
Schauberger-style hyperbolic vortex funnel with a sideways (tangential) inlet
pipe -> STL file for 3D printing.

How it works, in short:
  1. We draw the 2D outline of the outside of the funnel and of the hollow
     inside, as seen when you cut the funnel in half from top to bottom.
  2. We spin each outline 360 degrees around the centre line, like clay on a
     potter's wheel. That gives two solids: the outer body and the cavity.
  3. We add a pipe that meets the inner wall sideways (tangentially), so the
     water enters along the wall and starts spinning by itself.
  4. Final part = outer body + pipe, minus the cavity, minus the pipe's bore.
     ("minus" = a boolean cut, done by the manifold3d library.)
  5. We save the result as triangles in an STL file for Bambu Studio.

The inner wall is a hyperbola: height = A - B / radius**POWER.
  POWER = 1  -> the classic "hyperbolic funnel" (radius x height stays constant).
  POWER = 2  -> the true shape of a free water vortex surface (steeper throat).

Above the hyperbola sits a straight-walled "collar". The inlet pipe feeds the
collar; the water swirls round it and then spirals down the hyperbola.

Other scripts (turbine, stand, swirl plate, cascade) reuse this file: the
`Funnel` class below is the blueprint, and DEFAULT is the funnel built from the
SETTINGS block.

Run with the project's virtual environment:  .venv/bin/python vortex_funnel.py
"""

import struct                 # for writing the binary STL format
import sys                    # for the optional output filename and error exits
from dataclasses import dataclass
import numpy as np            # number arrays, used by manifold3d
import manifold3d as mf       # solid modelling: spin, cylinders, boolean cuts

# ----------------------------------------------------------------------------
# SETTINGS - all sizes in millimetres. Change these and re-run the script.
# ----------------------------------------------------------------------------
TOP_RADIUS    = 60.0   # inner radius of the collar / wide opening (120 mm across)
OUTLET_RADIUS = 6.0    # radius of the drain hole at the bottom (12 mm across)
FUNNEL_HEIGHT = 90.0   # height of the curved (hyperbolic) part
BASE_HEIGHT   = 8.0    # straight drain hole through the solid base
BASE_RADIUS   = 25.0   # radius of the flat foot that sits on the print bed
WALL          = 4.0    # wall thickness of the collar and width of the top rim
COLLAR_HEIGHT = 22.0   # straight vertical section at the top that the pipe feeds
POWER         = 1.0    # 1 = hyperbolic funnel, 2 = physical vortex shape

PIPE_OUTER_DIAMETER = 12.5   # slides into a 1/2-inch (12.7 mm) hose
PIPE_INNER_DIAMETER = 8.5    # the water channel inside the pipe
PIPE_STICK_OUT      = 30.0   # how far the pipe reaches past the funnel's outside

CURVE_STEPS = 120      # points along the curve (more = smoother)
SEGMENTS    = 180      # slices around circles (more = rounder)


def spin(outline, segments=SEGMENTS):
    """Turn a 2D outline of (radius, height) points into a solid of revolution.

    manifold3d spins around its 2D Y axis and turns that axis into 3D Z, so
    (radius, height) maps straight onto (x, z).
    """
    return mf.Manifold.revolve(mf.CrossSection([outline]), segments)


def pipe_along_x(radius, x_start, x_end, y, z):
    """A round bar lying along the X axis, from x_start to x_end."""
    bar = mf.Manifold.cylinder(x_end - x_start, radius, radius, SEGMENTS // 4)
    # The cylinder is made standing along Z; turn it 90 degrees to lie along X.
    return bar.rotate((0.0, 90.0, 0.0)).translate((x_start, y, z))


@dataclass
class Funnel:
    """Blueprint of one funnel. Every size is in millimetres; the foot is at z = 0."""
    top_radius: float = TOP_RADIUS
    outlet_radius: float = OUTLET_RADIUS
    funnel_height: float = FUNNEL_HEIGHT
    base_height: float = BASE_HEIGHT
    base_radius: float = BASE_RADIUS
    wall: float = WALL
    collar_height: float = COLLAR_HEIGHT
    power: float = POWER
    has_inlet: bool = True                     # False = no side pipe (fed from above)
    pipe_outer_diameter: float = PIPE_OUTER_DIAMETER
    pipe_inner_diameter: float = PIPE_INNER_DIAMETER
    pipe_stick_out: float = PIPE_STICK_OUT

    # Handy derived sizes.
    @property
    def z_curve_top(self):        # where the hyperbola meets the collar
        return self.base_height + self.funnel_height

    @property
    def z_top(self):              # top of the part
        return self.z_curve_top + self.collar_height

    @property
    def outer_top_radius(self):   # outside radius of the collar
        return self.top_radius + self.wall

    def wall_radius(self, z):
        """Inner radius of the curved wall at height z: height = A - B / r**POWER."""
        z0, z1 = self.base_height, self.z_curve_top
        inv_out = 1.0 / self.outlet_radius ** self.power
        inv_top = 1.0 / self.top_radius ** self.power
        B = (z1 - z0) / (inv_out - inv_top)
        A = z0 + B * inv_out
        return (B / (A - z)) ** (1.0 / self.power)

    def cone_radius(self, z):
        """Outside radius of the funnel's cone at height z (below the collar)."""
        return self.base_radius + (self.outer_top_radius - self.base_radius) * z / self.z_curve_top

    def inner_curve(self):
        """Points (radius, height) along the hyperbolic inner wall, bottom to top."""
        z0, z1 = self.base_height, self.z_curve_top
        points = []
        for i in range(CURVE_STEPS + 1):
            z = z0 + (z1 - z0) * i / CURVE_STEPS    # even steps in height
            points.append((self.wall_radius(z), z))
        return points

    def outer_body(self):
        """The solid outside shape: flat foot, cone, then a straight collar."""
        return spin([
            (0.0, 0.0),                                   # centre of the foot
            (self.base_radius, 0.0),                      # edge of the foot
            (self.outer_top_radius, self.z_curve_top),    # cone up to the collar
            (self.outer_top_radius, self.z_top),          # straight collar up to the rim
            (0.0, self.z_top),                            # back to the centre at the top
        ])

    def cavity(self):
        """The hollow inside, as a solid we will cut away. It pokes out of the top
        and bottom by 1 mm so the cuts go cleanly through."""
        pts = [(0.0, -1.0), (self.outlet_radius, -1.0)]   # drain hole, through the bottom
        pts += self.inner_curve()                          # up the hyperbolic wall
        pts += [(self.top_radius, self.z_top + 1.0),       # straight up the collar
                (0.0, self.z_top + 1.0)]
        return spin(pts)

    def inlet(self):
        """Return (pipe solid, bore to cut). The pipe's axis runs along X at a
        distance from the centre chosen so the bore's outer edge is flush with
        the collar wall: the water enters exactly along the wall (tangentially).
        Water entering at +y and flowing toward -x swirls counter-clockwise
        seen from above."""
        r_out = self.pipe_outer_diameter / 2
        r_in = self.pipe_inner_diameter / 2
        y = self.top_radius - r_in                        # offset from the centre line
        z = self.z_curve_top + self.collar_height / 2     # halfway up the collar
        # Where the pipe's axis leaves the outside of the collar.
        x_wall = (self.outer_top_radius ** 2 - y ** 2) ** 0.5
        x_end = x_wall + self.pipe_stick_out
        solid = pipe_along_x(r_out, 0.0, x_end, y, z)
        bore = pipe_along_x(r_in, -1.0, x_end + 1.0, y, z)
        return solid, bore

    def inlet_top(self):
        """Height of the top of the inlet pipe (or of the foot if there is none)."""
        if not self.has_inlet:
            return 0.0
        return self.z_curve_top + self.collar_height / 2 + self.pipe_outer_diameter / 2

    def check(self):
        """Stop early with a clear message if the numbers can't make a good part."""
        if self.has_inlet:
            if self.pipe_inner_diameter >= self.pipe_outer_diameter - 2.4:
                sys.exit("Pipe wall under 1.2 mm: make PIPE_INNER_DIAMETER smaller.")
            if self.collar_height < self.pipe_outer_diameter + 4:
                sys.exit("Collar too short for the pipe: raise COLLAR_HEIGHT.")
        # The outer cone must stay outside the inner curve with at least 1.2 mm.
        for r, z in self.inner_curve():
            outer = self.cone_radius(z)
            if outer - r < 1.2:
                sys.exit(f"Wall too thin ({outer - r:.2f} mm) at height {z:.1f} mm. "
                         "Increase WALL or BASE_RADIUS.")

    def solid(self):
        """The finished funnel: body (+ pipe) minus cavity (minus bore)."""
        self.check()
        if not self.has_inlet:
            return self.outer_body() - self.cavity()
        pipe, bore = self.inlet()
        return (self.outer_body() + pipe) - self.cavity() - bore


# The funnel described by the SETTINGS block, and the old names that the other
# scripts use for it.
DEFAULT = Funnel()
Z_CURVE_TOP = DEFAULT.z_curve_top
Z_TOP = DEFAULT.z_top
OUTER_TOP_RADIUS = DEFAULT.outer_top_radius
inner_curve = DEFAULT.inner_curve
outer_body = DEFAULT.outer_body
cavity = DEFAULT.cavity
inlet = DEFAULT.inlet


def write_stl(path, part):
    """Save the solid in the compact binary STL format."""
    mesh = part.to_mesh()
    verts = np.asarray(mesh.vert_properties)[:, :3]   # x, y, z of each corner
    tris = np.asarray(mesh.tri_verts)                 # 3 corner numbers per triangle
    with open(path, "wb") as f:
        f.write(b"Schauberger vortex funnel".ljust(80, b" "))  # 80-byte header
        f.write(struct.pack("<I", len(tris)))                   # triangle count
        for a, b, c in tris:
            pa, pb, pc = verts[a], verts[b], verts[c]
            n = np.cross(pb - pa, pc - pa)                      # facing direction
            n = n / (np.linalg.norm(n) or 1.0)
            f.write(struct.pack("<12f", *n, *pa, *pb, *pc))
            f.write(b"\x00\x00")                                # unused field


def describe(name, part):
    """One line with the size and health of a saved part."""
    lo, hi = part.bounding_box()[:3], part.bounding_box()[3:]
    return (f"Saved {name}: {part.num_tri()} triangles, "
            f"{part.volume() / 1000:.0f} cm^3 of solid, "
            f"size {hi[0]-lo[0]:.0f} x {hi[1]-lo[1]:.0f} x {hi[2]-lo[2]:.0f} mm, "
            f"one piece: {len(part.decompose()) == 1}, genus {part.genus()}.")


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "vortex_funnel.stl"
    part = DEFAULT.solid()
    if part.status() != mf.Error.NoError or part.is_empty():
        sys.exit(f"Modelling failed: {part.status()}")
    write_stl(out, part)
    print(describe(out, part))
