# Amyloid-beta transport model: whole-brain voxel explorer interface

This document specifies what the whole-brain voxel explorer must expose so that a fine-scale amyloid-beta
mass-transport model can be extended to whole-brain scale: compartments, equations, boundary conditions,
units, numerics and file formats. It is an interface specification, not a claim about any external model's
internal equations or parameters. That model code is not part of this repository, and no external code,
parameter values or licence terms are assumed here. Public background for the fine-scale approach: two 2025
bioRxiv preprints on nanoscale mass transport in cortical tissue (doi:10.1101/2025.04.02.646802 and
doi:10.1101/2025.04.03.647052).

## 1. Scale gap and coupling strategy

Fine-scale geometry-resolved diffusion resolves nanometre geometry over micrometre volumes. This explorer
resolves 1 mm voxels over a whole brain. That is roughly five orders of magnitude in length; nobody runs a
nanoscale mesh on a whole brain. The defensible coupling is multiscale homogenization:

1. Fine-scale runs or literature supply *effective* per-tissue properties: effective diffusivity `D_eff` (or
   tortuosity), interstitial volume fraction, and hindered/enhanced transport factors, possibly by tissue class
   or region.
2. The voxel explorer solves the homogenized transport equation on the anatomical grid with those effective
   properties, plus production, aggregation, exchange and clearance terms at organ scale.
3. Optionally, a selected region can be handed to a fine-scale solver with boundary concentrations, offline,
   and the returned field displayed.

The explorer's job is therefore a correct, well-labeled anatomical finite-volume grid with material properties,
compartments, boundary surfaces and exchange interfaces: the organ-scale half of the model. Coupling kinetics
only makes sense on a transport substrate whose timing has been validated (SUCCESS_METRICS.md); coupling to a
miscalibrated transport field manufactures precise-looking wrong answers.

## 2. Organ-scale equations

For each mobile species `i` (tracer, soluble amyloid-beta classes, etc.) on the voxel grid, finite-volume form
per voxel `v`:

```
d(phi_v * c_i,v)/dt = sum_faces  A_f * [ D_eff,f * (c_i,nb - c_i,v)/dx  -  u_f * c_i,upwind ] / V_v
                      + P_i,v  -  k_clear,i,v * c_i,v  -  aggregation/exchange terms
```

- `phi`: interstitial (extracellular) volume fraction per voxel/tissue class.
- `D_eff`: scalar per voxel minimum; symmetric tensor per voxel if diffusion-imaging anisotropy is supplied.
  Face value is the harmonic mean of the two voxel values.
- `u`: interstitial/CSF velocity field; upwind advective flux, with Peclet number reported so users can see
  when advection matters.
- `P`: production (for example activity-dependent amyloid-beta release), per region or voxel, with declared
  units.
- `k_clear`: first-order clearance sink, allowed to differ by state; sleep/awake multipliers are sourced
  parameters, not hard-coded constants.
- Aggregation: at minimum a two-pool scheme per voxel, soluble `c` and deposited `a`, with mass conserved
  between pools. The interface needs per-voxel state vectors of declared length; species ladders are a
  solver-side extension.
- Compartment exchange (tissue to CSF, tissue to blood/perivascular): Robin condition on interface faces,
  `J = h * (c_tissue - c_other)`. This, not a fixed concentration, is the honest default at pial and
  ependymal surfaces.

Well-mixed compartments outside the grid (spinal CSF reservoir, plasma, cervical lymph) follow ODEs coupled by
the same interface fluxes, so grid and compartment sides exchange identical mass and the balance is checkable
to solver tolerance.

## 3. Compartments the explorer provides

Current baseline: 1 mm labeled blocks from an average-brain segmentation (about 1.42 M blocks, 112 structures,
ventricles and optic chiasm labeled), modeled subarachnoid and spinal CSF compartments, modeled spinal cord,
modeled large vessels, and a finite-difference solute-transport lab on the six-face stencil. Modeled
compartments keep their modeled label in every export.

- **Subarachnoid space:** a distinct compartment, not merged with generic partial-volume CSF. Export its
  volume, pial surface area and mean thickness per region; these set exchange magnitudes. Connectivity is
  checked: disconnected pockets silently trap solute. A dilation-derived shell must carry its approximation
  caveat into flux outputs; a data-derived probability-map shell is labeled modeled-from-data.
- **Ventricular CSF:** lateral/third/fourth ventricles as separate labels, choroid plexus tagged as the
  production site, and an explicit flow path to the subarachnoid space. Where 1 mm geometry cannot represent a
  channel (foramina, aqueduct), declared conductance links between named compartments carry the flow rate.
  Total CSF production enters as a boundary inflow with declared solute concentration, cited in the parameter
  file.
- **CSF flow:** minimum viable form is compartment-to-compartment bulk flow plus pulsatile mixing represented
  as enhanced effective diffusivity in CSF voxels, labeled as such. A supplied velocity field is a per-voxel
  vector field on the same grid with units, cardiac phase and provenance; its divergence in CSF is checked and
  reported. Outflow routes are lumped compartments with flow fractions. A silent `c = 0` sink on the outer
  shell is not used, because it manufactures clearance.
- **Spinal cord and spinal CSF:** modeled cord tissue plus surrounding spinal subarachnoid reservoir, or a
  lumped spinal compartment with declared volume and exchange flow, labeled modeled. The foramen-magnum plane
  is an explicit named interface so cranial and spinal domains couple deliberately.
- **Vessels:** modeled large vessels and territories for visualization and lumped perivascular exchange.
  Microvessels and perivascular spaces are not resolved; perivascular transport enters through effective
  properties and exchange coefficients, not drawn geometry.
- **Tissue properties per voxel:** anatomical label, tissue class, `phi`, `D_eff`, production, clearance,
  exchange class, and a provenance flag per property (`measured`, `literature`, `modeled`, `placeholder`).
  No parameter ships without a source string; placeholders are visually distinguishable.

## 4. Boundary conditions, grid, units, numerics

Support, per named surface or compartment interface: Dirichlet `c = c0(t)` (injection/infusion and
unit-gradient effective-diffusivity tests); Neumann zero-flux (default at the outer edge; never silently
Dirichlet 0); Robin exchange; inflow/outflow advective flux with declared concentration; periodic only for
unit-cell test volumes. Every run records which condition was applied where. Initial conditions: uniform,
per-compartment, per-region, or a loaded field.

- Coordinates are declared in every file (standard space, mm, voxel-centre convention, affine). Display and
  solver coordinates are the same numbers.
- Solver grid stays at 1-4 mm (aggregation allowed with volume-weighted properties) even if display resolution
  improves. A 0.5 mm solver grid is an offline option (RESOLUTION_7T.md). Subdividing labels adds no anatomy.
- Units are declared per parameter and enforced by the loader; unitless physiological parameters are rejected.
- Finite-volume six-face stencil, harmonic-mean face diffusivity, implicit or semi-implicit diffusion stepping.
  Mass-balance residual is reported every run, and analytical slab/cylinder/sphere regression tests gate solver
  changes (existing validation: about 0.5-1.2% mean-concentration error at 1 mm, shrinking with refinement).

## 5. File formats and programmatic interface

| Artifact | Format | Notes |
|---|---|---|
| Label volume | NIfTI (`.nii.gz`) + JSON label table | Integer labels; affine defines the grid; table maps ID to name, compartment, tissue class, modeled flag |
| Property fields | NIfTI float32, or chunked Zarr | Same grid/affine; provenance in JSON sidecar |
| Velocity field | NIfTI 4D or Zarr | Units and cardiac phase in sidecar; optional |
| Run configuration | TOML or JSON | Boundary conditions by named interface; parameters with units and citations; tolerances; output cadence |
| Compartment graph | JSON | Nodes (compartments, volume, ODE parameters), edges (interface area, exchange coefficient, flow) |
| Time-series output | CSV + NIfTI/Zarr snapshots | Region/compartment curves are the primary validation artifact |
| Meshes | PLY or VTU/VTK | Surface and zoom-volume geometry |
| Run manifest | JSON | Code version, config hash, parameter sources, boundary-condition summary, mass-balance residual, data version |

Programmatic surface, language-neutral: `load_grid()`, `label_table()`, `interface_areas()`,
`compartment_graph()`, `property_field(name)`, `apply_boundary_conditions(config)`, `step(dt)` / `run(config)`,
`region_means()`, `export_snapshot(t)`, `mass_balance()`. The same config file drives browser and offline runs
unchanged, so results are reproducible outside the web page.

## 6. Build order and open confirmations

Build in order: (1) labeled CSF compartments with interface areas and a compartment graph including the spinal
reservoir and declared inflow/outflow; (2) per-voxel material properties with units and provenance; (3) Robin
exchange and Neumann-default boundary conditions recorded in a run manifest; (4) interchange formats above;
(5) mass-balance and analytical-solution checks.

Before coupling to any specific external model, confirm from that model's own documentation: its licence;
species/state variables and units; active equation terms; geometry and compartment definitions; boundary
condition conventions; parameter values with units and sources, fitted vs assumed; input/output formats and
config schema; runtime requirements; and its validation cases. Until those are confirmed, defaults in this
specification are interface choices for this explorer, not statements about the external model, and no external
code or parameter values are copied.
