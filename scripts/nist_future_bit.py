"""Future-bit test on the NIST 2015 loophole-free Bell data (docs/nist.md).

    python scripts/nist_future_bit.py --mode diagnostics   # allowed before the freeze
    python scripts/nist_future_bit.py --mode test          # the frozen analysis

Data: the processed HDF5 files, one per run, in ``--data`` (default
~/data/nist-bell), named ``<run>.build.hdf5``. Diagnostics never compute an
association between an outcome and a later setting; the test mode does.
Output: results/nist/diagnostics.json and results/nist/future_bit.json.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np

from retrosignal import nist

ROOT = Path(__file__).resolve().parents[1]
SLOTS = [4, 5, 6, 7, 8]  # 5 aggregate pulses, as in Shalm et al. Table S-II
PRIMARY_RUNS = [
    "02_54_CH_pockel_100kHz.run4.afterTimingfix2",
    "03_43_CH_pockel_100kHz.run4.afterTimingfix2_afterfixingModeLocking",
    "19_45_CH_pockel_100kHz.run.nolightconeshift",
    "23_55_CH_pockel_100kHz.run.ClassicalRNGXOR",
    "00_25_CH_pockel_100kHz.run.ClassicalRNGXOR_2",
    "02_31_CH_pockel_100kHz.run.ClassicalRNGXOR_3",
]
SECONDARY_RUNS = [
    "01_11_CH_pockel_100kHz.run4.afterTimingfix",
    "17_04_CH_pockel_100kHz.run.completeblind",
    "21_15_CH_pockel_100kHz.run.200nsadditiondelay_lightconeshift",
    "22_20_CH_pockel_100kHz.run.200nsreduceddelay_lightconeshift",
    "03_12_CH_pockel_100kHz.run.Blind_2",
]
PAIRS = [("alice", "alice"), ("alice", "bob"), ("bob", "bob"), ("bob", "alice")]
PRIMARY_LAG = 1
SECONDARY_LAGS = [2, 3, 10, 100, 1000, -1]
SECONDARY_SLOTS = {"1 pulse": [6], "3 pulses": [5, 6, 7], "7 pulses": [3, 4, 5, 6, 7, 8, 9]}
THRESHOLD_Z = 5.0
GATE_RATIO = 20.0


def gate(run: nist.Run) -> dict:
    c = nist.coincidence_by_lag(run)
    side = max(c[-2], c[-1], c[1], c[2], 1)
    blocks = np.arange(len(run.a_set)) // nist.BLOCK
    own_a = nist.cmh(run.a_out, run.a_set, blocks).z
    own_b = nist.cmh(run.b_out, run.b_set, blocks).z
    passed = c[0] >= GATE_RATIO * side and abs(own_a) > 5 and abs(own_b) > 5
    return {
        "coincidences_by_lag": c,
        "own_setting_z": {"alice": own_a, "bob": own_b},
        "passed": bool(passed),
    }


def raw_setting_values(path: Path) -> dict:
    import h5py

    with h5py.File(path, "r") as f:
        out = {}
        for st in ("alice", "bob"):
            v, c = np.unique(f[f"{st}/settings"][:], return_counts=True)
            out[st] = {int(a): int(b) for a, b in zip(v, c, strict=True)}
    return out


def diagnostics(data: Path) -> dict:
    out = {}
    for name in PRIMARY_RUNS + SECONDARY_RUNS:
        path = data / f"{name}.build.hdf5"
        if not path.exists():
            out[name] = {"missing": True}
            continue
        run = nist.load(path, SLOTS)
        same_trial = {
            f"{o}->{s}": nist.cmh(
                nist._side(run, o, "out"),
                nist._side(run, s, "set"),
                (np.arange(len(run.a_set)) // nist.BLOCK) * 2 + nist._side(run, o, "set"),
            ).z
            for o, s in (("alice", "bob"), ("bob", "alice"))
        }
        out[name] = {
            "trials": int(len(run.a_set)),
            "raw_setting_values": raw_setting_values(data / f"{name}.build.hdf5"),
            "syncs_in_flagged_blocks": int(run.bad.sum()),
            "p_setting1": {"alice": float(run.a_set.mean()), "bob": float(run.b_set.mean())},
            "setting_autocorrelation": {
                st: nist.setting_autocorrelation(run, st) for st in ("alice", "bob")
            },
            "clicks": {"alice": int(run.a_out.sum()), "bob": int(run.b_out.sum())},
            "same_trial_no_signalling_z": same_trial,
            "gate": gate(run),
        }
        print(name, json.dumps(out[name]["gate"]), flush=True)
    return out


def pooled(results: list[nist.CMH]) -> dict:
    w = [1 / r.se**2 for r in results if math.isfinite(r.se) and r.se > 0]
    rds = [r.rd for r in results if math.isfinite(r.se) and r.se > 0]
    sw = sum(w)
    rd = sum(wi * x for wi, x in zip(w, rds, strict=True)) / sw
    se = 1 / math.sqrt(sw)
    return {"rd": rd, "se": se, "z": rd / se, "ci95": [rd - 1.96 * se, rd + 1.96 * se]}


def test(data: Path) -> dict:
    diag = json.loads((ROOT / "results" / "nist" / "diagnostics.json").read_text())
    usable = [r for r in PRIMARY_RUNS if diag.get(r, {}).get("gate", {}).get("passed")]
    res = {"primary_runs_used": usable, "primary": {}, "secondary": {}, "naive_hit_z": {}}

    per_run: dict = {}
    for name in usable + [r for r in SECONDARY_RUNS if (data / f"{r}.build.hdf5").exists()]:
        run = nist.load(data / f"{name}.build.hdf5", SLOTS)
        per_run[name] = {}
        for o, s in PAIRS:
            for lag in [PRIMARY_LAG] + SECONDARY_LAGS:
                r = nist.lagged(run, o, s, lag)
                per_run[name][f"{o}->{s} lag {lag}"] = r.__dict__
        res["naive_hit_z"][name] = {st: nist.naive_hit_z(run, st, 1) for st in ("alice", "bob")}
        print(name, "done", flush=True)

    for o, s in PAIRS:
        key = f"{o}->{s} lag {PRIMARY_LAG}"
        rs = [nist.CMH(**per_run[n][key]) for n in usable]
        p = pooled(rs)
        p["candidate"] = abs(p["z"]) >= THRESHOLD_Z
        res["primary"][key] = p
    res["per_run"] = per_run

    # Secondary: other outcome windows, primary lag, primary runs.
    for label, slots in SECONDARY_SLOTS.items():
        for o, s in PAIRS:
            rs = []
            for name in usable:
                run = nist.load(data / f"{name}.build.hdf5", slots)
                rs.append(nist.lagged(run, o, s, PRIMARY_LAG))
            res["secondary"][f"{label}: {o}->{s} lag {PRIMARY_LAG}"] = pooled(rs)
    for o, s in PAIRS:
        rs = []
        for name in usable:
            run = nist.load(data / f"{name}.build.hdf5", SLOTS)
            rs.append(nist.lagged(run, o, s, PRIMARY_LAG, exclude_flagged=True))
        res["secondary"][f"flagged blocks excluded: {o}->{s} lag {PRIMARY_LAG}"] = pooled(rs)
    return res


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["diagnostics", "test"], required=True)
    ap.add_argument("--data", default=str(Path.home() / "data" / "nist-bell"))
    args = ap.parse_args()
    outdir = ROOT / "results" / "nist"
    outdir.mkdir(parents=True, exist_ok=True)
    data = Path(args.data)
    if args.mode == "diagnostics":
        result = diagnostics(data)
        path = outdir / "diagnostics.json"
    else:
        result = test(data)
        path = outdir / "future_bit.json"
    path.write_text(json.dumps(result, indent=2) + "\n")
    print("wrote", path)


if __name__ == "__main__":
    main()
