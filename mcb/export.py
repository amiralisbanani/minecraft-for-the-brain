"""Export a BlockModel for (a) the browser viewer and (b) scientific reuse (.npz)."""
from __future__ import annotations

import colorsys
import gzip
import json
import os

import numpy as np

from .blocks import BlockModel, FACES
from .atlas import TISSUES

_HUE = {"cortex_gm": 0.58, "subcortical_gm": 0.08, "cerebellar_gm": 0.78, "wm": 0.12, "brainstem": 0.0,
        "csf": 0.5, "choroid_plexus": 0.33, "vessel": 0.99, "other": 0.0}
_SAT = {"wm": 0.18, "brainstem": 0.0, "other": 0.0, "csf": 0.35}


def _color(tissue: str, k: int) -> str:
    """Presentation-only color: tissue hue band, golden-ratio spread across regions so neighbors differ."""
    spread = {"cortex_gm": 0.34, "subcortical_gm": 0.14, "cerebellar_gm": 0.10}.get(tissue, 0.04)
    h = (_HUE[tissue] + spread * (((k * 0.61803398875) % 1.0) - 0.5)) % 1.0
    s = _SAT.get(tissue, 0.62)
    l = 0.40 + 0.20 * (((k * 0.7548776662) % 1.0))
    r, g, b = colorsys.hls_to_rgb(h, l, s)
    return "#%02x%02x%02x" % (int(r * 255), int(g * 255), int(b * 255))


def export_viewer(model: BlockModel, outdir: str) -> dict:
    os.makedirs(outdir, exist_ok=True)
    reg = np.zeros(model.shape, np.uint8)
    assert len(model.regions) < 255
    reg[tuple(model.ijk.T)] = (model.region + 1).astype(np.uint8)
    dep = np.zeros(model.shape, np.uint8)
    ok = ~np.isnan(model.depth)
    dep[tuple(model.ijk[ok].T)] = (1 + np.rint(model.depth[ok] * 253)).astype(np.uint8)  # 0 = n/a, 1..254 -> depth 0..1
    for name, arr in (("regions.u8.gz", reg), ("depth.u8.gz", dep)):
        with gzip.GzipFile(os.path.join(outdir, name), "wb", mtime=0) as f:
            f.write(np.ascontiguousarray(arr).tobytes())  # C order: x slowest, z fastest

    cent = model.regions.assign(
        cx=[0.0] * len(model.regions), cy=0.0, cz=0.0)
    for k in range(len(model.regions)):
        sel = model.region == k
        cent.loc[k, ["cx", "cy", "cz"]] = model.xyz_mm[sel].mean(0)
    regions = [dict(index=k + 1, label_id=int(r.label_id), name=r["name"], tissue=r.tissue, hemi=r.hemi,
                    n_blocks=int(r.n_blocks), volume_mm3=float(r.volume_mm3), color=_color(r.tissue, k),
                    centroid_mm=[round(float(r.cx), 1), round(float(r.cy), 1), round(float(r.cz), 1)])
               for k, r in cent.iterrows()]
    meta = dict(shape=list(model.shape), affine=model.affine.tolist(), spacing_mm=list(model.spacing_mm),
                n_blocks=model.n_blocks, faces=FACES, tissues=TISSUES, source=model.source,
                citation=model.citation, orientation="RAS+, array order [x][y][z], z fastest",
                depth_encoding="0 = not cortex; 1..254 -> relative depth 0..1")
    json.dump(regions, open(os.path.join(outdir, "regions.json"), "w"))
    json.dump(meta, open(os.path.join(outdir, "meta.json"), "w"), indent=1)
    return meta


def export_npz(model: BlockModel, path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    np.savez_compressed(path, shape=model.shape, affine=model.affine, spacing_mm=model.spacing_mm, ijk=model.ijk,
                        xyz_mm=model.xyz_mm, label_id=model.label_id, region=model.region, tissue=model.tissue,
                        hemi=model.hemi, depth=model.depth, neighbors=model.neighbors,
                        region_names=model.regions.name.to_numpy().astype(str), tissue_names=np.array(TISSUES),
                        faces=np.array(FACES))
