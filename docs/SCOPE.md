# Scope: what this model is, and what it is not

This page separates what is **implemented and tested** from what is **modeled or schematic** and from what
**1 mm MRI cannot provide at all**. Modeled, approximate and schematic layers are labeled as such wherever
they appear. Status words: **measured/labeled** means drawn from the source segmentation; **modeled** means
geometry or values are a proxy, registration, threshold or textbook rule; **schematic** means a teaching
diagram, not anatomy in these blocks; **missing** means described in text at most.

## Implemented and tested
- Real labeled voxels: each block is one 1 mm voxel of a FreeSurfer `aparc+aseg` segmentation (Fischl et al. 2002;
  Desikan et al. 2006). The demo uses the cvs_avg35_inMNI152 average brain: 1,423,745 blocks.
- Each block carries: anatomical region (112 structures in the shipped demo data, including the optic chiasm
  and the ventricles), tissue class, hemisphere, RAS position in mm, and for cortex a relative depth coordinate.
- 6-face connectivity graph (each block to its up-to-6 face neighbors), verified symmetric, geometrically correct, and
  one dominant connected component on the real data (`tests/`).
- Finite-volume diffusion on the graph (heterogeneous D, no-flux boundary, backward Euler) plus operator splitting with
  a user-supplied reaction step. Mass conservation and equilibration are unit-tested.
- Parameter system that **refuses values without a source**; nothing numeric ships by default.
- Sampling of any registered scalar MRI map (ASL CBF, T1w/T2w, ...) onto blocks.
- Browser explorer (`index.html`, data embedded): orbit and walk/fly navigation, dissection, per-structure
  toggles and region isolation, 35 curated tours plus a generated tour for any structure, and color modes for
  region, tissue, hemisphere, depth and the modeled layers below.
- Smooth and tetrahedral rendering from a signed-distance margin-competition field: per-structure signed
  distance fields compete voxel by voxel, so neighbouring structures share one interface with no gaps or
  overlaps, and surfaces are extracted from that shared interface (smooth mode) or by tetrahedral extraction
  of the same field (tetrahedral mode). This is a rendering of the same segmentation. At sigma 0.5 mm the
  smoothed partition changes 267 voxels (0.019% of brain; median structure Dice 1.0000, worst 0.995, none
  vanished); sigma 0.75 mm is an upper bound and sigma 1.0 mm erodes small structures too much to ship as a
  default. The 1 mm block view remains the reference anatomy for picking, volumes and tours. Method, audit
  tables and limits: [MARGIN_SMOOTHING.md](MARGIN_SMOOTHING.md).
- Solute transport lab: finite differences on the six-face grid with glymphatic compartments; default effective
  diffusivities from Ray et al. 2021 (mouse tracer values), labeled a method sandbox, not a human measurement.
  Qualitative ordering is reproduced; quantitative human timing is not yet calibrated (see SUCCESS_METRICS.md).
- Perfusion and pressure-wave lab: modeled heartbeat pulses through approximate arterial territories, with
  activity-driven modeled flow and a delayed BOLD-like trace. No vessels, flow or activity are measured.

## Modeled and schematic layers (labeled in the explorer)
- **CSF compartments:** ventricles are labeled. Subarachnoid space and basal cisterns are a modeled
  compartment (mask-derived shell), because the source `CSF` label is mostly periventricular/partial-volume
  CSF, not a segmented subarachnoid space. A data-derived shell from a population CSF probability map is the
  planned upgrade, still labeled modeled-from-data (threshold choice).
- **Spinal cord and spinal CSF:** modeled. The source segmentation stops near the foramen magnum and has no
  spinal cord label, so cord tissue and the surrounding spinal subarachnoid reservoir are modeled placement
  below the labeled brain. Suitable for visualization and lumped compartment exchange; not measured anatomy,
  and the full cord extends far below the explorer field of view.
- **Optic pathway:** the optic chiasm is present as a labeled structure. Optic nerves are modeled overlay;
  optic tract and radiations are not labeled anatomy in this segmentation and are described or shown
  schematically. Open mesh/atlas upgrade paths and their licenses are in ANATOMY_EXPANSION.md.
- **Vessels:** large cerebral arteries/veins and arterial territories are modeled. The sparse left/right
  vessel labels in the source segmentation are intensity-based voxels, not a vessel tree. Cortical
  microvessels, penetrating arterioles and perivascular spaces are not resolved at 1 mm; any fine network
  shown is schematic.
- **Cortical layers and projections:** schematic. The `depth` field is a coarse inner-to-outer coordinate
  (distance to white matter vs. distance to CSF), not a layer label. Layer 5/6 panels and projection arrows
  (for example layer 5 to brainstem/spinal cord, layer 6 to thalamus) follow textbook circuit rules. No open
  human dataset gives layer-specific axon projections, and population tractography bundles are directionless
  and layer-blind.
- **Neuropathology:** schematic panels. Plaques, tangles and layer-wise change are not measured in these
  blocks and are not painted onto voxels as if they were. Real micrograph panels from openly licensed sources
  are the honest upgrade path (ANATOMY_EXPANSION.md).
- **DWI class and synapse density:** modeled. No FA/MD in this dataset; the synapse layer is a region-level
  index ordered after published SV2A gradients, not a measurement.

## Limits of the data (cannot be fixed by code alone)
1. **Cortical layers.** Cortex is ~2-4 mm thick, so a 1 mm voxel grid holds only a few blocks across it. Layer 5 cannot
   be resolved from 1 mm MRI. Layer-resolved parameters need histological or ultra-high-resolution references
   (e.g. BigBrain-derived laminar profiles) mapped onto the depth coordinate, with citation and license care.
2. **Synaptic density is not an MRI measurement.** It must come from EM/histology/array-tomography literature or
   synaptic PET (e.g. SV2A tracers), supplied through `ParameterSet` with sources.
3. **Boundaries are atlas/segmentation-derived.** Region borders come from an automated segmentation (and, for the demo, of an
   average brain). They are estimates, not ground truth for any individual. Smoothing does not improve them;
   it only renders them smoothly.
4. **One average brain.** The demo is a single average of 35 MRI scans. Population-scale work means running the per-subject pipeline
   over many scans and aggregating; that has not been run here.
5. **Static geometry.** Blocks do not yet deform with the cardiac cycle.
6. **Resolution.** Finer display geometry needs a finer source. Subdividing 1 mm labels adds no anatomy.
   0.5-0.7 mm 7T-derived detail is an offline, selected-structure strategy, not a whole-brain live grid
   (RESOLUTION_7T.md).

## Next steps
- Calibrate transport against human data: realistic CSF input function and joint effective-diffusivity/clearance
  fit, then re-score the validation thresholds in SUCCESS_METRICS.md before any calibrated claim.
- Replace modeled layers with measured or data-derived ones where open data allows: data-derived CSF shell,
  registered DWI template with FA/MD, vascular and arterial-territory atlases, dedicated subcortical atlases
  for structures this segmentation does not separate (e.g. VTA, substantia nigra), each with license and
  attribution traveling with the data.
- Audit extracted smooth and tetrahedral meshes at vertex level (shared vertices, triangle quality, bytes,
  triple junctions) and keep small-label protection at any sigma above 0.5 mm.
- Long-range axonal edges from diffusion MRI tractography, alongside the six-neighbor local graph, labeled
  population tractography rather than individual axons.
- Coupling to an amyloid-beta reaction model through the `SplitSimulator` reaction hook and the interface in
  AMYLOID_MODEL_INTERFACE.md: per-block parameters in, per-block concentrations out. That model code is not
  part of this repository.
- More MRI datasets and individual brains, with population statistics (per-region volume/thickness mean and
  variance across subjects), so variation is visible instead of averaged away.
- Redistribution terms are checked for every atlas or dataset whose derived files are published
  (see DATA_SOURCES.md and DATASETS.md).
