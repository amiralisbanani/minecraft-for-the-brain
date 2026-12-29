"""Transport on the block graph + operator splitting with a user-supplied reaction model (e.g. an amyloid-beta reaction model).

Physics: finite-volume diffusion on a regular grid of cubes. Between neighboring blocks i,j the conductance is
the harmonic mean of the two blocks' diffusion coefficients divided by h^2. Domain boundary = no flux.
Time stepping: backward Euler (unconditionally stable), solved with Jacobi-preconditioned CG.
Units: D in (length units of `spacing_mm`)^2 / time-unit you choose; keep them consistent. Nothing here
sets numeric defaults for D, production or clearance.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import LinearOperator, cg

from .blocks import BlockModel


def laplacian(model: BlockModel, D) -> sp.csr_matrix:
    """Weighted graph Laplacian W such that (dC/dt)_transport = -W @ C (per unit block volume)."""
    n = model.n_blocks
    D = np.broadcast_to(np.asarray(D, np.float64), (n,))
    W = sp.csr_matrix((n, n))
    rows, cols, vals = [], [], []
    for k, h in zip(range(6), [model.spacing_mm[0]] * 2 + [model.spacing_mm[1]] * 2 + [model.spacing_mm[2]] * 2):
        j = model.neighbors[:, k]
        i = np.where(j >= 0)[0]
        j = j[i]
        di, dj = D[i], D[j]
        g = np.where(di + dj > 0, 2 * di * dj / np.where(di + dj > 0, di + dj, 1), 0.0) / h**2
        rows.append(i); cols.append(j); vals.append(-g)
    off = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(n, n))
    diag = -np.asarray(off.sum(axis=1)).ravel()
    return (off + sp.diags(diag)).tocsr()


def implicit_step(W, c, dt, production=None, clearance=None, tol=1e-10, maxiter=500):
    """One backward-Euler step of dc/dt = -W c + production - clearance*c."""
    n = len(c)
    p = np.zeros(n) if production is None else np.broadcast_to(np.asarray(production, np.float64), (n,))
    k = np.zeros(n) if clearance is None else np.broadcast_to(np.asarray(clearance, np.float64), (n,))
    A = sp.identity(n, format="csr") / dt + W + sp.diags(k)
    M = sp.diags(1.0 / A.diagonal())
    try:
        x, info = cg(A, c / dt + p, x0=c, rtol=tol, maxiter=maxiter, M=M)  # scipy >= 1.12
    except TypeError:
        x, info = cg(A, c / dt + p, x0=c, tol=tol, maxiter=maxiter, M=M)  # scipy < 1.12
    if info != 0:
        raise RuntimeError(f"CG did not converge (info={info})")
    return x


class SplitSimulator:
    """Lie splitting: transport (implicit diffusion) then reaction (user callable) each step.

    reaction(c, dt) -> c_new must be vectorized over blocks; wrap the reaction model's per-compartment kinetics there,
    with per-block parameters from ParameterSet.per_block(...).
    """

    def __init__(self, model: BlockModel, D, reaction: Callable[[np.ndarray, float], np.ndarray] | None = None):
        self.model, self.W, self.reaction = model, laplacian(model, D), reaction

    def run(self, c0, dt, steps, production=None, clearance=None):
        c = np.asarray(c0, np.float64).copy()
        for _ in range(steps):
            c = implicit_step(self.W, c, dt, production, clearance)
            if self.reaction is not None:
                c = self.reaction(c, dt)
        return c
