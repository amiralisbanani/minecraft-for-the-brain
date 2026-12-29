# Minecraft for the Brain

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
  region, tissue, hemisphere and cortical depth.
- **Guided tours:** 35 curated captioned tours plus a generated tour for any labeled structure, with WebM
  recording and downloadable scripts. Connections are described, not drawn: the atlas contains no axonal tracts.
- **Navigation:** orbit, or walk/fly inside the tissue with a camera cutaway, minimap, compass, proximity
  labels, teleport bookmarks and guided flight paths. Keyboard, touch and gamepad are supported.
- **Solute transport lab:** a finite-difference solver on the block grid's own six-face stencil, with
  glymphatic compartments, material properties, region concentration curves and CSV/JSON export. Default
  effective diffusivities follow Ray et al. 2021 (mouse tracer values on human average geometry), so it is a
  method sandbox, not a human measurement.
- **Perfusion and pressure-wave lab:** heartbeat pulses enter approximate ACA, MCA, PCA and vertebrobasilar
  territories and propagate through the voxel grid; activity presets raise modeled blood flow with a delayed
  BOLD-like trace.
- **Modeled layers:** subarachnoid CSF shell (a mask-dilation approximation), DWI material class and synapse
  density. These are labeled modeled or approximate wherever they appear; no FA/MD, vessels, flow or activity
  are measured in this dataset. See [docs/SCOPE.md](docs/SCOPE.md).

Views are shareable through the URL hash, for example
`index.html#color=depth&x=0-70&view=right`
(`color` = region | tissue | hemi | depth | dwi | synapse | transport | perfusion | pressure | activity |
territory, `x|y|z` = voxel ranges, `only` = region name substring, `view` = left | right | top | front | back).

To embed the explorer in another page:

```html
<iframe src="https://amiralisbanani.github.io/minecraft-for-the-brain/"
        width="100%" height="800" style="border:0" loading="lazy"
        allowfullscreen title="Minecraft for the Brain"></iframe>
```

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
| `region` / `label_id` | FreeSurfer structure (112 in the demo: cortical parcels, subcortical nuclei, cerebellum, ventricles, ...) |
| `tissue`, `hemi` | cortex_gm, subcortical_gm, cerebellar_gm, wm, brainstem, csf, ... ; L / R / midline |
| `xyz_mm`, `ijk` | RAS+ center in mm; voxel index |
| `neighbors` (N x 6) | block index across each face (-x, +x, -y, +y, -z, +z), -1 at a boundary |
| `depth` | cortex only: 0 at the white-matter edge to 1 at the pial edge (coarse; not cortical layers) |

## Verified on the real data

1.42 L total, cortex 509 mL, white matter 649 mL, cerebellar cortex 132 mL; left structures have negative x
and right structures positive x; the graph is symmetric with one dominant connected component; transport
conserves mass to 1e-6 on 1.4 M blocks. See `tests/`.

## Scope and next steps

[docs/SCOPE.md](docs/SCOPE.md) separates what is implemented from what 1 mm MRI cannot provide. In short: one
average brain (35 MRI scans averaged), no cortical layers or synapses at this resolution, and modeled layers
labeled as modeled. Current next steps are validating one or two features against real data, replacing modeled
layers with measured ones where open data allows (registered DWI, vascular and subcortical atlases), and adding
more MRI datasets and individual brains. Suggestions are welcome as GitHub issues.

## Data and licensing

Code is MIT. Atlases and scans keep their own licenses: [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

## Cite

Fischl et al. 2002; Desikan et al. 2006 (segmentation); Ray et al. 2021 (transport defaults). Please also cite
this repository.
