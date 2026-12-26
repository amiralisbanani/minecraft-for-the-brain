import importlib.util
import numpy as np
import pytest

pytestmark = pytest.mark.skipif(importlib.util.find_spec("atlasreader") is None, reason="demo data needs atlasreader")


@pytest.fixture(scope="module")
def model():
    from mcb import BlockModel, load_demo_atlas
    try:
        atlas = load_demo_atlas()
    except RuntimeError as e:
        # atlasreader present but demo data unavailable: skip, don't error.
        # When the data is there, every assertion below runs unchanged.
        pytest.skip(str(e))
    return BlockModel.from_atlas(atlas)


def test_real_brain_volumes_plausible(model):
    s = model.summary()
    total_L = s.volume_mL.sum() / 1000
    assert 1.0 < total_L < 1.8                         # adult intracranial parenchyma + ventricles
    assert s.loc["cortex_gm", "volume_mL"] > 300 and s.loc["wm", "volume_mL"] > 400


def test_orientation_left_is_negative_x(model):
    names = model.regions.name.to_numpy()
    for nm, sign in (("Left-Cerebral-White-Matter", -1), ("Right-Cerebral-White-Matter", 1),
                     ("Left-Hippocampus", -1), ("Right-Hippocampus", 1)):
        k = int(np.where(names == nm)[0][0])
        assert np.sign(model.xyz_mm[model.region == k, 0].mean()) == sign


def test_hemisphere_tags_match_geometry(model):
    L = model.hemi == 0; R = model.hemi == 1
    assert model.xyz_mm[L, 0].mean() < -10 and model.xyz_mm[R, 0].mean() > 10


def test_graph_on_real_data(model):
    A = model.adjacency()
    assert (A != A.T).nnz == 0
    deg = np.asarray(A.sum(1)).ravel()
    assert deg.max() == 6
    # one dominant connected component (the brain); tiny islands (e.g. vessels, optic chiasm slivers) are tolerated
    import scipy.sparse.csgraph as cg
    n, lab = cg.connected_components(A, directed=False)
    sizes = np.bincount(lab)
    assert sizes.max() / model.n_blocks > 0.99
