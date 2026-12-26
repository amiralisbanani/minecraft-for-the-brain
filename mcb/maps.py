"""Attach any scalar MRI-derived map (ASL CBF, T1w/T2w ratio, MWF, FA, ...) to blocks by sampling at block centers."""
from __future__ import annotations

import nibabel as nib
import numpy as np
from scipy import ndimage as ndi

from .blocks import BlockModel


def sample_map(model: BlockModel, img, order: int = 1) -> np.ndarray:
    """Sample a 3D NIfTI (path or image) at each block center. Returns (N,) float32, NaN outside the map.

    The map MUST already be in the same space as the model (e.g. MNI152 for the demo model, or the subject's
    native FreeSurfer space for per-subject models). This function does not register images.
    """
    if isinstance(img, str):
        img = nib.load(img)
    data = np.asarray(img.dataobj, dtype=np.float32)
    if data.ndim != 3:
        raise ValueError("expected a 3D map")
    vox = (np.linalg.inv(img.affine) @ np.c_[model.xyz_mm, np.ones(model.n_blocks)].T)[:3]
    vals = ndi.map_coordinates(data, vox, order=order, mode="constant", cval=np.nan)
    return vals.astype(np.float32)


def region_stats(model: BlockModel, values: np.ndarray):
    import pandas as pd
    df = pd.DataFrame({"name": model.regions.name.to_numpy()[model.region], "v": values})
    return df.groupby("name").v.agg(["mean", "std", "count"])
