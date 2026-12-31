# Anatomy expansion: present, modeled, schematic, missing

Status words: **present** = drawn from labeled data in the explorer; **modeled** = drawn, but geometry or
values are a proxy, registration, threshold or textbook rule, not a direct measurement; **schematic** = a
teaching diagram or panel, not anatomy in the blocks; **missing** = described in text at most. A source can be
measured in its native space and still become modeled once placed into this explorer. Open-data candidates
below were checked for redistribution terms separately from "free to download"; terms are re-verified at the
source before anything is incorporated. See DATASETS.md for the wider catalog.

Baseline: FreeSurfer `cvs_avg35_inMNI152` aparc+aseg, 1 mm, 1,423,745 blocks, 112 structures.

## Summary

| Item | Status in explorer | Open upgrade path | After upgrade |
|---|---|---|---|
| Optic chiasm | Present (labeled structure) | CerebrA redrawn chiasm + tracts (CC0) | Present, cleaner licence |
| Optic nerve | Modeled overlay | Reference-anatomy mesh placed in explorer space (CC BY / CC BY-SA candidates) | Modeled placement |
| Optic tract / radiation | Schematic / described | CerebrA label; population tractography bundle (CC BY-SA + terms) | Modeled |
| Ventricular CSF | Present (labeled ventricles) | None needed | Present |
| Subarachnoid CSF / cisterns | Modeled compartment | Population CSF probability map, thresholded, ventricles subtracted (MNI permissive notice) | Modeled-from-data |
| Spinal cord / spinal CSF | Modeled compartments | Reference mesh, or segmentation of an openly licensed subject | Modeled placement |
| Large arteries / veins | Modeled overlay | Reference-anatomy vessel meshes (CC BY / CC BY-SA candidates) | Modeled placement |
| Arterial territories | Modeled (approximate) | Published MNI arterial-territories atlas (CC BY-SA) | Data-derived |
| Cortical microvessels | Schematic only | None open at whole-brain scale | Missing as measured anatomy |
| Cortical layers 5/6 | Schematic | Histology laminar atlas overlay (non-commercial share-alike caveat) | Data-derived overlay |
| Layer-specific projections | Schematic arrows | Textbook rules; tractography bundles are layer-blind | Modeled |
| Neuropathology | Schematic panels | Openly licensed micrograph panels; 3-D pathology volumes after licence verification | Present as panels |
| 0.5 mm detail | Offline strategy (RESOLUTION_7T.md) | 7T / ex vivo openly licensed volumes, chunked | Present regionally |

## Optic pathway, CSF, spinal cord, vessels

The source lookup table includes an optic chiasm label, and the explorer draws it. There is no left/right
optic-nerve or optic-tract label in aparc+aseg, so optic nerves are a modeled overlay and tract/radiations are
not labeled anatomy. CerebrA (CC0) hand-redrew the chiasm including optic tracts, but still not the
intraorbital optic nerves.

The source `CSF` label is mostly periventricular/partial-volume CSF, not a segmented subarachnoid space, and
the sparse vessel labels are intensity-based voxels, not a vessel tree; neither is presented as those
anatomies. Subarachnoid space, basal cisterns and spinal CSF are therefore modeled compartments. The cleanest
data-derived upgrade is a population CSF tissue-probability map (MNI ICBM152, permissive notice with copyright
retained), thresholded with ventricles subtracted: measured population probability turned into a hard shell by
a chosen threshold, labeled modeled-from-data. No open atlas cleanly segments the true subarachnoid compartment
with trabeculae and cisterns as its own label.

The brainstem label stops near the foramen magnum; there is no spinal cord label. Spinal cord and spinal
subarachnoid space are modeled placement below the labeled brain, useful as a visualization and as a lumped
CSF reservoir for transport bookkeeping (AMYLOID_MODEL_INTERFACE.md). The full cord extends far below the
explorer field of view. Candidate cord templates with ambiguous redistribution terms are not incorporated
until terms are confirmed in writing; reference-anatomy meshes under CC BY / CC BY-SA, or a segmentation made
from an openly licensed subject, are the clean routes.

Large cerebral arteries and veins are modeled overlays; arterial territories are approximate. A published
MNI-space arterial-territories atlas derived from stroke lesion distributions (CC BY-SA) would make territories
data-derived. Cortical microvessels, penetrating arterioles and perivascular spaces have no open whole-brain
source and remain schematic.

Licence containment: CC BY-SA assets do not relicense the whole explorer, but adapted versions of those files
must stay share-alike with attribution and change notes, in clearly separated files. Raw Human Connectome
Project data is terms-gated and is not re-hosted; derived atlases released under CC licences are used only
under those terms plus required acknowledgments.

## Cortical layers and projections

Cortex is about 2-4 mm thick, so a 1 mm block spans much of its thickness. Painting blocks as "layer 5" would
be dishonest. The explorer's depth coordinate is coarse inner-to-outer position, and layer 5/6 content is a
schematic column/panel: where layers are relatively thick or thin, and textbook circuit rules (layer 5
extratelencephalic output to striatum, brainstem and spinal cord; layer 6 corticothalamic output to thalamus;
layers 2/3 to other cortex; layer 4 receiving thalamic input).

Real laminar data exist as histology: BigBrain is one post-mortem brain reconstructed at 20 micrometre section
resolution, with a CNN laminar segmentation of all six layers (Wagstyl et al. 2020). Honest use is a surface
overlay or depth-profile panel showing relative layer thickness per region. Its data terms are widely listed
as CC BY-NC-SA 4.0, so derived files would be non-commercial share-alike and must stay segregated; article
licence is not data licence. Historical laminar measurements (von Economo and Koskinas, 1925) can be cited and
redrawn as a small comparison chart without lifting modern digitizations.

There is no open human dataset of layer-specific axon projections. Population tractography (for example an
87-bundle atlas from 1,065 subjects, CC BY-SA plus acknowledgment terms) shows white-matter bundles that are
directionless, layer-blind and prone to false positives. It can be shown labeled exactly that way, never as
individual axons or layer output. Cross-species connectivity data is not used to draw human projections.

## Neuropathology

Plaques, tangles, neuropil threads, glial reaction and layer-wise neuronal loss are below MRI resolution and
are not measured in these blocks. The explorer shows them as schematic panels tied to regions and tours, not
as texture painted onto voxels.

Honest upgrades, in order: openly licensed micrograph panels (per-file CC0/CC BY verification, with stain,
scale bar, donor context, source and licence on each panel); a CC BY whole-slide entorhinal dataset shipped as
downsampled crops with attribution; and, after data licence verification, coaligned histology plus 7T
whole-brain Alzheimer reconstruction volumes at about 200 micrometres as a 3-D overlay. Quantitative
neuropathology atlases under institute terms or non-commercial terms are linked or cited under those terms,
not embedded as if they were permissively licensed.

## Resolution and smaller voxels

Subdividing 1 mm labels adds zero anatomy. Smaller blocks only mean something with a higher-resolution
source: in-vivo 7T templates and slabs, ex vivo 7T volumes (including a CC0 100 micrometre donor brain), or
histology. Whole-brain counts scale by 8 per halving (1 mm 1.42 M blocks; 0.5 mm 11.39 M; 0.25 mm 91.12 M),
so finer geometry is an offline, chunked, level-of-detail strategy for selected structures, with transport
kept on a 1-4 mm grid. Full analysis: RESOLUTION_7T.md.

## Next steps

Data-derived CSF shell; data-derived arterial territories; licensed mesh overlays for optic nerves, major
vessels and cord stub with attribution files; micrograph panels for neuropathology tours; finer subcortical
atlases where licences allow. Nothing with unclear terms is redistributed, and modeled or schematic labels are
not weakened when an overlay improves.
