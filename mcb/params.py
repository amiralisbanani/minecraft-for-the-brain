"""Per-block parameters with enforced provenance.

Rule of the project: a parameter value may only enter the model together with a citable source.
`load_parameter_table` raises if any filled-in value has an empty `source`. Nothing here ships with default
numbers; parameters/template.csv is a blank form listing what the model can use.

Lookup precedence per block:  region (label name)  >  tissue class  >  default.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .atlas import TISSUES
from .blocks import BlockModel

COLUMNS = ["parameter", "scope_type", "scope", "value", "unit", "source", "notes"]
SCOPE_TYPES = ("default", "tissue", "region")

# Quantities the model is designed to carry. Values must come from literature/data, with a source.
KNOWN_PARAMETERS = {
    "synapse_density": "synapses per unit tissue volume (regional/tissue; e.g. from EM / array tomography literature)",
    "perfusion_cbf": "cerebral blood flow (e.g. from ASL MRI maps or literature)",
    "diffusion_coeff": "effective diffusion coefficient of the solute being modeled in tissue",
    "clearance_rate": "first-order clearance rate of the solute being modeled",
    "production_rate_per_synapse": "solute production per synapse per unit time (model-specific, e.g. EE model)",
}


def write_template(path: str) -> None:
    rows = [dict(parameter=p, scope_type="tissue", scope=t, value="", unit="", source="", notes=desc)
            for p, desc in KNOWN_PARAMETERS.items() for t in TISSUES]
    pd.DataFrame(rows, columns=COLUMNS).to_csv(path, index=False)


class ParameterSet:
    def __init__(self, table: pd.DataFrame):
        t = table.copy()
        for c in COLUMNS:
            if c not in t:
                t[c] = ""
        t = t[COLUMNS]
        filled = t["value"].astype(str).str.strip() != ""
        nosrc = filled & (t["source"].astype(str).str.strip() == "")
        if nosrc.any():
            bad = t[nosrc][["parameter", "scope_type", "scope"]].to_dict("records")
            raise ValueError(f"Parameter values without a source are not allowed: {bad}")
        badscope = ~t["scope_type"].isin(SCOPE_TYPES)
        if badscope.any():
            raise ValueError(f"scope_type must be one of {SCOPE_TYPES}")
        t = t[filled].copy()
        t["value"] = t["value"].astype(float)
        self.table = t.reset_index(drop=True)

    def names(self):
        return sorted(self.table.parameter.unique())

    def per_block(self, name: str, model: BlockModel) -> np.ndarray:
        """(N,) float32 array; NaN where the parameter has no value for that block."""
        sub = self.table[self.table.parameter == name]
        out = np.full(model.n_blocks, np.nan, np.float32)
        d = sub[sub.scope_type == "default"]
        if len(d):
            out[:] = d.value.iloc[-1]
        tis_names = model.tissue_name()
        for _, r in sub[sub.scope_type == "tissue"].iterrows():
            out[tis_names == r.scope] = r.value
        reg_names = model.regions.name.to_numpy()
        for _, r in sub[sub.scope_type == "region"].iterrows():
            hit = np.where(reg_names == r.scope)[0]
            if len(hit) == 0:
                raise KeyError(f"unknown region '{r.scope}' for parameter {name}")
            out[model.region == hit[0]] = r.value
        return out


def load_parameter_table(path: str) -> ParameterSet:
    return ParameterSet(pd.read_csv(path, dtype=str, keep_default_na=False))
