# Minecraft for the Brain

**Live interactive explorer: https://amiralisbanani.github.io/minecraft-for-the-brain/**

An open-source, block-based model of the human brain built from real MRI segmentations. The brain is cut into 1 mm
cubes. Each cube carries an anatomical name, tissue class, position and (for cortex) a depth coordinate, and is wired to
its six face neighbors. Explore it in the browser, or use it as the spatial backbone for reaction-transport models such as
amyloid-beta dynamics.

Made by Amirali Banani, Neuroscience Student at the University of Washington. Elbert Lab.

![midsagittal cut](docs/midsagittal.png)

## Quick start
```bash
pip install -e ".[demo,dev]"
mcb build-demo --out viewer/data --npz build/demo_blocks.npz   # ~2 s, 1,423,745 blocks
cd viewer && python -m http.server 8000                         # open http://localhost:8000
pytest -q
```
Viewer links are shareable: `viewer/index.html#color=depth&x=0-70&view=right`
(`color` = region | tissue | hemi | depth, `x|y|z` = voxel ranges, `only` = region name substring, `view` = left | right | top | front | back).
Hover a block to see its anatomical label and its 6-face neighbor connections; click to pin it.

## Regenerating the demo data (not committed)
`viewer/data/` is git-ignored because the demo atlas is under the FreeSurfer license. After cloning, generate it locally:
```bash
pip install -e ".[demo,dev]"
mcb build-demo --out viewer/data --npz build/demo_blocks.npz
cd viewer && python -m http.server 8000
```
Before hosting the generated demo data publicly, confirm that publishing derived label volumes is allowed, or regenerate
from a subject whose license clearly allows redistribution. See [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

## Publishing this repository
1. Create a new public GitHub repository named `minecraft-for-the-brain` (do not initialize it with a README, license, or .gitignore).
2. From this folder: `git init && git add . && git commit -m "Minecraft for the Brain: 1 mm voxel brain explorer" && git branch -M main`
3. `git remote add origin <your-repo-url> && git push -u origin main`
4. Set `REPO_URL` at the top of `viewer/app.js` to the published repo URL so the GitHub button in the viewer links to it, then commit and push that change.
5. Optional: enable GitHub Pages from the `main` branch if you want a hosted viewer, but only after the demo-data licensing question above is resolved, since Pages would publish `viewer/data/` if you commit it.

## What is in a block
| field | meaning |
|---|---|
| `region` / `label_id` | FreeSurfer structure (112 in the demo: 68+ cortical parcels, subcortical nuclei, cerebellum, ventricles...) |
| `tissue`, `hemi` | cortex_gm, subcortical_gm, cerebellar_gm, wm, brainstem, csf, ... ; L / R / midline |
| `xyz_mm`, `ijk` | RAS+ center in mm; voxel index |
| `neighbors` (N x 6) | block index across each face (-x, +x, -y, +y, -z, +z), -1 at a boundary |
| `depth` | cortex only: 0 at the white-matter edge to 1 at the pial edge (coarse; not cortical layers) |

## Python
```python
from mcb import BlockModel, load_demo_atlas, load_freesurfer_atlas
m = BlockModel.from_atlas(load_demo_atlas())          # or load_freesurfer_atlas("aparc+aseg.mgz", lut)
m.summary()                                           # volume by tissue class
A = m.adjacency()                                     # sparse 6-connectivity graph

from mcb.params import load_parameter_table           # values REQUIRE a source column
p = load_parameter_table("parameters/my_cited_values.csv")
syn = p.per_block("synapse_density", m)               # region > tissue > default

from mcb.diffusion import SplitSimulator              # transport + your reaction step (e.g. the EE model)
c = SplitSimulator(m, D_per_block, reaction=my_ee_step).run(c0, dt, steps)
```
`examples/transport_demo.py` runs the solver on the full brain with dimensionless placeholder coefficients (not physiological).

## Verified on the real data
1.42 L total, cortex 509 mL, white matter 649 mL, cerebellar cortex 132 mL; left structures have negative x and right
structures positive x; the graph is symmetric with one dominant connected component; transport conserves mass to 1e-6 on
1.4 M blocks. See `tests/`.

## Honest scope
Read [docs/SCOPE.md](docs/SCOPE.md). In short: 1 mm MRI cannot resolve cortical layers, synaptic density is not an MRI
quantity, and the demo is one average brain. Those pieces need cited external data and are built as plug-in points, not
faked.

## Data and licensing
Code is MIT. Atlases and scans keep their own licenses: [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md).

## Cite
Fischl et al. 2002; Desikan et al. 2006 (segmentation). Please also cite this repository.
