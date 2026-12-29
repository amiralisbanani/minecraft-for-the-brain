"""Numerical demo of block-graph transport on the real 1.4M-block brain.

The coefficients below are dimensionless demonstration values that exercise the solver; they are not
physiological. For quantitative work, fill parameters/template.csv with cited values and use
ParameterSet.per_block().
"""
import time
import numpy as np
from mcb import BlockModel, load_demo_atlas
from mcb.diffusion import SplitSimulator

m = BlockModel.from_atlas(load_demo_atlas())
D = np.where(m.tissue_name() == "wm", 1.0, 0.5)          # dimensionless demonstration value
src = m.block_at_mm([-25, -20, -15])                      # a block near the left hippocampus
print("source block:", m.regions.name[m.region[src]])
c0 = np.zeros(m.n_blocks); c0[src] = 1.0
t = time.time()
c = SplitSimulator(m, D).run(c0, dt=2.0, steps=20)
print(f"20 implicit steps on {m.n_blocks:,} blocks: {time.time()-t:.1f}s")
print("mass conserved:", abs(c.sum() - 1.0) < 1e-6, "| max block conc:", c.max())
import pandas as pd
df = pd.DataFrame({"region": m.regions.name.to_numpy()[m.region], "c": c}).groupby("region").c.sum().sort_values(ascending=False)
print(df.head(5).round(4).to_string())
