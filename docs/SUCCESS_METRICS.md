# Success metrics and pass thresholds

Date: 2026-12-31. For Minecraft for the Brain: how the
project would know it is succeeding, stated as measurable criteria with
pass thresholds *before* the measurements are taken, plus current status
where a measurement already exists. "Not yet measured" is a status, not a
failure; inventing a number would be. Thresholds are targets for the next
evaluation round and should be revised only with the reason recorded.

## A. Educational effectiveness

Design assumed: pre/post study with the explorer (guided tours + free
exploration, ~30-45 min), a structure-identification test using held-out
views (not the tour screenshots), a misconception check, and a 2-week
retention re-test on a subsample. Minimum n = 30 for the headline claims;
report effect sizes with confidence intervals, not p-values alone.

| # | metric | how measured | pass threshold | current status |
|---|---|---|---|---|
| A1 | Structure identification gain | 20-item test (name the highlighted structure / find the named structure), pre vs post | mean gain >= 20 percentage points; post mean >= 70% | not yet measured |
| A2 | Spatial understanding | 10 items requiring relations (medial/lateral, above/below, neighbours) in novel slice orientations | post mean >= 65% and gain >= 15 points | not yet measured |
| A3 | Retention | A1 re-test at 2 weeks, no re-exposure | retains >= 70% of the immediate gain | not yet measured |
| A4 | Task success in UI | 5 scripted tasks (find structure X, isolate a group, start transport lab, change colouring, reset view), unassisted | >= 85% of participants complete each task; median time <= 60 s/task | not yet measured |
| A5 | Usability | System Usability Scale after session | mean SUS >= 70 ("good") | not yet measured |
| A6 | Modelled-vs-measured literacy | 6 items: which layers are measured anatomy vs modelled or schematic approximations (DWI, synapse density, CSF compartments, spinal cord, optic nerves, vessels, layers/projections, neuropathology, perfusion, smooth/tetrahedral view) | >= 80% correct post-session | not yet measured; labelling exists in UI, comprehension untested |
| A7 | Transport intuition | 6 items: predict ordering (cortex before deep grey), diffusion-only failure, sleep vs awake residual direction | >= 70% correct post; gain >= 20 points | not yet measured |
| A8 | Accessibility | keyboard-only completion of A4 tasks; colour-vision-safe palette check; text alternative for tours | all A4 tasks completable by keyboard; no information carried by colour alone | not yet audited |
| A9 | Performance floor | load + first interaction on a mid-range laptop, cold cache; sustained frame rate during orbit/fly | interactive <= 3 s; >= 30 fps median | not yet measured on reference hardware |
| A10 | Reach / completion (descriptive, not a quality claim) | tour starts vs completions, return visits, classroom adoptions | report only; no pass threshold (popularity is not learning) | not instrumented |

Fail handling: if A1/A2 miss, the fix is pedagogical (tour design, retrieval
practice prompts), not more structures. If A6 misses, modelled layers get
stronger visual labelling before any new modelled layer ships. A8/A9 are
release gates, not aspirations.

## B. Geometry and rendering integrity

Measured on the shipped labels (MARGIN_SMOOTHING.md).

| # | metric | pass threshold | current status |
|---|---|---|---|
| B1 | Smoothed partition fidelity, default sigma | median structure Dice >= 0.99; no structure Dice < 0.90; no vanished structures | **pass at sigma 0.5 mm** (median 1.0000, min 0.995, none vanished); sigma 0.75 conditional (median 0.9745, 4 structures < 0.90, all small/diffuse labels); sigma 1.0 **fail** (24 < 0.90) |
| B2 | Per-structure volume preservation | <= 5% change for structures >= 500 voxels; <= 10% for smaller | **pass at sigma 0.5** (max +0.87%); sigma 0.75 fails for ctx-lh-unknown (-28%) and WM-hypointensities (-10.2%) without small-label protection |
| B3 | Interface conformity | >= 90% of interface edges exactly conforming; crossing mismatch 0 on conforming edges | **pass** (91.0-91.4% across sigmas, mismatch 0); mesh-vertex conformity still to measure after real mesh extraction |
| B4 | Shipping size | smooth-view data adds <= 500 KB compressed to the single-file build | labels pass (205 KB smoothed vs 212 KB shipped); 1 mm margin field **fails** (1.39 MB clipped uint8); 2 mm margin passes (204 KB); offline meshes TBD |
| B5 | Reference anatomy unchanged | voxel view, picking and volumes byte-identical to shipped labels when smooth view is off | pass by construction in prototype (separate artefacts); re-verify in any integrated build |

## C. Transport model: verification (is the solver right?)

| # | metric | pass threshold | current status |
|---|---|---|---|
| C1 | Analytic solution agreement | relative RMSE <= 1% vs 1D Gaussian; simple-shape mean error <= 2% at 1 mm, shrinking with refinement | **pass** (0.11% RMSE; slab/cylinder/sphere +0.45%/+0.84%/+1.21% at 1 mm, Fo=0.05; monotone convergence to +0.02-0.11% at 0.125 mm) |
| C2 | Mass conservation (no clearance) | relative drift <= 1e-6 over 48 h | **pass** (<1e-6) |
| C3 | Grid convergence of headline outputs | deep-grey/cortex ratio and regional peaks change <= 10% between 4 mm and 2 mm (then 2 mm vs 1 mm offline) | not yet measured; 4 mm shell-mixing artifact known (cortex starts at 0.154) |
| C4 | Runtime budget | interactive scenario (48 h) completes <= 10 s in browser at shipping resolution | not yet measured at 2 mm; 4 mm validation runs offline in seconds-minutes |

## D. Transport model: validation (is the physiology right?)

The honest current position: qualitative pattern reproduced, quantitative
timing wrong by 6-24x under transplanted mouse parameters + instant CSF
loading. The thresholds below define what "calibrated" would mean; until
they pass, all transport output is labelled illustrative/modelled.

| # | metric | pass threshold | current status |
|---|---|---|---|
| D1 | Centripetal ordering | cortex peaks before white matter/deep grey/hippocampus; deep structures still rising at 24 h in no-clearance effective-transport run | **pass** (cortex peak 2 h; deep grey/cortex 0.88 at 24 h) |
| D2 | Diffusion-only insufficiency | deep grey/cortex at 24 h <= 0.4 with Dapp only, vs >= 0.7 with effective transport | **pass** (0.24 vs 0.88), consistent with Ray et al. / Vinje et al. conclusions |
| D3 | Human peak timing | modelled parenchymal peak within a factor of 2 of the ~24 h human gadobutrol peak (i.e. 12-48 h), with realistic CSF input function | **fail** (peaks 1-4 h under current assumptions); next step is joint Deff/clearance fit with a 6-9 h CSF input peak |
| D4 | Human regional curves | RMSE of normalised regional time courses vs published human data <= 0.15 (concentration units of the validation setup), reported per region | not yet computable (needs D3 calibration + digitised human curves) |
| D5 | Sleep/awake direction and persistence | residual ratio (deprivation/sleep) > 1 at 24 h *and* still > 1.1 at 48 h after recovery sleep, matching Eide et al. 2021 no-catch-up finding | **partial**: 1.51 at 24 h (pass), 1.02 at 48 h (fail; linear first-order clearance catches up, human data do not) |
| D6 | Parameter honesty | every shipped parameter labelled measured / fitted / assumed, with source; fitted values reported with uncertainty | partial: sources documented in validation; no fitted human parameters yet, so nothing to report uncertainty on |
| D7 | Sensitivity reporting | headline conclusions shown stable (or flagged unstable) across plausible Deff/clearance ranges, e.g. +/- 2x | partial: influx sensitivity run exists (20x Deff cut -> 9.5x tissue-mean difference at 30 min); full sweep pending calibration |

## E. Extension gates (what must be true before building more)

1. **Smooth/tetrahedral view ships** only if B1-B5 pass at the chosen sigma with real
   extracted meshes (both extraction modes) (vertex conformity and triangle quality measured, not
   just edge conformity), and A6-style labelling ("smoothed rendering,
   block view is reference") is in the UI.
2. **Calibrated transport claims** only if D3 and D4 pass; before that,
   the lab is an intuition/scenario tool and says so.
3. **Amyloid/kinetics coupling** only on top of a D3-passing transport
   substrate; coupling kinetics to a 6-24x-too-fast transport field would
   manufacture precise-looking wrong answers.
4. **Finer-than-1 mm geometry (7T)** only with per-structure Dice/volume
   audit against the 1 mm reference (B1/B2 thresholds) and a lazy-loading
   size budget (B4); see RESOLUTION_7T.md.
5. **Educational claims** ("improves learning") only after A1-A3 are
   measured; before that, describe the explorer as designed for learning,
   not proven to cause it.

## Review cadence

Re-score this table whenever a gated feature ships or a validation run
completes; keep superseded numbers with dates rather than overwriting them,
so progress (and regressions) stay visible.
