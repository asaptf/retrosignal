"""No-signalling checks on the published quantum-switch tables of Qu et al.

The data (Dryad doi:10.5061/dryad.8kprr4z24, CC0) give, for each of the 16
settings (x1, x2, y, z), the probabilities of the 16 outcomes (a1, a2, b, c)
with a photon-counting standard deviation. Raw counts are not published; we
infer the number of events per setting from SD = sqrt(p(1 - p) / N).

Bob (setting y, outcome b) is the party the Bell-like causal inequality of
van der Lugt, Barrett and Chiribella assumes to be causally separated from the
switch parties (Alice 1, Alice 2 and Charlie). Two families of constraints
follow:

* T1: P(b | x1, x2, y, z) does not depend on (x1, x2, z), for each y.
* T2: P(a1, a2, c | x1, x2, y, z) does not depend on y, for each (x1, x2, z).
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy import stats

BITS = list(itertools.product((0, 1), repeat=4))


def _key(bits) -> str:
    return "".join(str(b) for b in bits)


def load(directory: str | Path) -> tuple[np.ndarray, np.ndarray]:
    """Return P and SD as arrays indexed [x1, x2, y, z, a1, a2, b, c]."""
    directory = Path(directory)
    p = np.zeros((2,) * 8)
    sd = np.zeros((2,) * 8)
    for s in BITS:
        path = directory / f"Fig4_input_setting{_key(s)}_vs_probability.csv"
        seen = set()
        for line in path.read_text().split():
            outcome, prob, err = line.strip().split(",")
            o = tuple(int(ch) for ch in outcome)
            if len(o) != 4 or o in seen:
                raise ValueError(f"bad outcome {outcome!r} in {path.name}")
            seen.add(o)
            p[s + o] = float(prob)
            sd[s + o] = float(err)
        if len(seen) != 16:
            raise ValueError(f"{path.name}: {len(seen)} outcomes, expected 16")
    return p, sd


def infer_n(p: np.ndarray, sd: np.ndarray, lo: float = 0.02, hi: float = 0.98) -> float:
    """Events behind one setting's table: median of p(1-p)/SD^2 over usable cells."""
    p, sd = np.ravel(p), np.ravel(sd)
    ok = (p > lo) & (p < hi) & (sd > 0)
    if not ok.any():
        raise ValueError("no usable cells to infer N")
    return float(np.median(p[ok] * (1 - p[ok]) / sd[ok] ** 2))


def counts(p: np.ndarray, sd: np.ndarray, scale: float = 1.0) -> tuple[np.ndarray, np.ndarray]:
    """Inferred counts [x1,x2,y,z,a1,a2,b,c] and N per setting [x1,x2,y,z].

    Probabilities are renormalised per setting before rounding (the published
    tables sum to 1 within rounding).
    """
    n = np.zeros((2,) * 4)
    c = np.zeros_like(p)
    for s in BITS:
        n[s] = infer_n(p[s], sd[s]) * scale
        q = p[s] / p[s].sum()
        c[s] = np.rint(q * n[s])
    return c, n


@dataclass
class Test:
    name: str
    chi2: float
    dof: int
    p: float
    max_diff: float  # largest |probability difference| from the pooled value
    max_z: float  # same, in units of its binomial standard error


def homogeneity(table: np.ndarray, name: str) -> Test:
    """Pearson chi-square homogeneity test; rows are settings, columns categories."""
    table = np.asarray(table, float)
    table = table[:, table.sum(0) > 0]
    rows = table.sum(1, keepdims=True)
    pooled = table.sum(0, keepdims=True) / table.sum()
    expected = rows * pooled
    chi2 = float(((table - expected) ** 2 / expected).sum())
    dof = (table.shape[0] - 1) * (table.shape[1] - 1)
    frac = table / rows
    se = np.sqrt(pooled * (1 - pooled) / rows)
    with np.errstate(divide="ignore", invalid="ignore"):
        z = np.where(se > 0, (frac - pooled) / se, 0.0)
    i = np.unravel_index(np.argmax(np.abs(z)), z.shape)
    return Test(
        name=name,
        chi2=chi2,
        dof=dof,
        p=float(stats.chi2.sf(chi2, dof)),
        max_diff=float(np.max(np.abs(frac - pooled))),
        max_z=float(z[i]),
    )


def t1(c: np.ndarray) -> list[Test]:
    """Bob's marginal P(b | y) against the 8 settings (x1, x2, z)."""
    out = []
    for y in (0, 1):
        rows = [
            c[x1, x2, y, z].sum(axis=(0, 1, 3)) for x1, x2, z in itertools.product((0, 1), repeat=3)
        ]
        out.append(homogeneity(np.array(rows), f"T1 b | y={y}"))
    return out


def t2(c: np.ndarray) -> list[Test]:
    """Joint (a1, a2, c) at fixed (x1, x2, z), y = 0 against y = 1."""
    out = []
    for x1, x2, z in itertools.product((0, 1), repeat=3):
        rows = [c[x1, x2, y, z].sum(axis=2).ravel() for y in (0, 1)]
        out.append(homogeneity(np.array(rows), f"T2 a1a2c | x1x2z={x1}{x2}{z}"))
    return out


def vbc_terms(p: np.ndarray) -> tuple[float, float, float]:
    """The three terms of the VBC inequality (bound 7/4) from a probability table."""
    r = (0, 1)
    t1_ = np.mean(
        [
            sum(p[x1, x2, 0, z, a1, x1, 0, cc] for a1 in r for cc in r)
            for x1 in r
            for x2 in r
            for z in r
        ]
    )
    t2_ = np.mean(
        [
            sum(p[x1, x2, 0, z, x2, a2, 1, cc] for a2 in r for cc in r)
            for x1 in r
            for x2 in r
            for z in r
        ]
    )
    t3_ = np.mean(
        [
            sum(
                p[0, 0, y, z, a1, a2, b, cc]
                for a1 in r
                for a2 in r
                for b in r
                for cc in r
                if b ^ cc == y * z
            )
            for y in r
            for z in r
        ]
    )
    return float(t1_), float(t2_), float(t3_)


# --- Post-hoc (not pre-registered): distance to the no-signalling set ---------


def _flat(s, o) -> int:
    return BITS.index(s) * 16 + BITS.index(o)


def vbc_weights() -> np.ndarray:
    """Linear weights w such that w @ p.ravel() is the VBC sum (bound 7/4)."""
    r = (0, 1)
    w = np.zeros(256)
    for x1, x2, z in itertools.product(r, repeat=3):
        for a, cc in itertools.product(r, r):
            w[_flat((x1, x2, 0, z), (a, x1, 0, cc))] += 1 / 8
            w[_flat((x1, x2, 0, z), (x2, a, 1, cc))] += 1 / 8
    for y, z in itertools.product(r, r):
        for a1, a2, b, cc in itertools.product(r, repeat=4):
            if b ^ cc == y * z:
                w[_flat((0, 0, y, z), (a1, a2, b, cc))] += 1 / 4
    return w


def _ns_constraints() -> tuple[np.ndarray, np.ndarray]:
    """Normalisation plus the T1 and T2 equalities, as A p = b on p.ravel()."""
    r = (0, 1)
    rows, rhs = [], []
    for s in BITS:
        row = np.zeros(256)
        row[[_flat(s, o) for o in BITS]] = 1
        rows.append(row)
        rhs.append(1.0)
    for y, b in itertools.product(r, r):
        for x1, x2, z in list(itertools.product(r, repeat=3))[1:]:
            row = np.zeros(256)
            for a1, a2, cc in itertools.product(r, repeat=3):
                row[_flat((x1, x2, y, z), (a1, a2, b, cc))] += 1
                row[_flat((0, 0, y, 0), (a1, a2, b, cc))] -= 1
            rows.append(row)
            rhs.append(0.0)
    for x1, x2, z in itertools.product(r, repeat=3):
        for a1, a2, cc in itertools.product(r, repeat=3):
            row = np.zeros(256)
            for b in r:
                row[_flat((x1, x2, 0, z), (a1, a2, b, cc))] += 1
                row[_flat((x1, x2, 1, z), (a1, a2, b, cc))] -= 1
            rows.append(row)
            rhs.append(0.0)
    return np.array(rows), np.array(rhs)


def nearest_no_signalling(p: np.ndarray) -> tuple[float, float, np.ndarray]:
    """Smallest eps such that a no-signalling table lies within total-variation
    distance eps of p in every setting, the lowest VBC value among such tables,
    and one nearest no-signalling table (shaped like p).
    """
    from scipy.optimize import linprog

    pv = p.reshape(16, 16).ravel()
    a, b = _ns_constraints()
    nv = 513  # p' (256), |p' - p| (256), eps
    a_eq = np.hstack([a, np.zeros((len(a), 257))])
    a_ub, b_ub = [], []
    for i in range(256):
        for sign in (1, -1):
            row = np.zeros(nv)
            row[i], row[256 + i] = sign, -1
            a_ub.append(row)
            b_ub.append(sign * pv[i])
    for k in range(16):
        row = np.zeros(nv)
        row[256 + 16 * k : 272 + 16 * k] = 0.5
        row[512] = -1
        a_ub.append(row)
        b_ub.append(0.0)
    a_ub = np.array(a_ub)
    cost = np.zeros(nv)
    cost[512] = 1
    first = linprog(cost, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b, bounds=(0, None))
    eps = float(first.fun)
    near = np.clip(first.x[:256], 0, None).reshape(p.shape)
    cost = np.zeros(nv)
    cost[:256] = vbc_weights()
    bounds = [(0, None)] * 512 + [(0, eps * (1 + 1e-6) + 1e-9)]
    second = linprog(cost, A_ub=a_ub, b_ub=b_ub, A_eq=a_eq, b_eq=b, bounds=bounds)
    return eps, float(second.fun), near
