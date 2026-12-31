# Data sources and licensing

Every labeled block comes from a real MRI-derived segmentation. Layers that cannot be measured from this
dataset are modeled or schematic in the explorer and labeled as such; see SCOPE.md. In particular: the optic
chiasm and ventricles are labeled structures, while optic nerves, subarachnoid and spinal CSF compartments,
spinal cord, large vessels and arterial territories are modeled overlays, and cortical layers, layer-specific
projections and neuropathology are schematic. None of those overlays is presented as a measurement from the
demo atlas, and no modeled overlay changes block labels or volumes.

## Used in the demo (bundled via the `atlasreader` PyPI package, not committed here)
| Item | What it is | Terms |
|---|---|---|
| `atlas_desikan_killiany.nii.gz` | FreeSurfer `aparc+aseg.mgz` from `subjects/cvs_avg35_inMNI152` (FreeSurfer 6.0), 1 mm, an average of 35 MRI scans; 112 structures including optic chiasm and ventricles; no optic nerve, optic tract or spinal cord label | FreeSurfer license (registration required) |

The explorer's standalone `index.html` embeds the demo block data. Separately generated label volumes
(`viewer/data/`) are git-ignored and produced locally with `mcb build-demo`; for new derived releases, prefer
a subject or atlas whose license clearly allows redistribution (below, and DATASETS.md).

## Modeled and schematic overlays: provenance rule
Modeled geometry (CSF compartments, spinal cord, optic nerves, vessels) and schematic panels (layers,
projections, neuropathology) are constructed in the explorer from anatomical rules and the labeled geometry,
not copied from a measured atlas of those structures. If an overlay is replaced by an external atlas or mesh,
its source, license, attribution and registration method must be recorded here and in DATASETS.md before the
derived files are published, and share-alike or non-commercial material stays in clearly separated files
under its own terms. Candidate open sources and license traps for each structure are cataloged in
ANATOMY_EXPANSION.md; nothing in that catalog is incorporated until its terms are verified at the source.

Smooth and tetrahedral rendering derives only from the demo labels above (signed-distance margin competition,
MARGIN_SMOOTHING.md). It introduces no external data and no new anatomy. Finer-than-1 mm detail, if added,
must come from a genuinely finer source (for example an openly licensed 7T or ex vivo volume), never from
subdividing 1 mm labels; see RESOLUTION_7T.md and DATASETS.md.

## Sources for per-subject and population data

Licenses and data-use agreements are verified at the source before any dataset is incorporated.
- **OpenNeuro** (openneuro.org): BIDS-formatted open datasets, many under CC0; terms are set per dataset.
- **IXI** (brain-development.org): ~600 healthy-subject T1 scans; released openly, check its stated license.
- **ADNI** (adni.loni.usc.edu): thousands of scans including Alzheimer's cohorts, directly relevant to amyloid work. Requires an
  application and has rules on redistributing images and derived data.
- **Human Connectome Project**, **OASIS**, **UK Biobank**: require data-use agreements.
- **MNI152 / ICBM templates** (Fonov et al. 2011) for standard space, including tissue probability maps that
  could support a data-derived CSF shell under the MNI permissive notice (copyright notice retained).

## Pipeline from raw scans

Download T1w scans (BIDS), segment each subject (FreeSurfer `recon-all`, or an equivalent segmenter), then
build a native-space block model per subject with `mcb build`. Registration to MNI152 is only needed where
cross-subject block correspondence is required.

## Citations
- Fischl B. et al. (2002) Whole brain segmentation. *Neuron* 33:341-355.
- Desikan R.S. et al. (2006) An automated labeling system for subdividing the human cerebral cortex on MRI scans into gyral
  based regions of interest. *NeuroImage* 31:968-980.
- Fonov V. et al. (2011) Unbiased average age-appropriate atlases for pediatric studies. *NeuroImage* 54:313-327.
- Ray L.A. et al. (2021), effective diffusivities used as transport-lab defaults (mouse tracer values; see SCOPE.md).
