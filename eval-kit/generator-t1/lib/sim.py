"""Seeded least-squares simulation of the recovery problem (numpy only)."""
import math

import numpy as np


def basis(x, r):
    """Orthonormal real Fourier basis on the unit torus, (2r+1)^2 functions, x shape (m, 2)."""
    cols = []
    for ax in (0, 1):
        c = [np.ones(len(x))]
        for k in range(1, r + 1):
            c.append(math.sqrt(2) * np.cos(2 * math.pi * k * x[:, ax]))
            c.append(math.sqrt(2) * np.sin(2 * math.pi * k * x[:, ax]))
        cols.append(np.stack(c, 1))
    return (cols[0][:, :, None] * cols[1][:, None, :]).reshape(len(x), -1)


def mean_error(m, r, sigma, trials, seed):
    rng = np.random.default_rng([seed, m])
    K = (2 * r + 1) ** 2
    errs = []
    for _ in range(trials):
        a = rng.standard_normal(K)
        a /= np.linalg.norm(a)
        x = rng.random((m, 2))
        Phi = basis(x, r)
        y = Phi @ a + sigma * rng.standard_normal(m)
        ahat = np.linalg.lstsq(Phi, y, rcond=None)[0]
        errs.append(np.linalg.norm(ahat - a))
    return float(np.mean(errs))
