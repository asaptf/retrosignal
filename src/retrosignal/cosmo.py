"""Primordial spectra with a large-scale deficit, for Phase 3 (docs/phase3.md).

Shapes follow Vitenti, Peter & Valentini, PRD 100, 043506 (2019) (VPV):

    P(k) = xi(k) * As * (k / k_pivot)^(ns - 1),     xi = 1 - chi,

* ``atan`` (their Eq. 8, quantum relaxation from non-equilibrium):
      chi = sign(1 - beta) * alpha * (pi/2 - arctan[(k/kc)^lam + b]),
      b   = tan(pi/2 - |1 - beta| / alpha),
  so xi -> beta for k << kc and xi -> 1 for k >> kc. "atan1" is the
  one-parameter case lam = 1, alpha = 1, beta = 0 (only kc free).
* ``jump``: xi = beta for k < kc and 1 above. VPV implement it as the large-lam
  limit of atan; here it is a logistic step in ln k of width ``JUMP_WIDTH``,
  sampled finely enough for CAMB.

``DeficitPrimordialPk`` is a Cobaya theory component that hands this spectrum
to CAMB (``external_primordial_pk: True``).
"""

from __future__ import annotations

import numpy as np

K_PIVOT = 0.05  # 1/Mpc
JUMP_WIDTH = 0.02  # in ln k
K_MIN, K_MAX, N_K = 1e-6, 10.0, 4000


def xi_atan(k: np.ndarray, kc: float, beta: float, alpha: float = 1.0, lam: float = 1.0):
    if alpha <= 1 / np.pi:
        raise ValueError("alpha must exceed 1/pi")
    if not 0.0 <= beta < 2.0:
        raise ValueError("beta must be in [0, 2)")
    b = np.tan(np.pi / 2 - abs(1 - beta) / alpha)
    chi = np.sign(1 - beta) * alpha * (np.pi / 2 - np.arctan((k / kc) ** lam + b))
    return 1.0 - chi


def xi_jump(k: np.ndarray, kc: float, beta: float):
    step = 1.0 / (1.0 + np.exp(-np.log(k / kc) / JUMP_WIDTH))  # 0 below kc, 1 above
    return beta + (1.0 - beta) * step


def primordial_pk(k, As, ns, model="none", kc=None, beta=1.0, alpha=1.0, lam=1.0):
    base = As * (k / K_PIVOT) ** (ns - 1.0)
    if model == "none":
        return base
    if model == "jump":
        return base * xi_jump(k, kc, beta)
    if model == "atan":
        return base * xi_atan(k, kc, beta, alpha, lam)
    raise ValueError(f"unknown model {model!r}")


try:  # Cobaya is an optional dependency (the ``cosmo`` extra)
    from cobaya.theory import Theory
except ImportError:  # pragma: no cover
    Theory = object


class DeficitPrimordialPk(Theory):
    """Cobaya theory providing ``primordial_scalar_pk`` with a deficit.

    Sampled/fixed parameters: ``As``, ``ns``, ``kc_inv`` (1/kc in Mpc) and
    ``beta``. Options: ``model`` ("none", "jump", "atan"), ``alpha``, ``lam``.
    """

    params = {"As": None, "ns": None, "kc_inv": None, "beta": None}
    model: str = "jump"
    alpha: float = 1.0
    lam: float = 1.0

    def initialize(self):
        self._k = np.logspace(np.log10(K_MIN), np.log10(K_MAX), N_K)

    def calculate(self, state, want_derived=True, **p):
        pk = primordial_pk(
            self._k,
            p["As"],
            p["ns"],
            self.model,
            kc=1.0 / p["kc_inv"],
            beta=p["beta"],
            alpha=self.alpha,
            lam=self.lam,
        )
        state["primordial_scalar_pk"] = {
            "kmin": K_MIN,
            "kmax": K_MAX,
            "Pk": pk,
            "log_regular": True,
        }

    def get_primordial_scalar_pk(self):
        return self.current_state["primordial_scalar_pk"]
