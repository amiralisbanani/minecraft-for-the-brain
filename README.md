# Braincraft

*Like Minecraft for the brain: an open-source, block-based brain explorer. Not affiliated with Minecraft or Microsoft.*

**Live explorer: https://amiralisbanani.github.io/minecraft-for-the-brain/**

An open-source, block-based model of the human brain built from real MRI segmentations. The brain is cut into
1 mm cubes; each cube carries an anatomical name, tissue class, position and (for cortex) a depth coordinate,
and is wired to its six face neighbors. Explore it in the browser, or use it as the spatial backbone for
reaction-transport models such as amyloid-beta dynamics.

Made by [Amirali Banani](https://www.amiralibanani.com/), Neuroscience Student at the University of Washington.

![midsagittal cut](docs/midsagittal.png)

## The explorer

The standalone [`index.html`](index.html) at the repository root is the full explorer, with its data embedded:
no build step and no other files needed. GitHub Pages serves it at the live link above. It includes:

- **Anatomy:** 1,423,745 blocks at 1 mm, labeled into 112 structures (62 left/right-combined groups), with
  search, per-structure toggles, anatomical-region isolation, three-plane dissection, and color modes for
  region, tissue, hemisphere and cortical depth. The optic chiasm is a labeled structure in this segmentation;
  the optic nerves are not labeled and are shown only as a modeled overlay (see below).
- **Smooth and tetrahedral rendering:** optional smoothed surfaces extracted from a signed-distance
  margin-competition field (each structure gets a signed-distance field, the fields compete voxel by voxel,
  and neighbouring structures share one interface), plus a tetrahedral extraction mode using the same field.
  This is a smoothed rendering of the same segmentation, not new anatomy: smoothing rounds corners and can
  thin small structures, so the 1 mm block view remains the reference anatomy. Method and measured fidelity:
  [docs/MARGIN_SMOOTHING.md](docs/MARGIN_SMOOTHING.md).
- **Guided tours:** 35 curated captioned tours plus a generated tour for any labeled structure, with WebM
  recording and downloadable scripts. Connections are described, not drawn as measured tracts: the atlas
  contains no axonal tracts, and any projection arrows are schematic.
- **Navigation:** orbit, or walk/fly inside the tissue with a camera cutaway, minimap, compass, proximity
  labels, teleport bookmarks and guided flight paths. Keyboard, touch and gamepad are supported.
- **CSF compartments and spinal cord (modeled):** the ventricles are labeled structures. The subarachnoid
  space, basal cisterns, spinal subarachnoid space and spinal cord are modeled compartments placed around and
  below the labeled brain, because the source segmentation contains no spinal cord label and no segmented
  subarachnoid compartment. They are labeled modeled wherever they appear and are suitable for compartment
  bookkeeping and visualization, not as measured anatomy.
- **Vessels and microvessels (modeled):** large cerebral vessels and the ACA, MCA, PCA and vertebrobasilar
  territories are modeled overlays. The sparse vessel labels in the source segmentation are intensity-based
  voxels, not a vessel tree, and cortical microvessels and perivascular spaces are not resolved at 1 mm. The
  microvessel layer is a modeled relative-density network by tissue class, not a measured capillary map; see
  [docs/MICROVESSELS.md](docs/MICROVESSELS.md).
- **Solute transport lab:** a finite-difference solver on the block grid's own six-face stencil, with
  glymphatic compartments, material properties, region concentration curves and CSV/JSON export. Default
  effective diffusivities follow Ray et al. 2021 (mouse tracer values on human average geometry), so it is a
  method sandbox, not a human measurement. The interface a coupled amyloid-beta model needs from this grid is
  specified in [docs/AMYLOID_MODEL_INTERFACE.md](docs/AMYLOID_MODEL_INTERFACE.md).
- **Perfusion and pressure-wave lab:** heartbeat pulses enter approximate arterial territories and propagate
  through the voxel grid; activity presets raise modeled blood flow with a delayed BOLD-like trace. No flow,
  pressure or activity is measured in this dataset.
- **Layers, projections and neuropathology (schematic):** cortical depth is a coarse inner-to-outer
  coordinate, not a layer label. Layer 5/6 identity, layer-specific projection arrows and neuropathology
  panels (plaques, tangles, layer-wise change) are schematic teaching overlays: 1 mm MRI cannot resolve
  cortical layers, no open human dataset gives layer-specific axon projections, and pathology is not measured
  in these blocks. See [docs/ANATOMY_EXPANSION.md](docs/ANATOMY_EXPANSION.md).
- **Other modeled layers:** DWI material class and synapse density, labeled modeled or approximate wherever
  they appear; no FA/MD, synapses, vessels, flow or activity are measured in this dataset. See
  [docs/SCOPE.md](docs/SCOPE.md).

Views are shareable through the URL hash, for example
`index.html#color=depth&x=0-70&view=right`
(`color` = region | tissue | hemi | depth | dwi | synapse | transport | perfusion | pressure | activity |
territory, `x|y|z` = voxel ranges, `only` = region name substring, `view` = left | right | top | front | back).

To embed the explorer in another page:

```html
<iframe src="https://amiralisbanani.github.io/minecraft-for-the-brain/"
        width="100%" height="800" style="border:0" loading="lazy"
        allowfullscreen title="Braincraft"></iframe>
```

## Resolution: 1 mm live, finer offline

The live explorer is 1 mm anatomy. Subdividing those labels into smaller cubes would add no anatomy, so
finer-than-1 mm geometry (for example 0.5-0.7 mm 7T-derived detail for selected structures) is an offline,
lazily loaded detail view, audited against the 1 mm labels, rather than a whole-brain live grid: 0.5 mm is
about 11.4 million brain voxels (8x) and 0.25 mm about 91 million (64x), before solver fields. Transport
stays on a 1-4 mm grid regardless of display resolution. The scaling analysis and recommended tiers are in
[docs/RESOLUTION_7T.md](docs/RESOLUTION_7T.md).

## How success is judged

[docs/SUCCESS_METRICS.md](docs/SUCCESS_METRICS.md) states measurable criteria and pass thresholds in advance:
educational effectiveness, geometry and rendering fidelity (including the smoothing audit), transport solver
verification, transport validation against human data, and gates that must pass before new claims or layers
ship. Current status is reported there, including where a threshold is not yet met.

## Python package

```bash
pip install -e ".[demo,dev]"
pytest -q
python examples/transport_demo.py
```

```python
from mcb import BlockModel, load_demo_atlas, load_freesurfer_atlas
m = BlockModel.from_atlas(load_demo_atlas())          # or load_freesurfer_atlas("aparc+aseg.mgz", lut)
m.summary()                                           # volume by tissue class
A = m.adjacency()                                     # sparse 6-connectivity graph

from mcb.params import load_parameter_table           # values require a source column
p = load_parameter_table("parameters/my_cited_values.csv")
syn = p.per_block("synapse_density", m)               # region > tissue > default

from mcb.diffusion import SplitSimulator              # transport + your reaction step
c = SplitSimulator(m, D_per_block, reaction=my_reaction_step).run(c0, dt, steps)
```

`examples/transport_demo.py` runs the solver on the full brain with dimensionless demonstration coefficients
(not physiological values).

To regenerate the demo block data locally:

```bash
mcb build-demo --out viewer/data --npz build/demo_blocks.npz   # ~2 s, 1,423,745 blocks
```

`viewer/data/` is git-ignored: the demo atlas is distributed under the FreeSurfer license, so derived label
volumes are generated locally rather than committed. See [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) for
sources whose terms clearly allow redistribution, and [docs/DATASETS.md](docs/DATASETS.md) for the wider
open-dataset catalog.

## What is in a block

| field | meaning |
|---|---|
| `region` / `label_id` | FreeSurfer structure (112 in the demo: cortical parcels, subcortical nuclei, cerebellum, ventricles, optic chiasm, ...) |
| `tissue`, `hemi` | cortex_gm, subcortical_gm, cerebellar_gm, wm, brainstem, csf, ... ; L / R / midline |
| `xyz_mm`, `ijk` | RAS+ center in mm; voxel index |
| `neighbors` (N x 6) | block index across each face (-x, +x, -y, +y, -z, +z), -1 at a boundary |
| `depth` | cortex only: 0 at the white-matter edge to 1 at the pial edge (coarse; not cortical layers) |

Modeled overlays (subarachnoid and spinal CSF, spinal cord, optic nerves, large vessels, layers, projections,
neuropathology) are not block fields and do not change block labels, picking or volumes.

## Verified on the real data

1.42 L total, cortex 509 mL, white matter 649 mL, cerebellar cortex 132 mL; left structures have negative x
and right structures positive x; the graph is symmetric with one dominant connected component; transport
conserves mass to 1e-6 on 1.4 M blocks. Smoothing at sigma 0.5 mm changes 267 of 1,423,745 voxels (median
structure Dice 1.0000 against the original labels, worst 0.995, no structure vanished). See `tests/` and
[docs/MARGIN_SMOOTHING.md](docs/MARGIN_SMOOTHING.md).

## Scope and next steps

[docs/SCOPE.md](docs/SCOPE.md) separates what is implemented from what 1 mm MRI cannot provide. In short: one
average brain (35 MRI scans averaged), no measured cortical layers, synapses, microvessels or pathology at
this resolution, and modeled or schematic layers labeled as such. Small next steps: calibrate transport timing
against human tracer data with a realistic CSF input function; replace modeled layers with measured ones where
open data and licenses allow (registered DWI, vascular and subcortical atlases, data-derived CSF shell); audit
extracted smooth/tetrahedral meshes at vertex level; and add more MRI datasets and individual brains.
Suggestions are welcome as GitHub issues.

## Documentation

- [docs/SCOPE.md](docs/SCOPE.md): implemented, modeled, schematic and missing, with honest labels.
- [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) and [docs/DATASETS.md](docs/DATASETS.md): sources, licenses
  and the open-dataset catalog.
- [docs/MARGIN_SMOOTHING.md](docs/MARGIN_SMOOTHING.md): signed-distance margin competition, smooth and
  tetrahedral modes, measured fidelity.
- [docs/ANATOMY_EXPANSION.md](docs/ANATOMY_EXPANSION.md): optic pathway, CSF and spinal cord, vessels, layers,
  projections and neuropathology: what is present, modeled or schematic, and open upgrade paths.
- [docs/AMYLOID_MODEL_INTERFACE.md](docs/AMYLOID_MODEL_INTERFACE.md): compartments, equations, boundary
  conditions and file formats for coupling an amyloid-beta transport model to this grid.
- [docs/MICROVESSELS.md](docs/MICROVESSELS.md): open whole-brain human microvessel data survey and the
  modeled density parameters used for the microvessel layer.
- [docs/AMYLOID_SILK_INTERFACE.md](docs/AMYLOID_SILK_INTERFACE.md): published amyloid-beta SILK compartment
  parameters (including `Qleak`) and how they couple to the voxel CSF / solute-transport lab.
- [docs/RESOLUTION_7T.md](docs/RESOLUTION_7T.md): resolution tiers and 7T scaling, offline detail strategy.
- [docs/SUCCESS_METRICS.md](docs/SUCCESS_METRICS.md): pass thresholds and current status.

## Data and licensing

Code is MIT. Atlases and scans keep their own licenses: [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

## Cite

Fischl et al. 2002; Desikan et al. 2006 (segmentation); Ray et al. 2021 (transport defaults). Please also cite
this repository.
