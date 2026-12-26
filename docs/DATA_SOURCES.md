# Data sources and licensing

Nothing in this repo is simulated or invented: every block comes from a real MRI-derived segmentation.

## Used in the demo (bundled via the `atlasreader` PyPI package, not committed here)
| Item | What it is | Terms |
|---|---|---|
| `atlas_desikan_killiany.nii.gz` | FreeSurfer `aparc+aseg.mgz` from `subjects/cvs_avg35_inMNI152` (FreeSurfer 6.0), 1 mm | FreeSurfer license (registration required). Check whether publishing derived label volumes is allowed before hosting `viewer/data/` publicly. |

`viewer/data/` is git-ignored. Generate it with `mcb build-demo`, or better, from a subject whose license clearly allows
redistribution of derived files (below).

## Sources for real per-subject / population data (verify each license and data-use agreement yourself)
- **OpenNeuro** (openneuro.org): BIDS-formatted open datasets, many under CC0; terms are set per dataset.
- **IXI** (brain-development.org): ~600 healthy-subject T1 scans; released openly, check its stated license.
- **ADNI** (adni.loni.usc.edu): thousands of scans including Alzheimer's cohorts, directly relevant to amyloid work. Requires an
  application and has rules on redistributing images and derived data.
- **Human Connectome Project**, **OASIS**, **UK Biobank**: require data-use agreements.
- **MNI152 / ICBM templates** (Fonov et al. 2011) for standard space.

## Pipeline from raw scans
1. Download T1w scans (BIDS).
2. `scripts/freesurfer_batch.sh <bids_dir> <out_dir>` runs `recon-all` then `mcb build` per subject.
3. Each subject gives a native-space block model; register to MNI152 only if cross-subject block correspondence is needed.

## Citations
- Fischl B. et al. (2002) Whole brain segmentation. *Neuron* 33:341-355.
- Desikan R.S. et al. (2006) An automated labeling system for subdividing the human cerebral cortex on MRI scans into gyral
  based regions of interest. *NeuroImage* 31:968-980.
- Fonov V. et al. (2011) Unbiased average age-appropriate atlases for pediatric studies. *NeuroImage* 54:313-327.
