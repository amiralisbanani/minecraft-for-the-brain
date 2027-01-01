# SILK amyloid-beta model: interface notes for a voxel CSF / solute-transport lab

Source: the public archive of code used in the published amyloid-beta
stable-isotope labeling kinetics (SILK) model (*Communications Biology*, 2022).
The model code is `SILK_ODE_01142/SILKjulia_011421_Qleak0_MM1_archive121221.jl`
(MIT-licensed, 2021). This document summarises the
published model's parameters and compartment structure, and how they could be
coupled to a spatially resolved (voxel) CSF/solute-transport simulation. It is a
reading of the public code, not a refit: no subject data were used and no
parameter values were re-estimated.

Units are not declared in the code. They are inferred here from the code's own
labels: time is in hours (`timespan = 48`, plot axes "Time (h)"), volumes in mL
(plot axis "lumbar volume (mL)"), so flows are mL/h and first-order rate
constants are 1/h. Concentrations are in whatever units the input amyloid-beta
(Aβ) concentrations use; the code only ever compares labelled fractions and
normalised concentrations, so it is insensitive to that choice.

## 1. Parameter table

Two different things must not be conflated:

- **Initial estimates** (README): the common starting values from which
  subject-specific fits were obtained. These are starting points for
  optimisation, not fitted physiological values.
- **Archive code settings** (bottom of the Julia file and `setparams`): the
  fixed scenario values in the archived run.

| Parameter | Value in archive / initial estimate | Units (inferred) | Meaning in the code |
|---|---|---|---|
| `QCSF` | 25 initial; fitted per subject, bounds 10–80 | mL/h | CSF production / through-flow. Fresh CSF at concentration `c_vent = 0` enters the cisterna magna + ventricles compartment at this rate, and total outflow is partitioned to match it (see `set_flows`). |
| `Qglym` | = `QCSF` in the archived code (`setparams`, `subject_optimization`) | mL/h | Glymphatic exchange flow between brain interstitial fluid (ISF) and cranial CSF. Enters as `Qglym/Vbr * (c_cranial − c_brain)` in the brain equation and the mirror term in cranial CSF. |
| `Qosc`, `Qosc2` | 10 initial; `Qosc` fitted, bounds 2–100; `Qosc2 = Qosc` | mL/h | Oscillatory (tidal) mixing exchange, modelled as a symmetric exchange flow: `Qosc` between cisterna magna/ventricles and the spinal compartments, `Qosc2` between cranial CSF and cisterna magna/ventricles. It moves solute down concentration differences without net volume flow. |
| `QSN` | `0.1 * QCSF` (hard-coded in `setparams`) | mL/h | A prescribed fraction of CSF outflow routed through the spinal compartments (full rate into spinal segment 1, 2/3 into segment 2, 1/3 into segment 3). The code does not expand the abbreviation. |
| `fSN` | 0.2, then 0.1 (README only) | dimensionless | Historical name for the `QSN/QCSF` fraction during the two-stage estimation described in the README. It is **not a variable in the archived code**; the archived fraction is fixed at 0.1. |
| `Qleak` | 0.0 (set at the bottom of the archived file; also in the filename `..._Qleak0_...`) | mL/h | Prescribed leak outflow. Outside the hourly sampling draw it sets the lumbar outflow `QLP = Qleak` (capped at `QCSF − QSN`), with the remainder leaving via the cranial route: `Qcranial = QCSF − QSN − QLP`. The README flags `Qleak` (with `VSP` and `fVCSF`) as an important parameter to adjust when fitting concentration data. |
| `QLP` | derived in `set_flows` | mL/h | Lumbar outflow: equal to `Qleak` between samples, and equal to the sampling draw rate during the hourly CSF withdrawal. |
| `Qcranial` | derived in `set_flows` | mL/h | Cranial outflow from cisterna magna/ventricles to cranial CSF, closing the flow balance `Qcranial + QSN + QLP = QCSF`. |
| `VSP` | 80.0 (bottom of file) | mL | Total spinal CSF volume. Split into three serial segments `VSP1 : VSP2 : VSP3 = 26.197 : 28.707 : 42.43` (normalised by 97.33), i.e. about 21.5, 23.6 and 34.9 mL at `VSP = 80`, each also scaled by `fVCSF`. Segment 3 is the lumbar compartment whose volume changes during sampling. |
| `fVCSF` | 1.0 (bottom of file) | dimensionless | Scale factor applied to the cranial CSF volume estimate and to the spinal segment volumes. A sensitivity/scenario knob for CSF volume uncertainty, not a fitted parameter in the archive. |
| `VCSF`, `VCSF_cr`, `VCSF_CM` | subject-specific | mL | Cranial CSF volume estimated from a subject's brain thickness, `VCSF = (−1227.5 * Brain_thickness + 1229.5) / 2.33`, then scaled by `fVCSF` and split: cranial CSF `VCSF_cr = 0.838 * VCSF`; cisterna magna + ventricles `VCSF_CM = 0.162 * VCSF + TotalCSF`, where `TotalCSF` is the subject's ventricular CSF volume (`Vent_CSF`) despite the name. |
| `Vbr` | subject-specific (`V_ISF`) | mL | Brain interstitial fluid volume; the well-mixed "brain" compartment volume. |
| `kBPD38`, `kBPD40`, `kBPD42` | 0.25 each initial; fitted per subject, bounds 0.001–2 | 1/h | First-order loss rate of Aβ38, Aβ40 and Aβ42 respectively from the brain ISF compartment (`−kBPD * c_brain`), in addition to glymphatic exchange. The code does not expand the abbreviation. |
| `SF38`, `SF40`, `SF42` | 0.95, 0.90, 0.85 initial; fitted, bounds 0.5–1.5 | dimensionless | Scale factors applied only to the *observed* labelled fraction: predicted molar fraction labelled (MFL) is `SF * c_labelled / (c_unlabelled + c_labelled)` in the lumbar compartment. They do not affect the dynamics. |
| `kex42` | 0.0001 initial; fitted, bounds 0–1 | 1/h | Exchange rate of brain Aβ42 into a separate sequestered pool (`ex42` states), returned at fixed rate `kret = 0.1` /h. Only Aβ42 has this pool. |
| `kret` | 0.1 (fixed in `setparams`) | 1/h | Return rate from the `ex42` pool to brain ISF. |
| `VLP` | 6.0 (fixed in `setparams`) | mL | Volume withdrawn at each hourly lumbar sampling draw, taken over `CSFdrawtime = 0.1` h in `set_flows`. |
| `c_vent` | 0 (fixed) | concentration | Aβ concentration of newly produced CSF entering the ventricles/cisterna magna. |
| `Km`, `Vm` | fixed vectors in `subject_optimization` | concentration, concentration/h (scaled) | Michaelis–Menten constants for the APP-processing cascade (APP → C99/C83 → Aβ) that produces Aβ38/40/42 in the brain compartment. |
| `kgamma38/40/42`, `kf` | solved in `set_kf` | — | γ-secretase production rates for each isoform and the APP supply rate, solved (with steady-state APP/C99/C83/brain/cranial concentrations) so the model starts at steady state matching the subject's measured CSF Aβ concentrations. `kgamma40` is fixed at 609798 in the code's internal scaling; the others are solved relative to it. |

Fitted per subject (the optimisation vector `a`, with the bounds above):
`kBPD38, kBPD40, kBPD42, Qosc, SF38, SF40, SF42, QCSF, kex42`.
Everything else is fixed, derived, or a scenario setting. The README notes the
subject-specific initial estimates in `inital_param_estimate.mat` are themselves
fully optimised values from an earlier two-stage procedure; those per-subject
numbers are not reproduced here.

### Verification of the commonly quoted initial estimates

Against the README and code, the initial-estimate list checks out with two
qualifications:

- `QCSF = 25`, `kBPD38 = kBPD40 = kBPD42 = 0.25` (the README has a typo,
  `kBBPD42`), `Qosc = 10`, `Qosc2 = Qosc`, `VSP = 80`, `SF38 = 0.95`,
  `SF40 = 0.9`, `SF42 = 0.85`, `kex42 = 0.0001`, `fVCSF = 1.0`: all confirmed
  verbatim in the README, and `VSP`/`fVCSF` also at the bottom of the code.
- `Qglym = Qosc` and `fSN = 0.2` describe only the **first stage** of the
  README's estimation procedure. The second stage used `QSN = 0.1 * QCSF`
  (i.e. `fSN = 0.1`), and in the archived code `Qglym` is set equal to `QCSF`,
  not `Qosc`. With the initial values that is the difference between
  `Qglym = 10` and `Qglym = 25` mL/h, so which convention is in use must be
  stated explicitly in any coupled model.
- `Qleak = 0.0` in the archived run; non-zero leak is a scenario variation.

## 2. ODE compartment structure (`SILK_dydt`)

The state vector has 51 entries. Every chemical species exists in an unlabelled
and a ¹³C-leucine-labelled copy (the SILK labelling design), driven by the
measured plasma leucine labelled fraction `f(t)`, linearly interpolated between
hourly values (`Leu` in `set_flows`). APP synthesis is split by `Leu` into
labelled and unlabelled APP.

Compartments, in flow order:

1. **Brain production cascade** (well-mixed, no spatial extent): APP → C99 and
   C83 via Michaelis–Menten kinetics (`Km`, `Vm`); C99 is cleaved by
   γ-secretase into Aβ38, Aβ40 and Aβ42 at rates `kgamma38/40/42`.
2. **Brain ISF** (volume `Vbr`), one pool per isoform: production from C99,
   glymphatic exchange with cranial CSF at `Qglym`, first-order loss `kBPD`,
   and for Aβ42 exchange with the sequestered `ex42` pool (`kex42`/`kret`).
3. **Cranial CSF** (volume `VCSF_cr`): receives `Qcranial` from the cisterna
   magna/ventricles, exchanges with brain ISF at `Qglym` and with cisterna
   magna/ventricles at `Qosc2`.
4. **Cisterna magna + ventricles** (volume `VCSF_CM`): receives fresh CSF
   (`QCSF` at concentration 0), exchanges with cranial CSF (`Qosc2`) and with
   spinal segment 1 (`Qosc`), and supplies the outflows `Qcranial`, `QSN`,
   `QLP`.
5. **Spinal CSF, three serial segments** (`VSP1`, `VSP2`, `VSP3`): tidal mixing
   between neighbours at `Qosc`, net through-flow from `QLP` plus the routed
   `QSN` fractions. Segment 3 is the lumbar sampling compartment; its volume
   is itself a state (`y[45]`) because the hourly 6 mL draw over 0.1 h
   temporarily depletes it, after which it refills (`Qrefill`) and relaxes back
   to `VSP3` exponentially. Segment-3 amounts and concentrations are carried as
   separate states to handle the changing volume.

Schematically, per isoform:

```
APP ──► C99 ──γ-secretase──► brain ISF ──Qglym──► cranial CSF
                                │  ▲                  │  ▲ Qosc2
                           kBPD ▼  │ kex42/kret (42)  ▼  │
                              loss ex42 pool     cisterna magna + ventricles
                                                     ▲ QCSF (fresh, c=0)
                                                     │ Qosc / QSN / QLP
                                              spinal 1 ─► spinal 2 ─► spinal 3 (lumbar sample)
```

`glymphmodel` is the optimisation loss (sum of squared residuals of predicted
vs measured labelled fractions for the three isoforms); `run_ode_solver` builds
initial conditions from the steady-state solve in `set_kf`, integrates
`SILK_dydt` over 48 h with `Rosenbrock23` (max step 0.01 h, or 0.001 h for
final results), and computes predicted MFL curves `SF * labelled/(total)` in
the lumbar compartment plus the normalised Aβ40 concentration. `setparams`
maps the fitted vector and scenario settings to derived volumes and flows;
`set_flows` computes the time-dependent flow partition and leucine input,
including the hourly sampling draw.

Dormant code worth knowing about: a time-windowed second leak
(`leak_region`, `GT1 = 22`, `LT1 = 32`, `Qleak2`) exists in `set_flows` but is
switched off in the archive (`leak_region = 0`, `Qleak2 = 0`; the local
`Leak2 = 5` is unused).

## 3. Coupling to a voxel CSF / solute-transport lab

The lumped model and a voxel transport solver describe the same system at
different resolutions. A clean coupling replaces the two well-mixed cranial
pools (brain ISF and cranial CSF) with the spatial grid, and keeps the
remaining compartments as lumped reservoirs exchanging with the grid through
the same named flows. Concretely:

- **Brain ISF → tissue voxels.** Aβ production (APP cascade) becomes a per-voxel
  source term, scaled so the whole-brain total matches the lumped production at
  steady state; `kBPD38/40/42` become local first-order sinks in tissue voxels;
  the Aβ42 `ex42` pool can be a per-voxel sequestered state with the same
  `kex42`/`kret` rates. Labelled and unlabelled copies of each isoform are
  separate transported species (six Aβ fields, plus optionally APP/C99/C83 if
  the production cascade itself is spatialised; otherwise production can be
  imposed as a labelled-fraction-weighted source using `Leu(t)`).
- **Cranial CSF → subarachnoid/ventricular voxels.** Transport within CSF voxels
  (diffusion/dispersion/advection as in the solute lab) replaces the well-mixed
  cranial pool and the `Qosc2` mixing term. `QCSF` enters as fresh CSF
  (concentration 0) at ventricular source voxels; total outflow must still sum
  to `QCSF`, partitioned among cranial, `QSN` and `QLP`/`Qleak` routes.
- **Glymphatic exchange `Qglym`.** In the lumped model this is a single
  exchange flow between ISF and cranial CSF. On the grid it should be
  distributed over tissue–CSF interface faces (or perivascular voxels) so that
  the *total* exchange conductance equals `Qglym`: flux across each interface
  face proportional to its share of interface area, of the form
  `q_face * (c_CSF − c_tissue)`. Preserving the total matters more than the
  distribution rule, and the chosen rule should be documented, since the lumped
  model contains no information about spatial distribution. Note the
  `Qglym = QCSF` (archive) vs `Qglym = Qosc` (first-stage estimate) ambiguity
  above; expose it as an explicit setting.
- **Cisterna magna/ventricles and spinal segments → lumped reservoirs.** These
  have no counterpart in a brain-only voxel grid, so keep them as ODE
  compartments exactly as in `SILK_dydt`: `Qosc` tidal exchange with the grid's
  cranial CSF (applied as a symmetric exchange with a designated boundary
  region, e.g. foramen-magnum / basal cistern voxels), `QSN` and `QLP` routed
  flows, hourly 6 mL lumbar draw with the segment-3 volume state. This keeps
  the model's actual observable — lumbar labelled fraction over 48 h —
  computable from the coupled system, which is what makes validation against
  SILK-style data possible.
- **`VSP` and `fVCSF` as scenario knobs.** `VSP` sets the spinal reservoir
  volume (split 26.197 : 28.707 : 42.43). `fVCSF` scales CSF volumes; on the
  grid the equivalent is scaling the CSF shell/reservoir volumes, not the
  anatomy. Both were flagged in the README as strongly affecting the
  concentration time course, so sensitivity runs over them (and `Qleak`) are
  the natural first experiments.
- **`SF38/40/42` stay in the observation model.** They scale predicted labelled
  fraction only; apply them when comparing simulated lumbar MFL to data, never
  inside the dynamics.
- **Steady-state initialisation.** Reuse the `set_kf` idea: solve for production
  rates and initial concentrations so the coupled system starts at steady state
  with prescribed CSF Aβ38/40/42 concentrations, rather than inventing initial
  fields. On the grid this means uniform initial tissue/CSF concentrations per
  isoform (the lumped `c_brain` and `ccr` values) unless a spatial gradient is
  deliberately imposed and labelled as such.
- **Time stepping.** The hourly draw is a near-discontinuity (6 mL over 0.1 h)
  that restricted the lumped solver's step size; a coupled solver needs the
  same care (small steps or event handling around each draw, and the refill
  relaxation afterwards).

A sensible validation sequence: (1) reproduce the lumped model exactly with the
grid collapsed to two pools (regression test against `SILK_dydt` output);
(2) enable spatial transport with totals (`QCSF`, `Qglym`, `Qosc`, production,
`kBPD` sinks) preserved, and check the lumbar MFL curve changes only through
spatial effects; (3) sensitivity sweeps over `Qleak`, `VSP`, `fVCSF`, which the
README identifies as the dominant influences on the concentration time course.

## 4. Caveats

- **Initial estimates are not fitted values.** The quoted numbers
  (`QCSF = 25`, `kBPD = 0.25`, …) are optimisation starting points. Subject-level
  fitted values live in `inital_param_estimate.mat` and the published paper;
  using the starting values as physiology would be a misreading.
- **Units are inferred**, not stated in the code (hours, mL, mL/h, 1/h). The
  inference is strongly constrained by the labels and magnitudes (e.g.
  `QCSF = 25` mL/h ≈ 0.42 mL/min), but any reuse should state it.
- **`Qglym` convention differs between README stages and archive code**
  (`= Qosc` vs `= QCSF`), and `fSN` exists only in the README narrative. State
  which convention a coupled run uses.
- **Abbreviations `kBPD` and `QSN` are not expanded in the code.** Their roles
  above are described from how they enter the equations, not from a definition.
- **The archive is a fitting code, not a simulator package.** It expects
  subject data files (`LOAD_YNC_FACS_<subject>_20211210.mat`, not in the repo),
  uses Windows-style paths, and writes CSVs next to the source. The README
  itself notes numerical sensitivity around the hourly withdrawal and suggests
  a modernised loss-function/AD formulation. Treat it as a reference
  implementation of the equations.
- **Well-mixed assumptions do not transfer automatically.** Parameters fitted
  under lumped compartments (especially `Qosc`, `Qglym`, `kBPD`) absorb spatial
  effects; a spatial model that preserves their totals is a modelling choice,
  not an identity, and refitting against labelled-fraction data would be needed
  for quantitative claims.
- **Scope.** This is a research/education model of Aβ kinetics. Nothing here is
  a clinical measurement or a patient-specific prediction.
