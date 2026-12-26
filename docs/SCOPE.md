# Scope: what this model is, and what it is not (yet)

Scientific honesty is a design goal. This page separates what is **implemented and tested** from what is **planned**
and from what **1 mm MRI cannot provide at all**.

## Implemented and tested
- Real labeled voxels: each block is one 1 mm voxel of a FreeSurfer `aparc+aseg` segmentation (Fischl et al. 2002;
  Desikan et al. 2006). The demo uses the cvs_avg35_inMNI152 average brain: 1,423,745 blocks.
- Each block carries: anatomical region (112 structures in the shipped demo data), tissue class, hemisphere, RAS position in mm, and for cortex a
  relative depth coordinate.
- 6-face connectivity graph (each block to its up-to-6 face neighbors), verified symmetric, geometrically correct, and
  one dominant connected component on the real data (`tests/`).
- Finite-volume diffusion on the graph (heterogeneous D, no-flux boundary, backward Euler) plus operator splitting with
  a user-supplied reaction step. Mass conservation and equilibration are unit-tested.
- Parameter system that **refuses values without a source**; nothing numeric ships by default.
- Sampling of any registered scalar MRI map (ASL CBF, T1w/T2w, ...) onto blocks.
- Browser viewer: orbit and fly, dissect by axis range, per-structure toggles, color by region/tissue/hemisphere/depth,
  exact voxel hover picking.

## Limits of the data (cannot be fixed by code alone)
1. **Cortical layers.** Cortex is ~2-4 mm thick, so a 1 mm voxel grid holds only a few blocks across it. Layer 5 cannot
   be resolved from 1 mm MRI. The `depth` field is a coarse inner-to-outer coordinate (distance to white matter vs. distance
   to CSF), not a layer label. Layer-resolved parameters need histological or ultra-high-resolution references
   (e.g. BigBrain-derived laminar profiles) mapped onto this coordinate. That is future work and must be cited.
2. **Synaptic density is not an MRI measurement.** It must come from EM/histology/array-tomography literature or
   synaptic PET (e.g. SV2A tracers), supplied through `ParameterSet` with sources.
3. **Boundaries are atlas/segmentation-derived.** Region borders come from an automated segmentation (and, for the demo, of an
   average brain). They are estimates, not ground truth for any individual.
4. **One average brain is not "thousands of subjects".** Population-scale work means running the per-subject pipeline
   (`scripts/freesurfer_batch.sh`) over many scans and aggregating; that has not been run here.
5. **Static geometry.** Blocks do not yet deform with the cardiac cycle.

## Planned (not implemented)
- Long-range axonal edges from diffusion MRI tractography (e.g. HCP), alongside the 6-neighbor local graph.
- Perfusion maps (ASL) attached per block (`mcb.maps.sample_map` is ready) and a pulsatile pressure/flow module (a CFD
  problem, as discussed with Dr. Elbert).
- Laminar depth profiles from cited histological references.
- Coupling to the Elbert-Esguerra amyloid-beta model: pass per-block parameters in, return per-block concentrations
  (`SplitSimulator` reaction hook). The EE model code is not part of this repo.
- Population statistics: per-region mean and variance of volume/thickness across subjects.

## Things to confirm before publishing claims
- Whether "neuron migration" in the project notes means cell positioning across cortical layers, or transport/diffusion
  of species across layers. Neuronal migration is a developmental process and is not recoverable from adult MRI.
- Redistribution terms of every atlas or dataset whose derived files are published (see DATA_SOURCES.md).
