"""No-signalling test on an entangled pair, with an explicit crosstalk model.

Alice and Bob share |Phi+> = (|00> + |11>)/sqrt(2). Alice chooses a setting
``a`` (0: measure Z, 1: measure X). Bob always measures Z. Quantum mechanics
predicts that Bob's marginal ``P(b = 1 | a)`` does not depend on ``a``: this
is the no-signalling theorem, and it holds for *any* local operation Alice
performs, because her operation cannot change Bob's reduced density matrix.

On real hardware Alice's and Bob's qubits share a chip. Control pulses for
Alice's setting can leak into Bob's qubit (heating, leakage, readout-line
crosstalk), producing a setting-dependent marginal that *looks* like a
signal. We model two such mechanisms:

* ``gamma``: amplitude damping of strength ``gamma`` on Bob's qubit,
  applied only when ``a = 1`` (Alice's extra basis-change pulse heats or
  relaxes the neighbour);
* ``flip``: a symmetric classical readout-flip probability on Bob that
  depends on Alice's setting, ``flip = (f0, f1)``. Note that a symmetric flip
  is invisible while Bob's true marginal is exactly 1/2; it only shows up in
  combination with a mechanism that first moves the marginal (such as
  ``gamma``). A null result therefore does not certify the readout chain.

Both are artefacts, not physics. A test is only meaningful if it can detect
them when they are injected and attribute them correctly.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from scipy import stats

from .linalg import I2, KET0, KET1, P0, P1, H, density, trace_out_first

PHI_PLUS = (np.kron(KET0, KET0) + np.kron(KET1, KET1)) / np.sqrt(2)


def alice_measurement_kraus(setting: int) -> list[np.ndarray]:
    """Kraus operators of Alice's non-selective measurement in Z or X."""
    basis = I2 if setting == 0 else H
    return [basis @ P0 @ basis.conj().T, basis @ P1 @ basis.conj().T]


def bob_reduced_state(kraus_on_alice: list[np.ndarray]) -> np.ndarray:
    """Bob's state after Alice applies an arbitrary channel to her qubit."""
    rho = density(PHI_PLUS)
    out = np.zeros_like(rho)
    for k in kraus_on_alice:
        kk = np.kron(k, I2)
        out += kk @ rho @ kk.conj().T
    return trace_out_first(out, (2, 2))


def amplitude_damping(rho: np.ndarray, gamma: float) -> np.ndarray:
    k0 = np.array([[1, 0], [0, np.sqrt(1 - gamma)]], dtype=complex)
    k1 = np.array([[0, np.sqrt(gamma)], [0, 0]], dtype=complex)
    return k0 @ rho @ k0.conj().T + k1 @ rho @ k1.conj().T


def bob_p1(setting: int, gamma: float = 0.0, flip: tuple[float, float] = (0.0, 0.0)) -> float:
    """Exact ``P(b = 1 | a = setting)`` including the crosstalk model."""
    rho_b = bob_reduced_state(alice_measurement_kraus(setting))
    if setting == 1 and gamma > 0:
        rho_b = amplitude_damping(rho_b, gamma)
    p1 = float(np.real(rho_b[1, 1]))
    f = flip[setting]
    return p1 * (1 - f) + (1 - p1) * f


@dataclass(frozen=True)
class Counts:
    n0: int
    k0: int
    n1: int
    k1: int
    """``n_a`` runs with setting ``a``; ``k_a`` of them gave ``b = 1``."""


def sample(
    n_per_setting: int,
    rng: np.random.Generator,
    gamma: float = 0.0,
    flip: tuple[float, float] = (0.0, 0.0),
) -> Counts:
    p0 = bob_p1(0, gamma, flip)
    p1 = bob_p1(1, gamma, flip)
    return Counts(
        n_per_setting,
        int(rng.binomial(n_per_setting, p0)),
        n_per_setting,
        int(rng.binomial(n_per_setting, p1)),
    )


def signalling_z(c: Counts) -> float:
    """Two-proportion z statistic for ``P(b=1|a=1) - P(b=1|a=0)``."""
    p0, p1 = c.k0 / c.n0, c.k1 / c.n1
    pooled = (c.k0 + c.k1) / (c.n0 + c.n1)
    se = np.sqrt(pooled * (1 - pooled) * (1 / c.n0 + 1 / c.n1))
    return float((p1 - p0) / se) if se > 0 else 0.0


def two_sided_p(z: float) -> float:
    return float(2 * stats.norm.sf(abs(z)))


def runs_to_detect(delta: float, z: float = 5.0, p: float = 0.5) -> float:
    """Runs per setting for an expected z of ``z`` at marginal shift ``delta``."""
    return 2 * p * (1 - p) * (z / delta) ** 2
