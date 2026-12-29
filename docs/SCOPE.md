# Scope: what this model is, and what it is not

This page separates what is **implemented and tested** from what is **planned** and from what
**1 mm MRI cannot provide at all**. Modeled or approximate layers are labeled as such wherever they appear.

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
- Browser explorer (`index.html`, data embedded): orbit and walk/fly navigation, dissection, per-structure
  toggles and region isolation, 35 curated tours plus a generated tour for any structure, and color modes for
  region, tissue, hemisphere, depth and the modeled layers below.
- Solute transport lab: finite differences on the six-face grid with glymphatic compartments; default effective
  diffusivities from Ray et al. 2021 (mouse tracer values), labeled a method sandbox, not a human measurement.
- Perfusion and pressure-wave lab: modeled heartbeat pulses through approximate arterial territories, with
  activity-driven modeled flow and a delayed BOLD-like trace. No vessels, flow or activity are measured.
- Modeled layers, labeled as modeled: subarachnoid CSF shell (2 mm mask dilation), DWI material class (no
  FA/MD in this dataset) and region-level synapse-density index.

## Limits of the data (cannot be fixed by code alone)
1. **Cortical layers.** Cortex is ~2-4 mm thick, so a 1 mm voxel grid holds only a few blocks across it. Layer 5 cannot
   be resolved from 1 mm MRI. The `depth` field is a coarse inner-to-outer coordinate (distance to white matter vs. distance
   to CSF), not a layer label. Layer-resolved parameters need histological or ultra-high-resolution references
   (e.g. BigBrain-derived laminar profiles) mapped onto this coordinate, with citation.
2. **Synaptic density is not an MRI measurement.** It must come from EM/histology/array-tomography literature or
   synaptic PET (e.g. SV2A tracers), supplied through `ParameterSet` with sources. The explorer's synapse
   layer is a modeled region-level index ordered after published SV2A gradients, not a measurement.
3. **Boundaries are atlas/segmentation-derived.** Region borders come from an automated segmentation (and, for the demo, of an
   average brain). They are estimates, not ground truth for any individual.
4. **One average brain.** The demo is a single average of 35 MRI scans. Population-scale work means running
   the per-subject pipeline over many scans and aggregating; that has not been run here.
5. **Static geometry.** Blocks do not yet deform with the cardiac cycle.

## Next steps
- Validate one or two features against real data: transport curves against published measurements, and
  perfusion defaults against literature pulse-wave and neurovascular-coupling values, cited in the panel.
- Replace modeled layers with measured ones where open data allows: a registered DWI template with
  FA/MD/eigenvector maps, a vascular atlas for arterial territories, and dedicated subcortical atlases for
  structures this segmentation does not separate (e.g. VTA, substantia nigra).
- Long-range axonal edges from diffusion MRI tractography, alongside the six-neighbor local graph.
- Perfusion maps (ASL) attached per block (`mcb.maps.sample_map` is ready), and laminar depth profiles from
  cited histological references.
- Coupling to an amyloid-beta reaction model through the `SplitSimulator` reaction hook: per-block parameters
  in, per-block concentrations out. That model code is not part of this repository.
- More MRI datasets and individual brains, with population statistics (per-region volume/thickness mean and
  variance across subjects), so variation is visible instead of averaged away.
- Redistribution terms are checked for every atlas or dataset whose derived files are published
  (see DATA_SOURCES.md and DATASETS.md).
