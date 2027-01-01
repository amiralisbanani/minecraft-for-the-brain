# Open whole-brain human microvessel / cortical microvasculature data

Research date: 2026-12-31. Scope: a 1 mm FreeSurfer-average brain explorer
published as a public GitHub Pages site / public repository. The question is
whether a measured, whole-brain human microvessel (capillary / small-vessel)
density layer can be redistributed in that public repo, and if not, what
modeled parameters are defensible.

## Bottom line

**No ready-made, redistributable, whole-brain human microvessel/capillary
density map was found.** Every candidate falls into one of four buckets:

1. **Macrovascular only** (arteries/veins visible on TOF-MRA/SWI, roughly
   >=0.5-1 mm vessels): Bernier et al. 2018, Viviani 2016,
   Mouches & Forkert 2019, age-specific TOF templates 2026. These are real
   whole-brain human maps in MNI space, some cleanly CC BY, but they do not
   measure capillaries or cortical microvasculature. Labelling them
   "microvessels" would be wrong.
2. **Raw whole-brain histology / tomography from which a vessel density
   could be derived, but no released vessel segmentation/density file:**
   Alkemade et al. 2022 (2 specimens, stains shared "without any
   restrictions", article CC BY 4.0) and the Extremely Brilliant Brain
   HiP-CT dataset (1 specimen, CC BY 4.0, 13.7 TiB). Deriving and
   redistributing your own derived density from these is licence-clean,
   but it is a substantial segmentation project, single/few-donor, and
   the Alkemade vessel map shown in the paper is described as
   "preliminary" and is not among the listed downloads.
3. **Histology volumes with no vessel label and a non-commercial
   share-alike licence:** BigBrain (CC BY-NC-SA 4.0). Usable in a public
   non-commercial repo only if the derived layer is also CC BY-NC-SA,
   and vessels would still have to be segmented from a cell-body stain.
4. **Non-human or sample-based stereology:** VesselGraph (mouse,
   CC BY-NC 4.0) and the human stereology literature
   (Lauwers/Cassot; Kubikova et al. 2018), which gives defensible
   tissue-level densities but no spatial map.

**Recommendation:** ship a clearly labelled *modeled* microvessel density
layer using the tissue parameters in the last section, optionally overlaid
with a real macrovascular probability layer from Mouches & Forkert 2019
(CC BY 4.0, figshare) labelled as arteries. Do not redistribute the
Bernier/Braincharter atlas files without written permission: no clear
data licence was found for them. If a measured microvessel layer is ever
required, derive it from Alkemade et al. 2022 MNI-space stains (or EBB)
and publish the derivation code and attribution; that is the only
licence-clean measured route identified.

---

## Candidates in detail

### 1. Bernier, Cunnane & Whittingstall 2018 — cerebrovascular atlas (Braincharter)

- Paper: "The morphology of the human cerebrovascular system",
  *Human Brain Mapping* 39:4962-4975. DOI 10.1002/hbm.24337.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6866388/
- Species/coverage: human, whole brain, n=42 healthy adults (mean age 22).
- Modality/resolution: 3 T TOF-MRA (0.625 x 0.625 x 1.3 mm) for arteries and
  SWI (0.6 x 0.6 x 1.2 mm) for veins; probabilistic arterial and venous
  maps in MNI 0.5 mm space, 1-100 vessel-probability scale, plus regional
  densities/diameters. The paper itself frames the target as small
  vessels of ~1 mm. **Capillaries (5-10 um) are two orders of magnitude
  below this and are not measured.**
- Format: NIfTI maps in the Braincharter package.
- Download URL (verbatim from the paper): https://github.com/braincharter/vasculature
  ("will be freely available for public use" / "publicly available").
- Licence/redistribution: **ambiguous — treat as not redistributable.**
  The article is © 2018 Wiley Periodicals, Inc. (not CC). Secondary
  sources conflict: one site reports "GPL v3.0 as stated in the repository
  README; no separate licence is given for the atlas files"
  (https://everybrain.net/about.html), while code registries report
  "License: none: the authors keep all their rights" for the same repo.
  "Freely available for public use" is an access statement, not a
  redistribution licence for the atlas data files.
- Usable in public repo? **No, not without permission** — and even with
  permission it is a macrovascular (artery/vein) layer, not microvessels.

### 2. Alkemade et al. 2022 — unified 3D map (histology + 7 T qMRI)

- Paper: "A unified 3D map of microscopic architecture and MRI of the
  human brain", *Science Advances* 8:eabj7892.
  DOI 10.1126/sciadv.abj7892. https://pmc.ncbi.nlm.nih.gov/articles/PMC9045605/
- Species/coverage: human, whole brain, 2 post-mortem specimens
  (female, 75 and 59 years), ~800 microscopy sections per brain.
- Resolution: sections scanned at 21 um in-plane (20 um nominal in the
  paper's vessel analysis), reconstructed at 200 um in blockface space;
  stains/blockface/MRI also coregistered to MNI2009b at 0.5 mm.
  7 T quantitative MRI at 400 um isotropic.
- Vessel content: Fig. 2B shows "reconstructed blood vessels extracted
  from the coregistered stainings"; Fig. 3B shows "density maps of blood
  vessels detected from the background of the 20-um sections realigned
  in 3D at 200 um, projected, and averaged into MNI space at 0.5 mm."
  The text calls these "**preliminary mappings of the mesoscopic
  vasculature**". Mesoscopic here means vessels detectable as background
  features in 20 um sections — larger microvessels/penetrating vessels,
  not a validated capillary segmentation.
- Format/downloads: Table 1 lists original stain .tiff archives, 3D
  reconstructions, MNI coregistrations, automated parcellations, and
  registration scripts, with DOIs (verbatim):
  - Original stains: 10.21942/uva.16844500 and 10.21942/uva.16843039
  - 3D reconstructions: 10.21942/uva.16834114 and 10.21942/uva.14260064
  - MNI coregistrations (0.5 mm): 10.21942/uva.16834186 and 10.21942/uva.14260088
  - Parcellations: 10.21942/uva.16834159 and 10.21942/uva.14260079
  - Scripts: 10.21942/uva.16834132 and 10.21942/uva.14260673
  **No vessel-density file is listed in Table 1.** The Fig. 3B density
  map does not appear to be a released download; it would have to be
  re-derived from the stains.
- Licence/redistribution: article is CC BY 4.0 ("permits unrestricted
  use, distribution, and reproduction in any medium, provided the
  original work is properly cited"); datasets are "shared without any
  restrictions". This is the cleanest rights position of any candidate.
  Caveat: the licence of each figshare/UvA record should still be checked
  at download time and recorded in the repo.
- Usable in public repo? **Yes for a self-derived layer** (with citation),
  but: 2 donors, no released vessel map, derivation = vessel detection
  on multi-stain sections with 600-1000 um sampling interval per stain
  (full coverage only by collapsing stains), registration to a 1 mm
  FreeSurfer average still needed, and the result must be labelled
  mesoscopic/preliminary, not capillary density.

### 3. Extremely Brilliant Brain (EBB) — HiP-CT whole human brain, via EBRAINS

- Paper: "The Extremely Brilliant Brain: An Isotropic Microscale Human
  Brain Dataset", https://pmc.ncbi.nlm.nih.gov/articles/PMC12874060
- Species/coverage: human, one whole post-mortem brain (male, 63 years).
- Resolution: isotropic 7.72 um/voxel HiP-CT; 18,709 x 18,709 x 21,517
  voxels, 13.7 TiB before masking/compression. Contrast shows
  microvasculature; vasculature tracing is demonstrated, but **no
  whole-brain vessel segmentation or density map is released**.
- Format: OME-Zarr and JPEG2000; paired MRI as compressed NIfTI;
  BIDS TSV/JSON metadata. Also released via EBRAINS, aligned to BigBrain
  space.
- Download URLs (verbatim from the paper):
  https://www.ebi.ac.uk/biostudies/bioimages/studies/S-BIAD1939
  https://human-organ-atlas.esrf.fr/
  https://search.kg.ebrains.eu/instances/fe09ed63-983f-4832-b7e3-e1131a95b870
  Dataset DOI 10.15151/ESRF-DC-2268032801; raw data DOI
  10.15151/ESRF-ES-873257979.
- Licence: "All data can be browsed, downloaded and re-used under a
  Creative Commons Attribution 4.0 International license (CC BY 4.0)."
- Usable in public repo? Licence-clean for a self-derived layer, but
  practically heavy: 13.7 TiB source, single donor, vessel segmentation
  at 7.72 um across a whole brain is a research project, and downsampling
  to a 1 mm density still needs registration to the explorer's space.
  Best treated as a future validation source, not a drop-in layer.

### 4. BigBrain (Amunts et al. 2013) and EBRAINS/siibra generally

- Species/coverage: human, one brain (65-year-old man), 7,404 histological
  sections, Merker (cell-body) stain.
- Resolution: 20 um isotropic sections; released 3D volumes at 100, 200,
  300, 400 um in MNI and histological space, MINC and NIfTI; 40 um blocks.
- Vessel content: **none released.** The classified volumes contain
  tissue classes only (background, CSF, cortical gray, white, cerebellum,
  cortical layer 1, subcortical gray, pineal, cerebellum/brainstem gray
  and white) — no blood-vessel class. Vessels would need segmentation
  from a stain optimised for cell bodies.
- Download URLs (verbatim): https://bigbrain.loris.ca/
  https://ftp.bigbrainproject.org/bigbrain-ftp/Welcome.txt
  https://bigbrainproject.org/maps-and-models.html
  (also via EBRAINS siibra explorer and the CONP portal,
  https://portal.conp.ca/dataset?id=projects/bigbrain-datalad)
- Licence: CC BY-NC-SA 4.0
  (https://ftp.bigbrainproject.org/bigbrain-ftp/License.txt:
  "BigBrain is licensed under: Creative Commons
  Attribution-NonCommercial-ShareAlike 4.0 International Public License";
  FTP welcome adds "For research purposes only, no commercial use without
  written consent."). A derived density layer redistributed publicly
  would have to carry CC BY-NC-SA 4.0 and be non-commercial.
- EBRAINS generally: a repository, not a licence. Providers choose a
  licence per dataset (CC licences accepted, excluding no-derivatives);
  each dataset's own terms govern. No EBRAINS-hosted ready-made human
  microvessel density map was found; the relevant EBRAINS items are
  BigBrain and EBB above.
- Usable in public repo? Only as a self-derived, CC BY-NC-SA layer.
  Not recommended: share-alike/non-commercial terms propagate to the
  derived file and the source has no vessel contrast advantage over
  Alkemade/EBB.

### 5. Mouches & Forkert 2019 — statistical atlas of cerebral arteries

- Paper: *Scientific Data* 6:29, DOI 10.1038/s41597-019-0034-5.
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6472360/
- Species/coverage: human, whole brain, 544 multi-centre TOF-MRA + T1
  datasets from healthy subjects.
- Resolution/format: four NIfTI files in MNI space at 0.5 mm isotropic:
  tofAverage.nii.gz, vesselProbabilities.nii.gz (%), vesselRadius.nii.gz
  (mm), vesselRadiusStd.nii.gz (mm).
- Download: figshare collection DOI 10.6084/m9.figshare.c.4215089
  (cited in the paper); lab downloads page
  https://www.ucalgary.ca/labs/miplab/downloads
- Licence: article CC BY 4.0; atlas described as "a free and public
  neuroimaging resource". Confirm the figshare record licence at
  download and record it; figshare deposits for this journal are
  normally CC BY.
- Usable in public repo? **Yes, as a macrovascular artery layer**
  (probability/radius), with attribution. It is the best redistributable
  *measured* vessel layer found — but arteries only, TOF-visible calibre,
  no veins, no capillaries. Label accordingly.

### 6. Viviani 2016 — digital atlas of middle to large brain vessels

- Paper: *Frontiers in Neuroanatomy* 10:12, DOI 10.3389/fnana.2016.00012.
  http://pmc.ncbi.nlm.nih.gov/articles/PMC4756124/
- Species/coverage: human, N=38 healthy participants, TOF-MRA, MNI space.
- Resolution/format: vessel-frequency (%) NIfTI at native high resolution
  plus 1 mm and 2 mm isotropic resamplings, as supplementary material.
  Title says it plainly: **middle to large vessels**.
- Download: supplementary material of the article (the paper points to a
  university website; a later citing paper gives
  https://www.uniklinik-ulm.de/psychiatrie-und-psychotherapie-iii/forschung-studien/clinical-neuroimaging.html).
  Link rot is a risk; the Frontiers supplementary file is the durable copy.
- Licence: CC BY (article and supplement).
- Usable in public repo? Yes with attribution, as a macrovascular layer.
  Superseded by Mouches & Forkert (544 vs 38 subjects, radius maps),
  except that Viviani's 1 mm resampling matches the explorer grid.

### 7. Age-specific cerebral vessel templates 2026 (Xu et al.)

- Paper: *Scientific Data*, DOI 10.1038/s41597-026-07710-5.
  https://www.nature.com/articles/s41597-026-07710-5
- Species/coverage: human, 1,288 healthy adults (19-92 years), TOF-MRA;
  age-specific MRA templates, vessel probability, **vessel density**, and
  vessel radius maps. Note: this "density" is density of TOF-visible
  (macro) vessels, not microvessel density.
- Resolution/format: NIfTI, 0.5 mm isotropic, age-specific spaces.
- Download (verbatim): https://doi.org/10.6084/m9.figshare.30948377.v1
- Licence: CC BY-NC-ND 4.0 for the article — **NoDerivatives** makes
  resampling/re-registering into the explorer and redistributing the
  result impermissible. Do not use in the public repo.

### 8. VesselGraph (Paetzold et al. 2021) — mouse

- Species/coverage: **mouse**, whole-brain vessel graphs from cleared
  brains (including C57BL/6), millions of nodes/edges.
- Format: CSV graphs. Download: https://github.com/jocpae/VesselGraph
  (dataset DOI 10.5281/zenodo.5301621).
- Licence: data CC BY-NC 4.0; code MIT.
- Usable in public repo? Legally yes for non-commercial use with
  attribution, scientifically no as a human layer: wrong species, and
  registering a mouse capillary graph onto a human 1 mm average would
  fabricate human anatomy. Useful only as a methods/topology reference
  (e.g. segment-length and branching statistics), cited as mouse.

### 9. Allen Institute resources

- No Allen whole-brain human (or mouse) microvessel density map was
  found. Allen resources relevant here are reference atlases and
  cell-type/gene-expression data; the Allen Human Reference Atlas 3D
  (2020) materials are CC BY 4.0 as of 2022-09-01, while general Allen
  content terms restrict commercial redistribution and require citation
  (https://alleninstitute.org/legal/citation-policy). MICrONS vasculature
  masks exist for ~1 mm3 of mouse visual cortex — wrong species and
  coverage for a whole-brain human layer.
- Usable in public repo? Nothing suitable to redistribute for this layer.

### 10. Zenodo / Figshare / OSF sweep

- Figshare: Mouches & Forkert collection (above) and the 2026
  age-specific templates (CC BY-NC-ND, above) are the substantive hits;
  UvA figshare hosts the Alkemade deposits (DOIs above).
- Zenodo: VesselGraph DOI 10.5281/zenodo.5301621 (mouse, CC BY-NC);
  whole-brain meso-vein 7 T dataset (DOI 10.5281/zenodo.23316300,
  CC BY 4.0) is per-subject 0.35 mm vein imaging, not a group density
  atlas; IXI-MRA vessel annotations (Zenodo 10.5281/zenodo.17393202)
  are per-subject macrovascular segmentations.
- OSF: no human microvessel density atlas found; OSF hosts e.g. the
  BigBrain-to-MNI co-registration (https://osf.io/xkqb3/, CC BY 4.0 for
  that co-registration dataset, which does not change BigBrain's own
  CC BY-NC-SA terms) and arterial-network modelling data — neither is a
  microvessel map.
- Conclusion of sweep: no additional ready-made human microvessel
  density map with a redistribution licence exists in these repositories
  as of the research date.

---

## Human microvessel density parameters for a modeled layer

Two human stereology/morphometry sources anchor the numbers. They use
different methods and definitions, so ranges are given and the modeled
layer should use **relative** densities (normalised to cortex = 1.0)
rather than pretend to absolute voxelwise truth.

### Source A — Kubikova et al. 2018 (tissue comparison, 2 human brains)

"Numerical and length densities of microvessels in the human brain",
*Journal of Chemical Neuroanatomy* 88:22-32,
DOI 10.1016/j.jchemneu.2017.11.005.
https://www.sciencedirect.com/science/article/pii/S0891061817302119
Laminin immunohistochemistry, 32 samples, optical disector; values after
shrinkage correction (mean ± SD):

| Tissue | Numerical density NV (mm^-3) | Length density LV (mm per mm^3, i.e. mm^-2) |
|---|---|---|
| Cerebral cortex | 1311 ± 326 | 255 ± 119 |
| Subcortical grey matter (basal ganglia + thalamus) | 1350 ± 445 | 328 ± 117 |
| White matter | 222 ± 147 | 160 ± 96 |

Cerebellar cortex and cerebellar white matter were sampled, but the
abstract does not report their values; do not invent them (see modeled
assumption below). Note NV counts vessel segments via branching points,
so it is not comparable to segment counts from 3D reconstructions.

A targeted search for a "Krebs" human brain microvessel-density source
returned no such dataset or density table (hits were unrelated); the
tissue-comparison stereology above is the Kubikova et al. study, which
is the source that reports cortex/subcortical/white-matter values.

### Source B — Lauwers et al. 2008 / Cassot et al. 2006 (cortical morphometry)

"Morphometry of the human cerebral cortex microcirculation",
*NeuroImage* 2008; and Cassot et al., *Microcirculation* 2006.
India-ink injected human cortex, confocal microscopy, 3D reconstruction.
Values as tabulated in a later modelling comparison
(https://pmc.ncbi.nlm.nih.gov/articles/PMC3878164/):

- Vessel (segment) density: 7,473-14,069 per mm^3
- Capillary diameter: 6.66 ± 1.70 um
- Mean capillary segment length: 52.95 ± 49.75 um
- Vascular volume fraction (all microvessels): 2.43-3.02% of cortical
  volume; capillary-only fraction ~1.0-1.5%
- Surface area/volume: 10.19-12.85 mm^2/mm^3
- Cortical length density implied by these reconstructions is higher
  (~465-600 mm/mm^3) than Kubikova's 255 mm/mm^3 — a known
  method/definition difference (ink filling and full 3D tracing vs
  laminin stereology in 2 brains). Present length density as a range,
  not a point value.

### Recommended modeled parameters (1 mm voxels)

Relative microvessel density, cortex = 1.00, derived from Source A ratios
(LV: subcortical grey 328/255 = 1.29, white 160/255 = 0.63; NV ratios are
1.03 and 0.17 respectively, so the ranges below span both):

| Tissue class | Relative density (modeled) | Length density LV (mm/mm^3) | Vascular volume fraction |
|---|---|---|---|
| Cerebral cortex | 1.00 (reference) | 255-600 (method range) | 2.4-3.0% (measured, Source B) |
| Subcortical grey matter | 1.0-1.3, use 1.15 | ~328 (Source A) | ~2.5-3.5% (inferred by scaling) |
| Cerebral white matter | 0.35-0.65, use 0.50 | ~160 (Source A) | ~1.0-1.5% (inferred by scaling) |
| Cerebellar cortex | 0.9-1.0, use 0.95 — **assumption**, grey-matter-like; not a measured value from the sources above | not reported in abstract | ~2.0-2.8% (inferred) |
| Cerebellar white matter | 0.35-0.65, use 0.50 — assumption, as cerebral white matter | not reported in abstract | ~1.0-1.5% (inferred) |
| Brainstem | 0.6-1.0 mixed grey/white — assumption | pons sampled in Source A, value not in abstract | inferred only |

Rules for honest presentation in the explorer:

1. Label the layer "modeled microvessel density (tissue-based)" and show
   the table above, with citations, in the UI/repo. Never call it
   measured, an atlas, or a segmentation.
2. Colour by relative density; if absolute units are shown, show the
   method range for cortex and mark subcortical/white/cerebellar volume
   fractions as inferred.
3. Keep any real macrovascular overlay (Mouches & Forkert arteries,
   CC BY 4.0) as a separate, separately labelled layer. Do not merge it
   into the microvessel layer or imply the combination is measured
   microvasculature.
4. Do not use mouse (VesselGraph) geometry or densities as human values;
   at most cite it for network topology context, labelled as mouse.
5. Cerebellar and brainstem values are assumptions pending a source
   that reports them; flag them as such wherever the numbers appear.

## References

- Bernier M, Cunnane SC, Whittingstall K. The morphology of the human
  cerebrovascular system. *Hum Brain Mapp*. 2018;39:4962-4975.
  DOI 10.1002/hbm.24337. https://pmc.ncbi.nlm.nih.gov/articles/PMC6866388/
  Data: https://github.com/braincharter/vasculature (licence unclear).
- Alkemade A, et al. A unified 3D map of microscopic architecture and MRI
  of the human brain. *Sci Adv*. 2022;8:eabj7892.
  DOI 10.1126/sciadv.abj7892. https://pmc.ncbi.nlm.nih.gov/articles/PMC9045605/
  Data DOIs listed in section 2.
- Chourrout M, et al. The Extremely Brilliant Brain: An Isotropic
  Microscale Human Brain Dataset. https://pmc.ncbi.nlm.nih.gov/articles/PMC12874060
  Data: https://www.ebi.ac.uk/biostudies/bioimages/studies/S-BIAD1939 (CC BY 4.0).
- Amunts K, et al. BigBrain: an ultrahigh-resolution 3D human brain model.
  *Science*. 2013;340:1472-1475. DOI 10.1126/science.1235381.
  Data: https://bigbrain.loris.ca/ (CC BY-NC-SA 4.0).
- Mouches P, Forkert ND. A statistical atlas of cerebral arteries
  generated using multi-center MRA datasets from healthy subjects.
  *Sci Data*. 2019;6:29. DOI 10.1038/s41597-019-0034-5.
  Data: figshare DOI 10.6084/m9.figshare.c.4215089.
- Viviani R. A digital atlas of middle to large brain vessels and their
  relation to cortical and subcortical structures. *Front Neuroanat*.
  2016;10:12. DOI 10.3389/fnana.2016.00012.
- Xu C, et al. Age-specific cerebral vessel templates across the lifespan
  of healthy adults. *Sci Data*. 2026. DOI 10.1038/s41597-026-07710-5.
  Data: https://doi.org/10.6084/m9.figshare.30948377.v1 (CC BY-NC-ND 4.0).
- Paetzold JC, et al. Whole Brain Vessel Graphs (VesselGraph). NeurIPS
  2021 Datasets and Benchmarks. Data: https://github.com/jocpae/VesselGraph
  DOI 10.5281/zenodo.5301621 (mouse, CC BY-NC 4.0).
- Kubikova T, Kochova P, Tomasek P, Witter K, Tonar Z. Numerical and
  length densities of microvessels in the human brain. *J Chem
  Neuroanat*. 2018;88:22-32. DOI 10.1016/j.jchemneu.2017.11.005.
- Lauwers F, et al. Morphometry of the human cerebral cortex
  microcirculation. *NeuroImage*. 2008. Cassot F, et al. A novel
  three-dimensional computer-assisted method for a quantitative study of
  microvascular networks of the human cerebral cortex.
  *Microcirculation*. 2006;13:15-32. Values via
  https://pmc.ncbi.nlm.nih.gov/articles/PMC3878164/
