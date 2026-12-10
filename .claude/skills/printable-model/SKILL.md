---
name: printable-model
description: Design, combine or adapt a parametric 3D-printable model in the schauberger-3d project (Python + manifold3d → STL). Use when adding a new model, combining existing models into an assembly, resizing a model for another one, or changing a shared blueprint.
---

The user prints on a **Bambu A1 mini (180 × 180 × 180 mm, FDM, 0.4 mm nozzle)**; that size is from memory, so treat it as unconfirmed until the user confirms it. They want **complete files** and plain-language explanations: every new term explained once, with an everyday comparison. Keep the facts you checked apart from your advice. Say honestly when a Schauberger claim is unproven, and label display pieces as display pieces.

The project's `README.md` lists every model, script and playbook. Read it first, then read the scripts you will reuse: the code is the source of truth for every builder's signature.

## Steps

### 1. Pin the design

Settle what the model is for (an experiment to measure, a fitting part, or a display piece), which existing models it touches, and its print pose. When a goal hides a physics catch (e.g. water falling into a funnel's centre won't spin), tell the user before building, and propose the fix.

**Done when** you can state, in one paragraph, the parts, how they connect, how each lies on the bed, and what the user will test or look at.

### 2. Build on the blueprints

Write one script per model in the project root, in the house style:

- A docstring explaining the idea and the build in numbered plain steps.
- A **SETTINGS block** at the top: every size a named constant in mm, each with a one-line comment.
- Reuse, never copy: `Funnel` (blueprint: `.solid()`, `.cone_radius(z)`, `.wall_radius(z)`, `.z_top`, `has_inlet`), `spin`, `write_stl`, `describe` from `vortex_funnel.py`; `make_stand`, `flip_for_print` from `funnel_stand.py`; `make_plate`, `plate_top`, `set_on_bed` from `swirl_plate.py`.
- Build every part in its **assembled position** (funnel foot or table at z = 0). Derive positions from the blueprints rather than typing numbers. Only at save time move each part into its **print pose**.
- A `check` step that `sys.exit`s with a plain-language fix ("Wall too thin … increase WALL") for every setting combination that can't print or fit.
- When a model depends on another, make it read the other's sizes so the two stay in sync.

When the new model needs a shared module changed (e.g. a new `Funnel` option), run the **fingerprint** guard: `shasum *.stl` to a scratch file first; after the change, re-run every script and `shasum -c` the saved fingerprints. Every existing file must come out byte-identical.

### 3. Verify

Run the script, then `.venv/bin/python tools/check_stl.py <new stl files>`.

**Done when every one holds:**

- Each pair of parts in the assembly reports `0.000 mm^3` collision (use `itertools.combinations`, include the funnel it sits on).
- Each part is one piece (`len(part.decompose()) == 1`) and its genus matches the number of intended through-holes (genus = tunnels: drain, bore, slots).
- Each part fits the printer: largest bounding-box side ≤ `PRINTER_SIZE` (180).
- `check_stl.py` prints `OK` for every file (watertight, on the bed).
- Every geometric claim you will make to the user (a feature exists, a direction is right, a slot goes through) was checked numerically: slice areas, contour counts, bounding boxes, genus.

### 4. Document

- Add `playbooks/<model>.md` following [references/playbook-template.md](references/playbook-template.md), pasting the script's **real** output.
- Add the model to `README.md`: the model table, the "Everyday use" commands, and the project layout.
- If the model depends on another, add the re-run note to that model's playbook and to the README dependency note.

**Done when** the playbook's "You should see" block matches a fresh run character for character.

### 5. Report

Tell the user: the files with size, pose and supports; how it works in plain steps; what you verified; anything changed in existing scripts (and that the fingerprints matched); honest notes on the untested parts; the cheapest first print to test the riskiest idea.

## Geometry gotchas (verified with manifold3d 4.0.0)

- `Manifold.revolve(CrossSection, segments)` spins around the 2D Y axis, which becomes Z, and keeps only x ≥ 0: outline points are `(radius, height)`.
- `Manifold.extrude(cs, h, divisions, twist_degrees)`: a positive twist turns the top **counter-clockwise** seen from above.
- `.rotate((45, 0, 0))` tilts a vertical stick's top toward **−y**. A slot leaned this way at +x sends falling water toward +y: counter-clockwise.
- The funnel inlet makes water swirl **counter-clockwise** seen from above. Blades and slots that should work with it lean the same way.
- `trim_by_plane((0, 0, 1), z)` keeps everything **above** z.
- `CrossSection.offset(-wall)` shrinks a 2D shape: the easy way to make a hollow shell of any outline.
- Booleans: `+` union, `-` difference, `^` intersection. Make cutting solids poke 1 mm past the faces they cut, so the cuts go cleanly through.
- STL check with rounded coordinates can report false bad edges on twisted parts; `check_stl.py` uses exact positions.

## Print rules

- Nothing leans more than **45°** from vertical, except thick shells (≥ 2.4 mm wall), which tolerate ~60° because each layer still rests on the one below.
- Pick the print pose so that holds, flipping parts upside down when needed (stands print ring-down). A 45° cone replaces any flat ledge.
- Supports only when unavoidable (the funnel's side pipe): tree, build plate only, and say so in the playbook.
- Clearances: 0.3 mm for parts that just sit in each other, 0.4–0.5 mm per side for moving parts, 0.25 mm per side for a slide-in slot.
- Walls 2.4 mm (6 nozzle lines); a 1.2 mm minimum enforced by the `check` step.
- Brim for anything tall and thin.
