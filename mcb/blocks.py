"""BlockModel: every labeled MRI voxel is one block; blocks connect to their 6 face neighbors."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy import ndimage as ndi

from .atlas import Atlas, HEMIS, TISSUES, classify_label

# Neighbor order in BlockModel.neighbors columns. Volume is in canonical RAS+ orientation:
# axis 0 = x (left -> right), axis 1 = y (posterior -> anterior), axis 2 = z (inferior -> superior).
FACES = ["-x(L)", "+x(R)", "-y(P)", "+y(A)", "-z(I)", "+z(S)"]
_OFFSETS = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]


@dataclass
class BlockModel:
    shape: tuple
    affine: np.ndarray          # voxel -> mm
    spacing_mm: tuple           # voxel edge lengths (mm)
    ijk: np.ndarray             # (N,3) int16 voxel indices
    xyz_mm: np.ndarray          # (N,3) float32 block centers (mm, RAS+)
    label_id: np.ndarray        # (N,) int32 FreeSurfer label id
    region: np.ndarray          # (N,) int16 row in `regions`
    tissue: np.ndarray          # (N,) uint8 index into TISSUES
    hemi: np.ndarray            # (N,) uint8 index into HEMIS
    depth: np.ndarray           # (N,) float32 relative cortical depth 0=WM edge .. 1=pial edge; NaN if not cortex
    neighbors: np.ndarray       # (N,6) int32 block index of each face neighbor, -1 = no neighbor (boundary)
    regions: pd.DataFrame       # one row per anatomical structure
    source: str = ""
    citation: str = ""

    # ---------- construction ----------
    @classmethod
    def from_atlas(cls, atlas: Atlas) -> "BlockModel":
        return cls.from_labels(atlas.labels, atlas.affine, atlas.names, atlas.zooms, atlas.source, atlas.citation)

    @classmethod
    def from_labels(cls, labels, affine, names, zooms=(1.0, 1.0, 1.0), source="", citation="") -> "BlockModel":
        labels = np.asarray(labels)
        mask = labels > 0
        ids = np.unique(labels[mask])
        rows = []
        for i in ids:
            nm = names.get(int(i), f"label_{int(i)}")
            t, h = classify_label(nm)
            rows.append(dict(label_id=int(i), name=nm, tissue=t, hemi=h))
        regions = pd.DataFrame(rows)
        lut_region = np.full(int(labels.max()) + 1, -1, np.int16)
        lut_region[regions.label_id.to_numpy()] = np.arange(len(regions), dtype=np.int16)

        # block index volume (C order over the mask)
        idx = np.full(labels.shape, -1, np.int32)
        n = int(mask.sum())
        idx[mask] = np.arange(n, dtype=np.int32)
        ijk = np.argwhere(mask).astype(np.int16)           # same C order as idx[mask]
        xyz = (np.c_[ijk, np.ones(n)] @ affine.T)[:, :3].astype(np.float32)
        lab = labels[mask].astype(np.int32)
        reg = lut_region[lab]
        tissue = np.array([TISSUES.index(t) for t in regions.tissue], np.uint8)[reg]
        hemi = np.array([HEMIS.index(h) for h in regions.hemi], np.uint8)[reg]

        # 6-face neighbors via shifted index volume (pad so the boundary yields -1)
        pad = np.pad(idx, 1, constant_values=-1)
        X, Y, Z = labels.shape
        nb = np.empty((n, 6), np.int32)
        for k, (dx, dy, dz) in enumerate(_OFFSETS):
            nb[:, k] = pad[1 + dx:1 + dx + X, 1 + dy:1 + dy + Y, 1 + dz:1 + dz + Z][mask]

        depth = _cortical_depth(labels, names, mask, ijk, zooms)
        regions["n_blocks"] = np.bincount(reg, minlength=len(regions))
        regions["volume_mm3"] = regions.n_blocks * float(np.prod(zooms))
        return cls(labels.shape, np.asarray(affine, float), tuple(zooms), ijk, xyz, lab, reg, tissue, hemi,
                   depth, nb, regions, source, citation)

    # ---------- views ----------
    @property
    def n_blocks(self) -> int:
        return len(self.label_id)

    @property
    def block_volume_mm3(self) -> float:
        return float(np.prod(self.spacing_mm))

    def tissue_name(self) -> np.ndarray:
        return np.array(TISSUES)[self.tissue]

    def adjacency(self) -> sp.csr_matrix:
        """Symmetric 0/1 adjacency (each block to its <=6 face neighbors)."""
        n = self.n_blocks
        rows = np.repeat(np.arange(n, dtype=np.int32), 6)
        cols = self.neighbors.ravel()
        keep = cols >= 0
        return sp.csr_matrix((np.ones(keep.sum(), np.float32), (rows[keep], cols[keep])), shape=(n, n))

    def block_at_mm(self, xyz) -> int:
        """Index of the block containing a world coordinate (mm), or -1."""
        v = np.rint(np.linalg.inv(self.affine) @ np.r_[np.asarray(xyz, float), 1])[:3].astype(int)
        if (v < 0).any() or (v >= np.array(self.shape)).any():
            return -1
        hit = np.where((self.ijk == v).all(1))[0]
        return int(hit[0]) if len(hit) else -1

    def summary(self) -> pd.DataFrame:
        t = pd.DataFrame({"tissue": self.tissue_name()}).groupby("tissue").size().rename("n_blocks").to_frame()
        t["volume_mL"] = t.n_blocks * self.block_volume_mm3 / 1000.0
        return t


def _cortical_depth(labels, names, mask, ijk, zooms):
    """Relative depth inside cortical ribbon from the two distance fields (WM edge, CSF/outside edge).

    depth = d_wm / (d_wm + d_pial): 0 at the gray/white boundary, 1 at the pial side. At 1 mm voxels the cortex
    is only ~2-4 blocks thick, so this is a coarse 'inner vs outer' coordinate, NOT cortical layers (see docs/SCOPE.md).
    """
    tis = {i: classify_label(nm)[0] for i, nm in names.items()}
    cortex_ids = [i for i, t in tis.items() if t == "cortex_gm"]
    wm_ids = [i for i, t in tis.items() if t == "wm"]
    is_ctx = np.isin(labels, cortex_ids)
    is_wm = np.isin(labels, wm_ids)
    d_wm = ndi.distance_transform_edt(~is_wm, sampling=zooms)
    non_paren = [i for i, t in tis.items() if t in ("csf", "choroid_plexus")]
    parenchyma = mask & ~np.isin(labels, non_paren)
    d_pial = ndi.distance_transform_edt(parenchyma, sampling=zooms)   # distance to nearest background/CSF block
    out = np.full(len(ijk), np.nan, np.float32)
    sel = is_ctx[tuple(ijk.T)]
    a = d_wm[tuple(ijk[sel].T)]
    b = d_pial[tuple(ijk[sel].T)]
    out[sel] = a / (a + b)
    return out
