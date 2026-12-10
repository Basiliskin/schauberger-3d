# Schauberger 3D

Printable models inspired by Viktor Schauberger's ideas about water and vortices,
generated from Python code. Every model is **parametric**: change a number at the
top of a script, run it, and you get a new STL file ready for your slicer.

| Model | Script | Output | Playbook |
|---|---|---|---|
| Hyperbolic vortex funnel with tangential inlet | `vortex_funnel.py` | `vortex_funnel.stl` | [playbooks/vortex-funnel.md](playbooks/vortex-funnel.md) |
| Rifled vs. smooth test pipes | `rifled_pipes.py` | `pipe_rifled.stl`, `pipe_smooth.stl` | [playbooks/rifled-pipes.md](playbooks/rifled-pipes.md) |
| Vortex turbine for the funnel | `vortex_turbine.py` | `turbine_rotor.stl`, `turbine_shaft.stl`, `turbine_bridge.stl` | [playbooks/vortex-turbine.md](playbooks/vortex-turbine.md) |
| Stand for the funnel | `funnel_stand.py` | `funnel_stand.stl` | [playbooks/funnel-stand.md](playbooks/funnel-stand.md) |
| Swirl plate (vortex without a hose) | `swirl_plate.py` | `swirl_plate.stl` | [playbooks/swirl-plate.md](playbooks/swirl-plate.md) |
| Two-tier vortex cascade (fits 180 mm printers) | `vortex_cascade.py` | `cascade_*.stl` (5 parts) | [playbooks/vortex-cascade.md](playbooks/vortex-cascade.md) |
| Egg vessel with lid (display) | `egg_vessel.py` | `egg_vessel.stl`, `egg_lid.stl` | [playbooks/egg-vessel.md](playbooks/egg-vessel.md) |
| Spiral impeller (display) | `spiral_impeller.py` | `spiral_impeller.stl` | [playbooks/spiral-impeller.md](playbooks/spiral-impeller.md) |

> **An honest note.** The shapes are real and the vortex demos work. Some of
> Schauberger's bigger claims (free energy, "implosion" engines, levitation)
> have never been demonstrated. Treat these models as experiments: measure,
> compare, and let the results speak.

## How it works

Each script describes its model with plain geometry:

1. **Draw a 2D outline** (a profile, as if the part were cut in half).
2. **Spin or stretch it** into 3D: spin around the centre line (like a potter's
   wheel) or extrude upward with a twist.
3. **Combine solids** with boolean operations: add parts together, cut holes out.
4. **Check the result** (one piece, watertight, no collisions) and write an STL.

The solid modelling is done by the [manifold3d](https://github.com/elalish/manifold)
library, which always produces watertight meshes.

## Setup (once)

You need Python 3 (check with `python3 --version`).

```bash
cd schauberger-3d                       # go into the project folder
python3 -m venv .venv                   # make a private Python environment
.venv/bin/pip install -r requirements.txt   # install manifold3d and numpy into it
```

A **virtual environment** (`.venv`) is a private box of Python packages for this
project only, so nothing here affects the rest of your computer.

## Everyday use

```bash
.venv/bin/python vortex_funnel.py       # -> vortex_funnel.stl
.venv/bin/python rifled_pipes.py        # -> pipe_rifled.stl, pipe_smooth.stl
.venv/bin/python vortex_turbine.py      # -> turbine_*.stl
.venv/bin/python funnel_stand.py        # -> funnel_stand.stl
.venv/bin/python swirl_plate.py         # -> swirl_plate.stl
.venv/bin/python vortex_cascade.py      # -> cascade_*.stl
.venv/bin/python egg_vessel.py          # -> egg_vessel.stl, egg_lid.stl
.venv/bin/python spiral_impeller.py     # -> spiral_impeller.stl
```

Then open the STL files in your slicer (e.g. Bambu Studio: **File → Import**).

To change a model, open its script, edit the **SETTINGS** block at the top, and
run it again. Each script stops with a plain-language message if a setting would
make a part that can't be printed or doesn't fit.

> **The turbine, stand and swirl plate depend on the funnel.** They read the
> funnel's sizes from `vortex_funnel.py`. After changing the funnel's
> SETTINGS, re-run those scripts too and reprint, or the parts won't fit.
> The cascade defines its own smaller funnels, so it isn't affected.

## Making new models

In Claude Code, inside this folder, ask for a new model or a combination of
existing ones (or type `/printable-model`). The project skill in
`.claude/skills/printable-model/` makes Claude follow the same workflow every
time: reuse the blueprints, check fit and printability, write a playbook.

To check any STL yourself:

```bash
.venv/bin/python tools/check_stl.py *.stl
```

## General print settings

Recommended starting points for an FDM printer with a 0.4 mm nozzle (not yet confirmed by a real print):

| Setting | Value |
|---|---|
| Layer height | 0.2 mm |
| Walls | 3 (watertight for water use) |
| Infill | 15 % |
| Material | PETG for regular water use; PLA is fine for demos |
| Supports | Only where a playbook says so |

## Project layout

```
schauberger-3d/
├── README.md              # this file
├── requirements.txt       # Python packages and versions
├── vortex_funnel.py       # funnel model + reusable Funnel blueprint + STL writer
├── rifled_pipes.py        # test pipes
├── vortex_turbine.py      # turbine parts
├── funnel_stand.py        # stand for the funnel (reusable make_stand)
├── swirl_plate.py         # swirl plate (reusable make_plate)
├── vortex_cascade.py      # two-tier cascade
├── egg_vessel.py          # egg vessel + lid
├── spiral_impeller.py     # spiral impeller
├── tools/check_stl.py     # watertight / on-bed check for STL files
├── playbooks/             # step-by-step guides, one per script
├── .claude/skills/printable-model/   # Claude Code skill for new and combined models
└── *.stl                  # generated models (re-created by the scripts)
```
