# Smooth and tetrahedral rendering: signed-distance margin competition

The explorer's block view is the reference anatomy: 1,423,745 labeled 1 mm voxels, 112 structures. The smooth
and tetrahedral modes are optional renderings of that same segmentation. They create no new anatomical
information, and picking, volumes and tours continue to use the block grid.

## Method

Each label (112 structures plus background) gets a signed-distance field: positive inside the label, zero half
a voxel outside the last inside voxel centre, computed with an exact Euclidean distance transform and clipped
near interfaces. Each field is Gaussian-smoothed at a small sigma, and the smoothed fields compete voxel by
voxel: the argmax label is the smoothed partition, and the margin `m = best - second-best` field value is
retained. The output is a partition by construction (one label per voxel, no gaps or overlaps), so neighbouring
structures share a single interface.

For structure `k`, the competition (margin) field is `m_k = f_k - max_{j != k} f_j`. On an interface between
two structures that are each other's runner-up, `m_k = -m_j` exactly, so extracting the `m_k = 0` surface from
either side places shared vertices at identical sub-voxel positions. Near triple junctions, where a third
label is runner-up, the two sides can differ and conformity is not guaranteed by construction; those junctions
need joint vertex handling or accept small seams.

- **Smooth mode** extracts surfaces from the shared margin interface.
- **Tetrahedral mode** extracts the same margin field by marching tetrahedra (each cube split into
  tetrahedra, triangles placed by edge interpolation). It has no ambiguous-face cases and the same
  edge-interpolation conformity if every structure uses the same decomposition and field. Costs are typically
  more, smaller triangles and a possible diagonal bias if the split is not alternated.

This margin/competition-field idea is the interface-preservation approach described in the public zmorph
prototype for smooth interpolation of stacked label images (MIT licence) and its heat-method predecessor
preprint (doi:10.1101/2025.04.11.648268), reimplemented here for an isotropic 3-D label volume. The original
problem there is anisotropic section stacks with missing slices; this explorer already has an isotropic 1 mm
segmentation, so only the interface-preserving smoothing half transfers. No z-interpolation is needed or
claimed, and no external code is bundled in this repository. If external code is ever incorporated, its
licence notice must be retained in the distributed copies.

## Measured fidelity on the shipped labels

Prototype audit on the 143 x 181 x 155 grid (1,423,745 brain voxels, 112 structures):

| sigma (mm) | voxels changed | % of brain | brain-mask Dice | median structure Dice | min Dice | structures Dice < 0.90 | vanished | interface faces (orig 723,425) |
|---|---|---|---|---|---|---|---|---|
| 0.50 | 267 | 0.019% | 0.99995 | 1.0000 | 0.995 | 0 | 0 | 721,828 (-0.2%) |
| 0.75 | 29,011 | 2.04% | 0.99622 | 0.9745 | 0.639 | 4 | 0 | 680,752 (-5.9%) |
| 1.00 | 84,463 | 5.93% | 0.98783 | 0.9252 | 0.216 | 24 | 0 | 644,573 (-10.9%) |

Reading: sigma 0.5 mm barely moves the voxel partition (worst structure Dice 0.995, largest volume change
+0.87%) while still providing a smoothed margin field whose zero level set is a sub-voxel smooth surface, so it
is the safe default. Sigma 0.75 mm is visibly smoothing (interface area -5.9%) at the cost of small, thin or
diffuse labels (for example non-WM-hypointensities Dice 0.639, optic chiasm 286 to 250 voxels, Dice 0.933) and
needs small-label protection. Sigma 1.0 mm erodes too much to ship as a default.

Interface conformity, measured on grid edges between differently labelled voxels: about 91% of interface edges
are exactly conforming by construction (91.0% at sigma 0.5, 91.4% at 0.75, 90.4% at 1.0), with zero crossing
mismatch on conforming edges. The remaining ~9% are triple-junction-adjacent edges. This is an edge-crossing
measurement; mesh-vertex sharing, triangle quality and shipped bytes still need measuring on extracted meshes
before stronger claims are made (see SUCCESS_METRICS.md, section B).

File-size note from the prototype (gzip): the smoothed label partition costs no more to ship than the original
(205,284 B vs 211,691 B at 1 mm). The margin field is the expensive part (1.39 MB clipped to a near-interface
band at 1 mm; 204 KB at 2 mm), which is why smooth geometry is prepared offline or extracted from a coarser
field rather than shipping a full 1 mm float field.

## Limits

- Smoothing is curvature-driven: it rounds gyri and thins anything narrower than about 2 sigma. The
  per-structure audit is the guardrail, not a cosmetic detail.
- Dice and volume change are measured against the original segmentation, itself an average-brain atlas label
  set, not ground-truth anatomy.
- Background competes as a label, so the outer brain surface is smoothed too (brain-mask Dice 0.996 at
  sigma 0.75). Freezing the outer mask is possible if the surface must stay exact.
- A uniform separation ("gap") view, if shown, is a display separation, not anatomy; structures thinner than
  the gap can vanish.
- Tetrahedral extraction is a rendering choice for the same field, not a tetrahedral volume mesh and not a
  transport substrate. Transport continues to run on the voxel grid.

## Next steps

Extract production meshes and report vertex sharing, triangle quality and bytes; visually check triple
junctions (cortex / white matter / CSF); keep sigma 0.5 mm as default and small-label protection for any
stronger smoothing; keep the block view byte-identical when smooth modes are off.
