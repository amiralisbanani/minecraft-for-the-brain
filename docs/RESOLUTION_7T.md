# Resolution and 7T scaling analysis

Date: 2026-12-31. Analysis for Minecraft for the Brain. All voxel
counts are scaled from the shipped data (1,423,745 brain voxels and a
143 x 181 x 155 = 4,011,865-voxel bounding box at 1 mm); solver costs are
order-of-magnitude estimates with stated assumptions, not benchmarks.
Measured file sizes are from the smoothing prototype audit (see MARGIN_SMOOTHING.md).

## The scaling law that runs everything

Halving voxel size multiplies voxel count by 8, interface/surface elements
by 4, and (for diffusion) the stable explicit time step divides by 4.
Everything below is that sentence with numbers attached.

| voxel size | brain voxels | bounding-box voxels | face edges (~3x brain) | label + 3 float32 fields, brain only | same, bounding box | interface faces (scaled) | surface triangles (~2x faces) |
|---|---|---|---|---|---|---|---|
| 4 mm | 22,246 | 62,685 | 66,738 | 0.3 MB | 0.8 MB | ~45,000 | ~90,000 |
| 2 mm | 177,968 | 501,483 | 533,904 | 2.3 MB | 6.5 MB | ~181,000 | ~362,000 |
| 1 mm | 1,423,745 | 4,011,865 | 4,271,235 | 18.5 MB | 52 MB | 723,425 (measured) | ~1.45 M |
| 0.7 mm | 4,150,860 | 11,696,399 | 12,452,580 | 54 MB | 152 MB | ~1.48 M | ~2.95 M |
| 0.5 mm | 11,389,960 | 32,094,920 | 34,169,880 | 148 MB | 417 MB | ~2.89 M | ~5.79 M |
| 0.35 mm | 33,206,880 | 93,571,195 | 99,620,641 | 432 MB | 1.22 GB | ~5.91 M | ~11.8 M |
| 0.25 mm | 91,119,680 | 256,759,360 | 273,359,040 | 1.18 GB | 3.34 GB | ~11.6 M | ~23.1 M |

Notes: "label + 3 float32 fields" = 13 bytes/voxel (uint8 label plus e.g.
concentration, effective diffusivity, margin). A transport solve needs at
least concentration + diffusivity + a few solver work vectors, so treat
these as floors, not totals. Compressed label files scale much more gently
than raw voxels (measured: 212 KB at 1 mm, 46 KB at 2 mm) because labels are
piecewise constant; float fields do not compress nearly as well (measured
margin field, clipped uint8: 1.39 MB at 1 mm, 204 KB at 2 mm).

## Solver cost: explicit is dead, implicit is a budget

Explicit finite-difference stability requires dt <= dx^2 / (6 D). With the
transport parameters already used in the validation work (tissue
Deff = 0.10 mm2/min; periarterial Deff = 60-95 mm2/min, Ray et al. 2021):

| voxel size | explicit dt limit, tissue D=0.10 | explicit steps for 48 h (tissue only) | explicit dt limit, periarterial D=95 |
|---|---|---|---|
| 4 mm | 26.7 min | 108 | 1.7 s |
| 2 mm | 6.7 min | 432 | 0.42 s |
| 1 mm | 1.67 min | 1,728 | 0.11 s |
| 0.7 mm | 0.82 min | 3,527 | 0.052 s |
| 0.5 mm | 0.42 min | 6,912 | 0.026 s |
| 0.25 mm | 0.10 min | 27,648 | 0.0066 s |

The periarterial values kill explicit stepping at every resolution, which
is why the explorer/validation solver is implicit (backward Euler +
preconditioned conjugate gradients). For implicit PCG, cost per time step
scales as iterations x edges. The condition number of the diffusion
operator grows like (L/dx)^2, so iteration count grows roughly like 1/dx
without a multigrid preconditioner. Assuming ~200 PCG iterations at 1 mm
and ~10 flops per edge per iteration (stated assumption, order of
magnitude only):

| voxel size | assumed PCG iterations/step | GFLOP per implicit step | 100 steps (48 h at ~30 min/step) |
|---|---|---|---|
| 4 mm | ~50 | 0.03 | 3 GFLOP |
| 2 mm | ~100 | 0.5 | 53 GFLOP |
| 1 mm | ~200 | 8.5 | 850 GFLOP |
| 0.7 mm | ~290 | 36 | 3.6 TFLOP |
| 0.5 mm | ~400 | 137 | 14 TFLOP |
| 0.25 mm | ~800 | 2,187 | 219 TFLOP |

Interpretation: 2-4 mm implicit transport is comfortably interactive in a
browser (the current design point; validation ran at 4 mm, 30,867 cells).
1 mm implicit transport is feasible offline or on a GPU and borderline in
browser JavaScript (hundreds of GFLOP per scenario, plus 52 MB of fields
before solver work vectors). 0.5 mm and finer is an offline/GPU regime:
memory (hundreds of MB), per-step cost (100+ GFLOP), and surface geometry
(~5.8 M triangles before decimation) all exceed a single-file browser
budget. A multigrid preconditioner would flatten the iteration growth and
is the single highest-leverage solver upgrade if finer grids are ever
needed; it changes constants, not the 8x-per-halving voxel law.

Accuracy side of the trade: the analytical shape validation measured mean
concentration error at 1 mm cells of +0.45% (slab) to +1.21% (sphere) at
Fo = 0.05, falling roughly fourfold per halving (+0.02% to +0.11% at
0.125 mm). Numerical error at 1 mm is already ~1%; the model's dominant
errors are physiological (mouse-derived Deff transplanted to human
geometry overpredicts tracer speed 6-24x; instant CSF loading; no explicit
perivascular network). Refining the grid before calibrating those
parameters would polish the smallest error term. Geometry error is the
exception: 2 mm majority labels disagree with 1 mm labels on 12.5% of brain
voxels (measured), and 4 mm aggregation mixes CSF shell into surface cortex
(cortex starts at c = 0.154 instead of 0 in validation runs). So: anatomy
and boundary conditions want 1 mm; transport dynamics are adequately
resolved at 2 mm once boundary mixing is handled, and 4 mm is a
qualitative/scenario resolution.

## What 7T actually offers, and what it does not

Ultra-high-field (7T) structural MRI routinely acquires whole-brain
0.5-0.75 mm isotropic T1-weighted volumes (e.g. MP2RAGE at 0.5 mm isotropic
in multimodal precision-MRI protocols; 0.6-0.75 mm in template-building and
clinical-pilot protocols), while diffusion MRI at 7T is still around
1.1 mm isotropic because SNR per voxel, distortion and scan time bind
harder than nominal gradient performance. Moving the explorer's substrate
from a 1 mm average atlas to a 0.5-0.7 mm 7T-derived segmentation would:

- multiply brain voxels by ~3-8x (4.2 M at 0.7 mm, 11.4 M at 0.5 mm) and
  interface triangles to ~3-5.8 M before decimation: an offline-meshing /
  level-of-detail / lazy-loading project, not a drop-in data swap;
- genuinely help thin structures that 1 mm labels struggle with (cortical
  ribbon at 2-4 mm thick is 2-4 voxels at 1 mm, 4-8 at 0.5 mm; small
  subcortical nuclei, hippocampal subfields, claustrum, thalamic nuclei
  are the structures 7T templates are built to depict);
- not fix the binding constraints, which are upstream of voxel size:
  segmentation of 112+ structures at 0.5 mm is not a push-button atlas
  product (registration error to a template is typically of order 1 mm or
  more, i.e. larger than the voxel), B1 inhomogeneity and SNR falloff at
  7T create their own label noise, and an average of many 7T brains blurs
  exactly the fine detail the resolution was bought for unless
  minimum-deformation averaging is used;
- not change transport conclusions: Deff/clearance calibration error
  (factor 6-24 in timing) dwarfs the ~1% numerical error at 1 mm, and no
  MRI field strength measures per-voxel Deff directly. 7T improves the
  *geometry* the transport runs on, not the *parameters*.

A defensible 7T path, if pursued: keep the 1 mm partition as the
interactive reference; add a 0.5-0.7 mm geometry as an offline-meshed,
decimated, lazily loaded detail view for selected structures (hippocampus,
thalamus, brainstem nuclei), with per-structure Dice/volume reporting
against the 1 mm labels exactly as in the smoothing prototype; keep
transport at 1-2 mm with boundary conditions derived from the fine
geometry (partial-volume fractions per coarse cell) rather than solving on
the fine grid. Partial-volume-aware coarse transport captures most of the
geometric benefit at ~1/8 the voxels.

## Recommended resolution tiers

1. **Anatomy / picking / tours: 1 mm** (current). Label file 212 KB,
   exact voxel picking, per-structure volumes are the shipped truth.
2. **Smooth rendering: 1 mm margin field at sigma 0.5 mm, meshed offline**
   (or 2 mm margin, 204 KB clipped, extracted in browser). See MARGIN_SMOOTHING.md.
3. **Interactive transport: 2 mm** with partial-volume boundary fractions
   from the 1 mm labels; 4 mm retained for fast qualitative scenarios,
   labelled as such. 1 mm transport as an offline/GPU "high fidelity"
   scenario generator whose curves ship as data, not as a live solve.
4. **7T 0.5-0.7 mm: selected-structure detail geometry only**, offline
   meshed and decimated, Dice/volume-audited against 1 mm; no whole-brain
   0.5 mm live solve, and no claim that finer voxels imply better
   physiology.
5. **0.35 mm and finer whole-brain: not justified** for this project.
   33-91 M brain voxels, 0.4-1.2 GB of fields, 12-23 M triangles, and
   segmentation/registration error larger than the voxel size. That regime
   belongs to histology/EM-scale models of small volumes, not a whole-brain
   browser explorer.

## Limitations of this analysis

PCG iteration counts and flop rates are stated assumptions for scaling, not
benchmarks on the explorer's JavaScript solver; a real 1 mm browser solve
should be timed before promising it. Triangle counts assume ~2 triangles
per interface face before decimation. 7T protocol figures are representative
published values, not a scanner-specific guarantee. None of this analysis
changes the measured validation results; it prices future options.
