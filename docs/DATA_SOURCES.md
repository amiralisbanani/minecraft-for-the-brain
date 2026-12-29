# Data sources and licensing

Every block comes from a real MRI-derived segmentation. Layers that cannot be measured from this dataset
(DWI class, synapse density, perfusion, pressure waves) are modeled in the explorer and labeled as modeled;
see SCOPE.md.

## Used in the demo (bundled via the `atlasreader` PyPI package, not committed here)
| Item | What it is | Terms |
|---|---|---|
| `atlas_desikan_killiany.nii.gz` | FreeSurfer `aparc+aseg.mgz` from `subjects/cvs_avg35_inMNI152` (FreeSurfer 6.0), 1 mm, an average of 35 MRI scans | FreeSurfer license (registration required) |

The explorer's standalone `index.html` embeds the demo block data. Separately generated label volumes
(`viewer/data/`) are git-ignored and produced locally with `mcb build-demo`; for new derived releases, prefer
a subject or atlas whose license clearly allows redistribution (below, and DATASETS.md).

## Sources for per-subject and population data

Licenses and data-use agreements are verified at the source before any dataset is incorporated.
- **OpenNeuro** (openneuro.org): BIDS-formatted open datasets, many under CC0; terms are set per dataset.
- **IXI** (brain-development.org): ~600 healthy-subject T1 scans; released openly, check its stated license.
- **ADNI** (adni.loni.usc.edu): thousands of scans including Alzheimer's cohorts, directly relevant to amyloid work. Requires an
  application and has rules on redistributing images and derived data.
- **Human Connectome Project**, **OASIS**, **UK Biobank**: require data-use agreements.
- **MNI152 / ICBM templates** (Fonov et al. 2011) for standard space.

## Pipeline from raw scans

Download T1w scans (BIDS), segment each subject (FreeSurfer `recon-all`, or an equivalent segmenter), then
build a native-space block model per subject with `mcb build`. Registration to MNI152 is only needed where
cross-subject block correspondence is required.

## Citations
- Fischl B. et al. (2002) Whole brain segmentation. *Neuron* 33:341-355.
- Desikan R.S. et al. (2006) An automated labeling system for subdividing the human cerebral cortex on MRI scans into gyral
  based regions of interest. *NeuroImage* 31:968-980.
- Fonov V. et al. (2011) Unbiased average age-appropriate atlases for pediatric studies. *NeuroImage* 54:313-327.
