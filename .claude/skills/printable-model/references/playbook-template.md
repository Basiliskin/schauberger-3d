# Playbook template

Every playbook in `playbooks/` follows these sections, in this order. Look at
`playbooks/vortex-cascade.md` for a full example of an assembly and
`playbooks/egg-vessel.md` for a single part.

```markdown
# Playbook: <Model name> (`<script>.py`)

<Two or three sentences: what it is, what it's inspired by, experiment or display piece.>
**Needs:** <other printed parts, if any, and "with the same settings">.

## 1. Generate the model(s)

    .venv/bin/python <script>.py

**You should see:**
    <the script's real output, pasted from a fresh run>

<One line per non-obvious output value: what "collision 0.000", "genus N", "settles X mm" mean.>

## 2. How it works / How it's made

<Plain numbered steps or a part table: each part and its job. Direction or
fit reasoning (e.g. why the blades lean the way they do).>

## 3. Settings

| Setting | Default | What it changes |
|---|---|---|
<every SETTINGS constant>

<Which sizes come from another script, and the re-run note.>

## 4. Print

<Pose on the bed, supports or "No supports", brim, layer/walls/material.>
**Check the preview:** <what the user should see in the slicer.>

| Problem | Fix |
|---|---|

## 5. Assemble / Use it

<Numbered steps.>

| What you see | Try |
|---|---|

## 6. Experiments  (experiments only)

<Variants to print and compare; how to measure; a results table to fill in.>

**Honest note:** <what is untested or unproven.>
```

Rules:

- Every "You should see" block is pasted from a real run, never retyped.
- Every fix names the exact setting and value to try.
- Scripts overwrite their output file on every run: the playbook tells the
  user to rename a file before generating a variant.
