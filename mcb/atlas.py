"""Labeled MRI volumes -> canonical (RAS) label volume + region table.

Two sources:
  * load_freesurfer_atlas(): any FreeSurfer aparc+aseg.mgz (e.g. from recon-all on an OpenNeuro / IXI /
    ADNI subject). This is the path for real per-subject and population work.
  * load_demo_atlas(): the FreeSurfer aparc+aseg of the cvs_avg35_inMNI152 average brain, as shipped inside
    the `atlasreader` PyPI package. Used for the demo and tests.
"""
from __future__ import annotations

import importlib.util
import os
import re
from dataclasses import dataclass

import nibabel as nib
import numpy as np
import pandas as pd

# tissue classes used for per-tissue parameters
TISSUES = ["cortex_gm", "subcortical_gm", "cerebellar_gm", "wm", "brainstem", "csf", "choroid_plexus", "vessel", "other"]
HEMIS = ["L", "R", "M"]  # M = midline / bilateral structure

_SUBCORT = ("thalamus", "caudate", "putamen", "pallidum", "hippocampus", "amygdala", "accumbens", "ventraldc")


def classify_label(name: str) -> tuple[str, str]:
    """Map a FreeSurfer label name to (tissue class, hemisphere). Pure string logic, no invented data."""
    n = name.lower()
    if n.startswith("ctx-lh-") or n.startswith("ctx_lh_"):
        return "cortex_gm", "L"
    if n.startswith("ctx-rh-") or n.startswith("ctx_rh_"):
        return "cortex_gm", "R"
    hemi = "L" if n.startswith("left") else "R" if n.startswith("right") else "M"
    if "white-matter" in n or n.startswith("cc_") or n == "optic-chiasm" or n == "wm-hypointensities":
        return "wm", hemi
    if "cerebellum-cortex" in n:
        return "cerebellar_gm", hemi
    if "choroid-plexus" in n:
        return "choroid_plexus", hemi
    if "vessel" in n:
        return "vessel", hemi
    if "ventricle" in n or "inf-lat-vent" in n or n == "csf":
        return "csf", hemi
    if n == "brain-stem":
        return "brainstem", "M"
    if any(k in n for k in _SUBCORT):
        return "subcortical_gm", hemi
    return "other", hemi


@dataclass
class Atlas:
    labels: np.ndarray          # int32 (X,Y,Z) FreeSurfer label ids, 0 = background
    affine: np.ndarray          # voxel -> mm (RAS+), 4x4
    names: dict[int, str]       # label id -> name
    zooms: tuple[float, float, float]
    source: str
    citation: str


def _canonical(img: nib.spatialimages.SpatialImage) -> tuple[np.ndarray, np.ndarray, tuple]:
    img = nib.as_closest_canonical(img)
    data = np.rint(np.asarray(img.dataobj)).astype(np.int32)
    return data, img.affine, tuple(float(z) for z in img.header.get_zooms()[:3])


def parse_freesurfer_lut(path: str) -> dict[int, str]:
    out = {}
    for line in open(path):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = re.split(r"\s+", line)
        if len(parts) >= 2 and parts[0].isdigit():
            out[int(parts[0])] = parts[1]
    return out


def load_freesurfer_atlas(aparc_aseg: str, lut: str | None = None) -> Atlas:
    """Load a FreeSurfer aparc+aseg(.mgz/.nii.gz). LUT defaults to $FREESURFER_HOME/FreeSurferColorLUT.txt."""
    if lut is None:
        fh = os.environ.get("FREESURFER_HOME")
        if not fh:
            raise RuntimeError("Pass lut=... or set FREESURFER_HOME so FreeSurferColorLUT.txt can be found.")
        lut = os.path.join(fh, "FreeSurferColorLUT.txt")
    data, aff, zooms = _canonical(nib.load(aparc_aseg))
    names = parse_freesurfer_lut(lut)
    return Atlas(data, aff, names, zooms, source=os.path.basename(aparc_aseg),
                 citation="Fischl et al. 2002 Neuron 33:341; Desikan et al. 2006 NeuroImage 31:968")


def load_demo_atlas() -> Atlas:
    spec = importlib.util.find_spec("atlasreader")
    if spec is None or not spec.submodule_search_locations:
        raise RuntimeError("Demo data comes from the `atlasreader` package: pip install 'minecraft-for-the-brain[demo]'")
    d = os.path.join(list(spec.submodule_search_locations)[0], "data", "atlases")
    vol = os.path.join(d, "atlas_desikan_killiany.nii.gz")
    labels = os.path.join(d, "labels_desikan_killiany.csv")
    if not (os.path.isfile(vol) and os.path.isfile(labels)):
        # atlasreader installed but its bundled data is missing (packaging
        # change, partial install): same unavailable-demo error as above,
        # so callers/tests can skip instead of hitting a raw FileNotFoundError.
        raise RuntimeError(f"Demo data files not found under {d}: "
                           "reinstall with pip install 'minecraft-for-the-brain[demo]'")
    data, aff, zooms = _canonical(nib.load(vol))
    tab = pd.read_csv(labels)
    names = {int(i): str(n) for i, n in zip(tab["index"], tab["name"])}
    return Atlas(data, aff, names, zooms,
                 source="FreeSurfer aparc+aseg of cvs_avg35_inMNI152 (via atlasreader package)",
                 citation="Fischl et al. 2002 Neuron 33:341; Desikan et al. 2006 NeuroImage 31:968")
