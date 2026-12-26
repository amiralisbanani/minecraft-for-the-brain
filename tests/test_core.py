import numpy as np
import pytest

from mcb import BlockModel, classify_label
from mcb.diffusion import SplitSimulator, laplacian, implicit_step
from mcb.maps import sample_map
from mcb.params import ParameterSet, write_template, load_parameter_table
import pandas as pd
import nibabel as nib

NAMES = {1: "Left-Cerebral-White-Matter", 2: "ctx-lh-precentral", 3: "Left-Lateral-Ventricle", 4: "Right-Hippocampus"}


def cube(n=8):
    lab = np.zeros((n, n, n), np.int32)
    lab[:, :, : n // 2] = 1
    lab[:, :, n // 2:] = 2
    lab[0, 0, 0] = 3
    lab[-1, -1, -1] = 4
    aff = np.diag([1, 1, 1, 1.0]); aff[:3, 3] = [-4, -4, -4]
    return BlockModel.from_labels(lab, aff, NAMES)


def test_classify():
    assert classify_label("ctx-lh-precentral") == ("cortex_gm", "L")
    assert classify_label("Right-Hippocampus") == ("subcortical_gm", "R")
    assert classify_label("Left-Cerebellum-Cortex") == ("cerebellar_gm", "L")
    assert classify_label("Left-Cerebellum-White-Matter") == ("wm", "L")
    assert classify_label("3rd-Ventricle") == ("csf", "M")
    assert classify_label("CC_Mid_Posterior") == ("wm", "M")


def test_neighbors_symmetric_and_geometric():
    m = cube()
    A = m.adjacency()
    assert (A != A.T).nnz == 0
    # interior block has 6 neighbors, corner has 3
    assert m.neighbors.shape == (m.n_blocks, 6)
    deg = np.asarray(A.sum(1)).ravel()
    assert deg.max() == 6 and deg.min() == 3
    # face k neighbor really is one voxel away along the right axis
    offs = np.array([(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)])
    for k in range(6):
        ok = m.neighbors[:, k] >= 0
        d = m.ijk[m.neighbors[ok, k]].astype(int) - m.ijk[ok].astype(int)
        assert (d == offs[k]).all()
    # edge count of an n^3 cube = 3 n^2 (n-1)
    assert A.nnz // 2 == 3 * 8 * 8 * 7


def test_xyz_and_lookup():
    m = cube()
    b = m.block_at_mm([-4, -4, -4])
    assert tuple(m.ijk[b]) == (0, 0, 0)
    assert m.block_at_mm([100, 0, 0]) == -1


def test_depth_only_in_cortex_and_bounded():
    m = cube(10)
    cort = m.tissue_name() == "cortex_gm"
    assert np.isnan(m.depth[~cort]).all()
    d = m.depth[cort]
    assert (d > 0).all() and (d < 1).all()


def test_params_require_source():
    t = pd.DataFrame([dict(parameter="x", scope_type="tissue", scope="wm", value="1.0", unit="u", source="", notes="")])
    with pytest.raises(ValueError):
        ParameterSet(t)


def test_params_precedence_and_blank_template(tmp_path):
    p = tmp_path / "t.csv"; write_template(str(p))
    assert len(load_parameter_table(str(p)).table) == 0   # blank form: no numbers ship with the repo
    m = cube()
    rows = [dict(parameter="x", scope_type="default", scope="", value="1", unit="u", source="TEST ONLY", notes=""),
            dict(parameter="x", scope_type="tissue", scope="wm", value="2", unit="u", source="TEST ONLY", notes=""),
            dict(parameter="x", scope_type="region", scope="Right-Hippocampus", value="3", unit="u", source="TEST ONLY", notes="")]
    v = ParameterSet(pd.DataFrame(rows)).per_block("x", m)
    names = m.regions.name.to_numpy()[m.region]
    assert (v[names == "Right-Hippocampus"] == 3).all()
    assert (v[names == "Left-Cerebral-White-Matter"] == 2).all()
    assert (v[names == "ctx-lh-precentral"] == 1).all()


def test_sample_map_recovers_linear_field():
    m = cube()
    g = np.indices((20, 20, 20)).astype(np.float32)
    aff = np.diag([1, 1, 1, 1.0]); aff[:3, 3] = [-10, -10, -10]
    field = 2 * (g[0] - 10) + 3 * (g[1] - 10) - (g[2] - 10)       # f(x,y,z) = 2x+3y-z in mm
    vals = sample_map(m, nib.Nifti1Image(field, aff))
    x, y, z = m.xyz_mm.T
    assert np.allclose(vals, 2 * x + 3 * y - z, atol=1e-3)


def test_diffusion_conserves_mass_and_equilibrates():
    m = cube()
    W = laplacian(m, 0.5)
    assert abs(W.sum(axis=0)).max() < 1e-12          # columns sum to zero -> no-flux boundary
    c0 = np.zeros(m.n_blocks); c0[m.block_at_mm([0, 0, 0])] = 1000.0
    c = SplitSimulator(m, 0.5).run(c0, dt=5.0, steps=400)
    assert abs(c.sum() - 1000.0) < 1e-6              # mass conserved
    assert np.allclose(c, 1000.0 / m.n_blocks, rtol=1e-3)   # uniform steady state


def test_diffusion_heterogeneous_and_clearance():
    m = cube()
    D = np.where(m.tissue_name() == "wm", 1.0, 0.1)
    W = laplacian(m, D)
    assert abs(W.sum(axis=0)).max() < 1e-12
    c0 = np.ones(m.n_blocks)
    c1 = implicit_step(W, c0, 1.0, clearance=0.2)
    assert np.all(c1 < c0) and np.all(c1 > 0)        # uniform field only decays from clearance
    c2 = implicit_step(W, c0, 1.0, production=0.2)
    assert np.all(c2 > c0)
