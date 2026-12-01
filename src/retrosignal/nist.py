"""Loader and counting for the NIST 2015 loophole-free Bell-test data.

Data: processed HDF5 files from the NIST repository
(https://www.nist.gov/pml/applied-physics-division/bell-test-research-software-and-data),
one file per run, Alice and Bob merged by sync (one trial per sync, 100 kHz).
Per trial: ``alice/settings`` and ``bob/settings`` (1 or 2) and
``alice/clicks``, ``bob/clicks`` (16-bit masks, bit i = a click in laser slot
i + 1 of the Pockels-cell window). ``alice/badSyncInfo`` row 0 lists
[start, end) sync ranges flagged as anomalous.

The published analysis (Shalm et al., PRL 115, 250402 (2015), supplement
Table S-II) aggregates 5 laser pulses centred on pulse 6. This module turns a
run into per-trial arrays (setting bits and outcome bits) so that the same
counts can be reproduced and further statistics computed.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np

# Table S-II of the NIST supplement (Classical XOR3, 5 aggregate pulses).
# Rows: ab, ab', a'b, a'b'. Columns: ++, +0, 0+, 00.
TABLE_S2 = np.array(
    [
        [6378, 3289, 3147, 44336240],
        [6794, 2825, 23230, 44311018],
        [6486, 21358, 2818, 44302570],
        [106, 27562, 30000, 44274530],
    ],
    dtype=np.int64,
)


BLOCK = 1_000_000  # syncs per time stratum (10 s at 100 kHz)


@dataclass
class Run:
    a_set: np.ndarray  # uint8, 0 or 1 (Alice's setting a or a')
    b_set: np.ndarray
    a_out: np.ndarray  # bool, Alice "+"
    b_out: np.ndarray
    bad: np.ndarray  # bool, inside a flagged bad-sync range


def slot_mask(slots: list[int]) -> int:
    """Bit mask for laser slots given 1-based slot numbers."""
    return sum(1 << (s - 1) for s in slots)


def load(path: str | Path, slots: list[int], a_map=(1, 2), b_map=(1, 2)) -> Run:
    """Load a run. ``a_map`` gives the raw setting values meaning (a, a').

    In some files the four per-sync arrays differ in length (e.g. 02-54, where
    the settings arrays run past the click arrays); the common prefix is used,
    and the alignment gate in ``scripts/nist_future_bit.py`` checks that it is
    consistent.
    """
    import h5py

    with h5py.File(path, "r") as f:
        n = min(
            f[k].shape[0] for k in ("alice/settings", "bob/settings", "alice/clicks", "bob/clicks")
        )
        sa = f["alice/settings"][:n]
        sb = f["bob/settings"][:n]
        ca = f["alice/clicks"][:n]
        cb = f["bob/clicks"][:n]
        ranges = [f[w]["badSyncInfo"][0] for w in ("alice", "bob") if "badSyncInfo" in f[w]]
    m = slot_mask(slots)
    # badSyncInfo row 0 lists sync indices NIST flagged as anomalous; its layout
    # varies between files and is undocumented. ``bad`` marks every BLOCK-long
    # time block that contains a flagged index. The published counts (Table
    # S-II) do not exclude them, so the primary analysis ignores ``bad``.
    flagged = np.concatenate([np.asarray(r, dtype=np.int64) for r in ranges]) if ranges else []
    flagged = np.asarray(flagged, dtype=np.int64)
    flagged = flagged[(flagged >= 0) & (flagged < n)]
    blocks = np.unique(flagged // BLOCK)
    bad = np.isin(np.arange(n) // BLOCK, blocks)
    return Run(
        a_set=(sa == a_map[1]).astype(np.uint8),
        b_set=(sb == b_map[1]).astype(np.uint8),
        a_out=(ca & m) != 0,
        b_out=(cb & m) != 0,
        bad=bad,
    )


def table(run: Run, sel: np.ndarray | slice = slice(None)) -> np.ndarray:
    """4x4 table in the order of Table S-II: rows ab, ab', a'b, a'b';
    columns ++, +0, 0+, 00."""
    a, b = run.a_set[sel], run.b_set[sel]
    x, y = run.a_out[sel], run.b_out[sel]
    row = 2 * a.astype(np.int64) + b
    col = 2 * (~x).astype(np.int64) + (~y)
    return np.bincount(4 * row + col, minlength=16).reshape(4, 4)


# --------------------------------------------------------------------------
# Lagged association ("future bit") statistics
# --------------------------------------------------------------------------

STATIONS = ("alice", "bob")


def _side(run: Run, who: str, what: str) -> np.ndarray:
    return getattr(run, ("a" if who == "alice" else "b") + "_" + what)


@dataclass(frozen=True)
class CMH:
    z: float
    """Cochran-Mantel-Haenszel statistic, (O - E) / sqrt(Var), two-sided."""
    rd: float
    """Mantel-Haenszel risk difference P(out=+ | s=1) - P(out=+ | s=0)."""
    se: float
    """Standard error of ``rd`` under the null (hypergeometric)."""
    n: int


def cmh(out: np.ndarray, s: np.ndarray, strata: np.ndarray) -> CMH:
    """Stratified association between a binary outcome and a binary setting."""
    k = strata.astype(np.int64)
    nk = np.bincount(k)
    n1 = np.bincount(k, weights=s.astype(np.float64), minlength=len(nk))
    r1 = np.bincount(k, weights=out.astype(np.float64), minlength=len(nk))
    x11 = np.bincount(k, weights=(out & (s == 1)).astype(np.float64), minlength=len(nk))
    ok = nk > 1
    nk, n1, r1, x11 = nk[ok].astype(np.float64), n1[ok], r1[ok], x11[ok]
    n0, r0 = nk - n1, nk - r1
    expect = r1 * n1 / nk
    var = r1 * r0 * n1 * n0 / (nk**2 * (nk - 1))
    w = n1 * n0 / nk
    o_minus_e = float(np.sum(x11 - expect))
    sv = float(np.sqrt(np.sum(var)))
    sw = float(np.sum(w))
    if sw == 0 or sv == 0:  # the setting is constant within every stratum
        return CMH(z=float("nan"), rd=float("nan"), se=float("nan"), n=int(nk.sum()))
    return CMH(z=o_minus_e / sv, rd=o_minus_e / sw, se=sv / sw, n=int(nk.sum()))


def lagged(
    run: Run,
    out_station: str,
    set_station: str,
    lag: int,
    block: int = BLOCK,
    exclude_flagged: bool = False,
) -> CMH:
    """Outcome at trial n against the setting at trial n + lag (lag may be < 0),
    stratified by the current settings (a_n, b_n) and by time block. With
    ``exclude_flagged``, trials in or paired with a flagged block are dropped."""
    n = len(run.a_set)
    idx = np.arange(max(0, -lag), min(n, n - lag))
    j = idx + lag
    if exclude_flagged:
        keep = ~(run.bad[idx] | run.bad[j])
        idx, j = idx[keep], j[keep]
    out = _side(run, out_station, "out")[idx]
    fut = _side(run, set_station, "set")[j]
    strata = (idx // block) * 4 + 2 * run.a_set[idx].astype(np.int64) + run.b_set[idx]
    return cmh(out, fut, strata)


def coincidence_by_lag(run: Run, lags=(-2, -1, 0, 1, 2)) -> dict[int, int]:
    """Alignment check: Alice '+' at n with Bob '+' at n + lag. The Bell
    correlation must appear only at lag 0."""
    a, b = run.a_out, run.b_out
    res = {}
    for L in lags:
        if L >= 0:
            res[L] = int(np.sum(a[: len(a) - L] & b[L:]))
        else:
            res[L] = int(np.sum(a[-L:] & b[: len(b) + L]))
    return res


def setting_autocorrelation(run: Run, station: str, lags=(1, 2, 3)) -> dict[int, float]:
    s = _side(run, station, "set").astype(np.float64)
    s = s - s.mean()
    v = float(np.dot(s, s))
    return {L: float(np.dot(s[:-L], s[L:]) / v) for L in lags}


def naive_hit_z(run: Run, station: str, lag: int = 1) -> float:
    """The naive test the protocol warns against: 'guess' the next setting as
    the current outcome bit and compare the hit rate with 1/2."""
    g = _side(run, station, "out")[:-lag].astype(np.uint8)
    t = _side(run, station, "set")[lag:]
    hits = int(np.sum(g == t))
    n = len(g)
    return (hits - n / 2) / (np.sqrt(n) / 2)
