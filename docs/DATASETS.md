# MRI datasets for Minecraft for the Brain: what is truly open, what is not

Checked 2026-12-26 against the sources linked below. This is a research catalog, not legal advice.
Re-read the license or data use agreement (DUA) at the source before downloading or redistributing
anything, because terms change.

## The honest version first

"Every publicly available MRI dataset" cannot literally be incorporated, for four separate reasons:

1. **Access terms.** Many famous cohorts are free of charge but are not open download. They require an
   application, an institutional email, a signed DUA, or work inside a controlled platform, and several
   forbid redistributing participant-level data or derived label volumes. Those datasets cannot be
   bundled into a public repo or a public viewer, whatever their scientific value.
2. **License incompatibility.** CC0 and CC BY data can be mixed into a permissive public release.
   CC BY-NC, CC BY-NC-SA, and CC BY-SA data cannot be silently relicensed. Mixing them into one
   downloadable block model would contaminate the license of the whole artifact.
3. **Size and compute.** A single T1w scan is roughly 10 to 20 MB compressed. Segmentation is the real
   cost: FreeSurfer `recon-all` takes hours per subject on CPU, so 1,000 subjects is a cluster job,
   not a download. UK Biobank imaging alone is about 100,000 participants.
4. **Accuracy does not come from dumping scans.** A pile of unregistered per-subject segmentations is
   not a better brain model. Accuracy comes from a defined population, consistent segmentation, quality
   control, registration to a common space (MNI152), and aggregation with uncertainty: per-block region
   probabilities and per-region volume distributions, stratified by age, sex, and diagnosis where the
   source data allow it. See "Ingestion and aggregation plan" below.

So the working rule for this project is free and open only, with no license or DUA barrier to redistribution:

- **Tier 1, incorporate now:** open download, no account, CC0 or CC BY or an equivalent permissive
  notice. Derived block models and label volumes can be redistributed publicly with attribution.
- **Tier 2, free download but license conditions:** non-commercial and/or share-alike terms. Usable for
  research and for a separately licensed, clearly labeled release. Not mixed into the Tier 1 artifact.
- **Tier 3, DUA or application required:** free of charge in most cases, but not open access in the
  download-and-redistribute sense. Cataloged for completeness and possible future application. **Not incorporated.**

## Tier 1: truly open, incorporable now

| Dataset | N | Modalities relevant here | Access | License | Redistribute derived blocks/labels? |
|---|---|---|---|---|---|
| OpenNeuro (archive) | 1,000+ datasets, tens of thousands of participants | T1w, T2w, DWI, fMRI, PET, EEG/MEG, per dataset | Open download, no account. Web, DataLad, or anonymous AWS S3 (`s3://openneuro.org/`) | CC0 by default, set per dataset. Verify each dataset's `dataset_description.json` | Yes for CC0 datasets. Cite the dataset DOI |
| OpenNeuro ds000030, UCLA CNP LA5c | 272 participants, ages 21 to 50 (130 control, 50 schizophrenia, 49 bipolar, 43 ADHD) | 1 mm T1w MPRAGE, 64-direction DWI, task and resting fMRI | Open S3 download | CC0 (verified in the file itself, see sample test below) | Yes |
| OpenNeuro ds004856, Dallas Lifespan Brain Study | 464 participants, ages 20 to 90, 3 waves, about 957 anatomical sessions | T1w, T2w/FLAIR, DWI, fMRI, plus amyloid PET, tau PET, APOE and FreeSurfer derivatives in the release | Open download | CC0 | Yes. Best Tier 1 fit for lifespan plus amyloid questions |
| MNI152 / ICBM152 templates (Fonov et al.) | Average of 152 young adults | T1w, T2w, PDw template volumes at 1 mm and 0.5 mm | Open download (MNI, TemplateFlow) | MNI license: use, copy, modify and distribute for any purpose without fee, provided the copyright notice appears in all copies | Yes, keep the copyright notice |
| CerebrA atlas on MNI152NLin2009cSym | Template atlas, 102 cortical and subcortical labels in the extended template record | Label volume in MNI space | Open download via TemplateFlow | CC0 1.0 | Yes. Cleanest route to a redistributable labeled MNI block model |
| AHEAD (Amsterdam Ultra-high field adult lifespan database) | 105 healthy adults, ages 18 to 80 | 7T submillimeter quantitative MRI (T1, T2*, susceptibility/QSM), basal ganglia probability maps | Freely available via UvA Figshare, DOI 10.21942/uva.10007840.v1; group template DOI 10.21942/uva.12301106.v2 | Paper is CC BY 4.0; the Figshare group template is recorded as Apache-2.0. Confirm the license field on the exact Figshare item before redistributing per-subject derivatives | Template: yes under its stated terms. Per-subject data: verify first |

Sources: OpenNeuro archive and CC0 default,
https://www.biorxiv.org/content/10.1101/2021.06.28.450168v3.full.pdf and
https://registry.opendata.aws/openneuro/ ; ds000030, https://openneuro.org/datasets/ds000030 and
https://nilearn.github.io/dev/modules/description/ds000030.html ; ds004856,
https://big-eeg-data.vercel.app/en/smri/ds004856 (DOI 10.18112/openneuro.ds004856.v1.3.0);
MNI152NLin2009cSym and CerebrA, https://www.templateflow.org/templates/MNI152NLin2009cSym/ and
https://www.templateflow.org/intake-previews/templates/MNI152NLin2020ExtSym/ ; AHEAD,
https://www.templateflow.org/intake-previews/templates/AHEAD/ and the data descriptor,
doi:10.1016/j.neuroimage.2020.117200.

Notes on Tier 1:

- OpenNeuro is the scalable route. Because datasets are BIDS formatted and CC0 by default, ingestion
  code written once works across hundreds of cohorts. The catch is heterogeneity: scanner, sequence,
  age range, diagnosis mix, and defacing differ per dataset, so every ingested dataset needs its own
  provenance record and QC pass. "All of OpenNeuro" is still not a sensible target. A curated set of
  large T1w cohorts with documented demographics is.
- ds004856 deserves priority for this project: adult lifespan coverage plus amyloid and tau PET
  derivatives under CC0 speaks directly to the amyloid modeling direction, without an ADNI-style DUA.
- CerebrA plus the MNI152 template solves the current demo licensing question in DATA_SOURCES.md.
  The shipped demo derives from a FreeSurfer average subject under the FreeSurfer license. A
  CerebrA-on-MNI152 block model is CC0 labels on a permissively licensed template, so `viewer/data/`
  built that way can be hosted publicly with attribution and the MNI copyright notice.

## Tier 2: free download, but non-commercial and/or share-alike

These are genuinely downloadable and scientifically valuable. They are kept out of the Tier 1 public
artifact because their licenses restrict commercial use and, for share-alike licenses, require
derivatives to carry the same license. A separate, clearly labeled non-commercial release could use
them. Attribution and citation requirements apply in every case.

| Dataset | N | Modalities | Access | License | Redistribute derived blocks/labels? |
|---|---|---|---|---|---|
| IXI | Nearly 600 healthy subjects, 3 London hospitals | T1, T2, PD, MRA, DWI (15 directions), NIfTI | Open download, no account, one tar per modality (T1 archive about 4.5 GB) | CC BY-SA 3.0, acknowledge the IXI website | Yes, but derivatives must stay CC BY-SA 3.0 |
| ABIDE I and II | 1,112 and 1,114 datasets, autism and typical controls, 17 and 19 sites | T1w anatomical, resting-state fMRI, phenotypes | NITRC/INDI download after free registration; preprocessed derivatives on public S3 | CC BY-NC-SA (3.0 in INDI terms), non-commercial research | Yes for non-commercial use, same license, with attribution and funding acknowledgment |
| NKI-Rockland Sample | About 1,500 participants, ages 6 to 85 across substudies | T1w, T2w, DWI, fMRI, ASL, FLAIR | Open imaging download via INDI/NITRC; high-dimensional phenotypes behind a DUA | CC BY-NC 4.0 for imaging data; DUA for detailed phenotypes | Imaging derivatives: yes, non-commercial, with attribution. Phenotypes: no |
| SALD (Southwest University Adult Lifespan Dataset) | 494 healthy adults, ages 19 to 80 | T1w MPRAGE, resting-state fMRI, defaced | Direct download via INDI, BIDS and tar formats on S3 | Creative Commons Attribution, Non-Commercial (INDI usage agreement) | Yes, non-commercial, cite the data descriptor |
| CoRR (Consortium for Reliability and Reproducibility) | 1,629 individuals, 3,357 anatomical scans, 5,093 resting fMRI scans, test-retest | Anatomical, resting fMRI, DWI, ASL/CBF | INDI/COINS, free NITRC registration | INDI terms: Creative Commons Attribution Non-Commercial, no version stated on the project page | Yes, non-commercial, with attribution. Verify per-subdataset terms before pooling |
| BigBrain | 1 post-mortem brain, 65 year old man | Histology reconstruction at 20 micrometer section resolution; 3D volumes at 40 to 400 micrometer; post-mortem MRI in raw release | Open download via CONP Portal and DataLad; main volume set 112.5 GB, raw data 937.3 GB | CC BY-NC-SA 4.0 | Yes, non-commercial, share-alike, with attribution |

Sources: IXI, https://brain-development.org/ixi-dataset/ ; ABIDE,
https://github.com/data-indi/disease/releases and
https://pyhealth.readthedocs.io/en/latest/api/datasets/pyhealth.datasets.ABIDEDataset.html ;
NKI-Rockland, http://fcon_1000.projects.nitrc.org/indi/pro/nki.html and
https://brain.labsolver.org/nki_rockland.html ; SALD,
https://fcon_1000.projects.nitrc.org/indi/retro/sald.html and
https://pmc.ncbi.nlm.nih.gov/articles/PMC6049036/ ; CoRR,
http://fcon_1000.projects.nitrc.org/indi/CoRR/html/concept.html and
https://spenhouet.com/open-imaging-index/datasets/corr ; BigBrain,
https://portal.conp.ca/dataset?id=projects/bigbrain-datalad and
https://ftp.bigbrainproject.org/bigbrain-ftp/License.txt .

Notes on Tier 2:

- IXI is the largest clean healthy-adult T1w set with a simple open download. Share-alike is the only
  obstacle, and it is manageable if the IXI-derived model ships as its own CC BY-SA artifact.
- BigBrain is not an MRI cohort and adds nothing to population statistics. Its value is laminar:
  histology-derived cortical depth profiles that 1 mm MRI cannot resolve, mapped onto the `depth`
  coordinate described in SCOPE.md. Non-commercial share-alike terms apply to anything derived from it.
- ABIDE, NKI-Rockland, SALD, and CoRR overlap in participants with each other and with OpenNeuro
  mirrors in some cases. Pooling without deduplication by subject identity would double count people
  and quietly bias the aggregate. Provenance tracking must record source dataset and subject ID.

## Tier 3: free of charge, but DUA or application required. Not incorporated.

No applications have been submitted for these cohorts. They are listed so the catalog is honest about
where the biggest and most disease-relevant data actually live, with the application steps documented
for a future decision.

### OASIS-3 (Washington University in St. Louis)

Free, and excellent for aging and Alzheimer disease questions. It is **not** open download, and its DUA
forbids redistributing the data, so OASIS-3-derived per-subject block models cannot be published in
this repository or the explorer.

- **What it is:** retrospective compilation from the WUSTL Knight ADRC over about 30 years.
  1,378 participants, ages 42 to 95: 755 cognitively normal and 622 at various stages of cognitive
  decline. Longitudinal, with visit timing given as days from study entry.
- **Modalities:** 2,842 MR sessions (T1w, T2w, FLAIR, ASL, SWI, time-of-flight, resting-state BOLD,
  DTI; many sessions include FreeSurfer volumetric segmentations), over 2,157 PET scans (PiB and
  florbetapir AV45 amyloid, FDG, with PET Unified Pipeline outputs), 1,472 CT sessions, and tau PET
  (AV1451, 451 baseline and 85 longitudinal) integrated into the main project as of December 2025.
  Clinical and cognitive data are included.
- **Access steps (official route):**
  1. Go to the OASIS access page, https://sites.wustl.edu/oasisbrains/home/access/ , and submit the
     "Request Access to All OASIS Datasets" form. Only email addresses issued by research
     institutions are approved; Gmail, Yahoo, and similar addresses are not. A UW address is the
     kind of address the form expects.
  2. Agree to the OASIS Data Use Agreement terms shown on that form (July 2025 version).
  3. Create a NITRC account. OASIS-3 and OASIS-4 data are accessed through NITRC-IR/XNAT after
     approval. Note: Central XNAT (central.xnat.org) was decommissioned on 2024-05-01 and the
     projects migrated; the OASIS site's dataset and request-access pages are the current route:
     https://sites.wustl.edu/oasisbrains/datasets/ and
     https://sites.wustl.edu/oasisbrains/request-access/ .
  4. OASIS-1 and OASIS-2 files are downloadable from the datasets page once the access request is
     submitted; OASIS-3 and OASIS-4 access is granted by email to the approved project.
- **Redistribution terms (DUA, July 2025):** no re-identification or contact attempts; no facial
  recognition use; **shall not share, distribute, or otherwise make available OASIS data, in whole
  or in part, to any third party, including collaborators, without prior written permission** (every
  collaborator must apply independently); secure access-controlled storage; **non-commercial
  academic research only**; retain only as long as needed, then destroy; acknowledge OASIS and the
  relevant principal investigators and grants in any public presentation of results or algorithms
  that benefited from the data.
- **What that means here:** even after approval, per-subject OASIS-3 block models stay private.
  Aggregate statistics are the usual publishable output, with acknowledgment. That is a research
  decision, not a repository ingestion step.

Sources: https://sites.wustl.edu/oasisbrains/datasets/ ,
https://sites.wustl.edu/oasisbrains/home/access/ ,
https://sites.wustl.edu/oasisbrains/central-xnat/ ,
https://bpb-us-e2.wpmucdn.com/sites.wustl.edu/dist/6/4383/files/2025/07/Data-Use-Agreement_July2025.pdf ,
https://www.nitrc.org/projects/oasis3 . Data descriptor: LaMontagne et al. 2019,
doi:10.1101/2019.12.13.19014902.

### ADNI (Alzheimer's Disease Neuroimaging Initiative)

- **What it is:** longitudinal multicenter study, over 60 sites in the USA and Canada, over 2,400
  participants enrolled across ADNI1, GO, 2, 3, and 4: cognitively normal, MCI, and Alzheimer disease.
  Structural MRI, FDG, amyloid and tau PET, CSF and blood biomarkers, genetics. Directly relevant to
  amyloid modeling.
- **Access:** application to the ADNI Data and Publications Committee through adni.loni.usc.edu,
  screened for affiliation with a scientific or educational institution, then agreement to the ADNI
  DUA. Free of charge.
- **Redistribution:** prohibited. The DUA states redistribution of individual participant-level data
  in any manner is prohibited; summary data publication is allowed; participant-level derived
  datasets must be submitted to the ADNI study PI and shared only through ADNI-LONI or another
  NIA-designated repository. The current DUA also restricts use of AI tools with public-facing
  interfaces for ADNI data. Nothing ADNI-derived at participant level can go in this repo.
- Sources: https://adni.loni.usc.edu/about/ ,
  https://adni.loni.usc.edu/wp-content/themes/adni_2023/documents/ADNI_Data_Use_Agreement.pdf .

### HCP (Human Connectome Project, WU-Minn Young Adult)

- **What it is:** about 1,200 healthy adults, ages 22 to 35. T1w and T2w structural, resting and task
  fMRI, high angular resolution DWI; 7T and MEG in subsets. Full release is about 80 TB.
- **Access:** register on ConnectomeDB and accept the Open Access Data Use Terms (restricted data,
  such as family structure, need a separate institutional process). Download from the requester-pays
  S3 bucket `hcp-openaccess`, meaning the downloader pays egress. That alone conflicts with the
  free-only rule at scale.
- **Redistribution:** unusually permissive for a DUA dataset. Original and derived Open Access data
  may be redistributed **under the same Data Use Terms**, and every downstream user must register
  and sign the terms before research use. A public repo cannot enforce that, so HCP-derived blocks
  do not belong in the public artifact.
- Sources: https://registry.opendata.aws/hcp-openaccess/ ,
  https://handbook.datalad.org/en/0.13_a/usecases/HCP_dataset.html .

### UK Biobank imaging

- **What it is:** about 100,000 participants with brain MRI (T1, T2 FLAIR, SWI, DWI, resting and task
  fMRI, ASL) inside a 500,000 person cohort. The largest imaging cohort in existence.
- **Access:** application through the Access Management System, Access Sub-Committee approval,
  signed Material Transfer Agreement, and access charges (imaging is the top fee tier). Analysis
  normally happens inside the UK Biobank Research Analysis Platform; downloads need an exemption.
  Results must be returned to UK Biobank and data destroyed at project end.
- **Verdict here:** not free, not open download, not redistributable. Out of scope unless a funded
  institutional project exists.
- Sources: https://spenhouet.com/open-imaging-index/datasets/uk-biobank-imaging/ ,
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6451771/ .

### Cam-CAN (Cambridge Centre for Ageing and Neuroscience)

- **What it is:** about 700 adults, ages 18 to 88, roughly 100 per decade. Structural T1/T2, DWI,
  perfusion and functional MRI, MEG, cognition. A strong lifespan normative cohort.
- **Access:** free, but by data access request stating specific hypotheses and subsets, under an
  online data usage agreement with binding conditions including non-commercial research use and
  institutional-server storage. Stage III data are by email request.
- **Verdict here:** Tier 3 by the no-DUA rule, despite being free. An OpenNeuro mirror (ds000221) is
  reported by a secondary index; its license must be verified in its own `dataset_description.json`
  before treating any mirror as Tier 1.
- Sources: https://datahub.aalto.fi/en/data-sources/cambridge-centre-for-ageing-and-neuroscience-cam-can-data ,
  https://atlaslongitudinaldatasets.ac.uk/datasets/cam-can .

## Segmentation software licensing (the other half of the problem)

Data license is only half the chain. The segmentation tool's license decides whether the pipeline
itself can be shared and rerun by others.

- **FreeSurfer `recon-all`:** free of charge, but requires registration for a license file, under the
  FreeSurfer Software License Agreement (not a standard open source license). The existing
  `scripts/freesurfer_batch.sh` depends on it. Output label volumes from your own subjects are yours
  to use under your data license, but the bundled average-subject demo data carries FreeSurfer terms,
  which is why DATA_SOURCES.md flags it.
- **FastSurfer segmentation only (`--seg_only`):** Apache-2.0 code, deep learning whole-brain
  segmentation producing FreeSurfer-compatible volumetric output, and the segmentation pipeline runs
  without a FreeSurfer license file. The surface pipeline still calls FreeSurfer binaries and needs
  the license. For block models, volumetric segmentation is what matters, so FastSurfer `--seg_only`
  is the clean, license-hassle-free route. Source: https://hounsfieldlab.com/tools/fastsurfer.html .
- **Atlas route, no per-subject segmentation:** CerebrA (CC0) labels on the MNI152 template (MNI
  permissive notice) give an immediately redistributable labeled block model, at the cost of being a
  template rather than a population.

## Verified sample download (2026-12-26)

Feasibility was tested in the development environment with a single openly licensed scan, capped
well under 50 MB. Nothing restricted was downloaded, and the sample was saved only to `/tmp`.

- License check first: `https://s3.amazonaws.com/openneuro.org/ds000030/dataset_description.json`
  returned HTTP 200 and `"License": "CC0"`, DOI 10.18112/openneuro.ds000030.v1.0.0.
- Subject list: `https://s3.amazonaws.com/openneuro.org/ds000030/participants.tsv` returned the
  272 participant table with per-modality availability flags.
- Scan: `https://s3.amazonaws.com/openneuro.org/ds000030/sub-10159/anat/sub-10159_T1w.nii.gz`
  returned HTTP 200, `Content-Length: 11637742` (about 11.6 MB), no account, no credentials.
- Downloaded to `/tmp/mcb-sample/sub-10159_T1w.nii.gz` (12 MB on disk). Header check: valid NIfTI-1
  (`n+1` magic), dimensions 176 by 256 by 256, 1.0 mm isotropic voxels. Exactly the grid the block
  model assumes.
- Conclusion: Tier 1 ingestion is feasible from this environment today. The bottleneck is
  segmentation compute, not data access.

## Ingestion and aggregation: next steps

Planned pipeline, in priority order. Steps 1 to 3 are incorporable under Tier 1 terms.

1. **Template model (immediate, redistributable).** Build the public demo from CerebrA labels on
   MNI152NLin2009cSym at 1 mm. Ship `viewer/data/` with CerebrA CC0 attribution and the MNI
   copyright notice. This replaces the FreeSurfer-licensed demo data as the public artifact.
2. **First population cohort: OpenNeuro ds004856 (CC0).** Download T1w only, per wave, via anonymous
   S3 sync with include patterns so fMRI and DWI are not pulled. Segment with FastSurfer `--seg_only`
   (Apache-2.0, no FreeSurfer license), then `mcb build` per subject. 464 participants is a realistic
   first aggregate and brings lifespan plus amyloid and tau derivative tables for stratification.
3. **Second cohort: OpenNeuro ds000030 (CC0), then other large CC0 T1w datasets** chosen by explicit
   criteria: 1 mm T1w, documented age and sex, diagnosis labels, defaced. Each new dataset gets a
   provenance record before ingestion, not after.
4. **Tier 2 cohorts (IXI first)** only as a separately licensed artifact under CC BY-SA terms.
   Never merged into the Tier 1 files.
5. **Tier 3 cohorts (OASIS-3, ADNI, HCP, Cam-CAN)** only through a formal application, with
   participant-level derivatives staying private. UK Biobank only inside a funded institutional project.

Per-subject processing, BIDS in, blocks out:

```
BIDS dataset (T1w only download)
  -> QC: header check (1 mm or resample note), defacing check, participants.tsv join
  -> segmentation: FastSurfer --seg_only (preferred) or FreeSurfer recon-all (license file required)
  -> aparc+aseg label volume in native space
  -> mcb build -> per-subject block model (native space, kept per subject)
  -> registration of the label volume to MNI152NLin2009cSym 1 mm (nearest neighbor for labels)
  -> population aggregation in MNI space (below)
```

Population aggregation in common space, which is where accuracy actually comes from:

- **Per-block region probability:** for each MNI voxel, the fraction of subjects whose registered
  label at that voxel is each region. The majority label is the population block model; the
  probability is its confidence. Boundary blocks will honestly show low confidence.
- **Per-region volume distribution:** mean, standard deviation, and percentiles of region volume
  (block count) across subjects, overall and stratified by age decade, sex, and diagnosis where the
  source cohort supports it. Longitudinal cohorts (ds004856, OASIS-3 if ever approved) also give
  within-subject change, which cross-sectional pooling cannot.
- **Uncertainty and QC reporting:** segmentation failure rate, registration quality, excluded
  subjects with reasons, and scanner/site as a recorded covariate. Multi-site pooling without site
  terms produces aggregates that describe scanners as much as brains.
- **Provenance manifest per artifact:** source dataset and version DOI, license, subject IDs included,
  segmentation tool and version, template, registration method, code version, and date. An aggregate
  without this manifest is not publishable, however many subjects went into it.

Compute honesty: FastSurfer segmentation is minutes per subject with a GPU and substantially slower
on CPU; `recon-all` is hours per subject. A 464 subject cohort is days of CPU time or a modest GPU
cluster run. Population numbers should not be promised before that compute is budgeted, and the full chain should
be tested on one subject (the ds000030 sample above is a suitable test case) before any batch run.

## Anatomy-expansion and resolution sources

The explorer labels the optic chiasm and ventricles from the demo segmentation. Optic nerves, subarachnoid
and spinal CSF compartments, spinal cord, large vessels and arterial territories are modeled overlays, and
cortical layers, layer-specific projections and neuropathology are schematic (SCOPE.md, ANATOMY_EXPANSION.md).
Candidate open upgrades, with redistribution terms checked separately from download access:

| Need | Candidate source | Terms to verify at source | Honest label after incorporation |
|---|---|---|---|
| Optic chiasm + tracts | CerebrA atlas on MNI152 template | CC0 labels; MNI permissive notice | Data-derived |
| Subarachnoid CSF shell | MNI ICBM152 CSF tissue-probability map | MNI permissive notice, copyright retained | Modeled-from-data (threshold) |
| Optic nerves, major vessels, cord stub | Reference-anatomy meshes (BodyParts3D / Z-Anatomy class) | CC BY 4.0 / CC BY-SA 4.0, attribution; share-alike files segregated | Modeled placement |
| Arterial territories | Published MNI arterial-territories atlas (Liu et al. 2023) | CC BY-SA 4.0 for atlas files | Data-derived |
| Subcortical nuclei | CIT168 probabilistic atlas | CC BY 4.0 | Data-derived (threshold choice) |
| Cortical layer thickness | BigBrain histology + laminar segmentation | CC BY-NC-SA 4.0 data terms; segregated derivative | Data-derived overlay, non-commercial |
| White-matter bundles | Population tractography atlas (87 bundles) | CC BY-SA 4.0 plus acknowledgment terms | Modeled (directionless, layer-blind) |
| Neuropathology panels | Per-file openly licensed micrographs; CC BY whole-slide crops | Per-file CC0/CC BY verification | Present as panels, not blocks |
| 7T / finer geometry | AHEAD 7T template and slab; ex vivo 7T donor volume | AHEAD exact release terms verified first; ex vivo volume CC0 | Offline selected-structure detail |

Not incorporated: spinal-cord templates or optic-nerve atlases whose redistribution terms are ambiguous or
institutional, raw terms-gated cohort data, and any finer grid made by subdividing 1 mm labels. Finer-than-1 mm
geometry is offline and audited against the 1 mm labels (RESOLUTION_7T.md); transport remains on a 1-4 mm grid.


## Priority summary

1. CerebrA on MNI152 for a clean public demo. No DUA, no fee, redistributable.
2. ds004856 and ds000030 from OpenNeuro under CC0 for the first real population aggregates.
3. IXI as a separate CC BY-SA artifact if more healthy adults are wanted.
4. AHEAD for subcortical and quantitative maps, after confirming the Figshare item license.
5. BigBrain for laminar depth profiles only, as a non-commercial share-alike derivative.
6. Anatomy overlays above, in licence-clean order: data-derived CSF shell and territories, attributed mesh
   overlays, micrograph panels. Ambiguous-terms templates stay out until terms are confirmed.
7. OASIS-3, ADNI, HCP, Cam-CAN: cataloged, application steps documented, not incorporated.
   UK Biobank: out of scope on cost and access terms.
