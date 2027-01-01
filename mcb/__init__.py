"""Braincraft (like Minecraft for the brain): a voxel-block model of the human brain from real MRI segmentations."""
from .blocks import BlockModel, FACES
from .atlas import Atlas, load_demo_atlas, load_freesurfer_atlas, classify_label

__version__ = "0.1.0"
__all__ = ["BlockModel", "FACES", "Atlas", "load_demo_atlas", "load_freesurfer_atlas", "classify_label"]
