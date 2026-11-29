"""Reproduce every figure and number in the paper.

    python scripts/make_figures.py

Writes ``figures/*.png`` and ``results/results.json``. All randomness is
seeded; re-running produces identical output.
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from retrosignal import circuits, dctc, nosignal, pctc, protocol  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
RES = ROOT / "results"
FIG.mkdir(exist_ok=True)
RES.mkdir(exist_ok=True)

# Reference categorical palette (first three slots validate all-pairs).
BLUE, ORANGE, AQUA = "#2a78d6", "#eb6834", "#1baf7a"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"

plt.rcParams.update(
    {
        "figure.dpi": 150,
        "savefig.dpi": 200,
        "savefig.bbox": "tight",
        "font.size": 9.5,
        "axes.edgecolor": INK2,
        "axes.labelcolor": INK,
        "axes.titlesize": 10,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": GRID,
        "grid.linewidth": 0.6,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "legend.frameon": False,
        "lines.linewidth": 2,
    }
)

results: dict = {}


def save(fig, name: str) -> None:
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    print("wrote", FIG / f"{name}.png")


# ---------------------------------------------------------------------------
# Figure 1: P-CTC vs D-CTC on the grandfather family
# ---------------------------------------------------------------------------


def fig_pctc() -> None:
    theta = np.pi / 2
    phis = np.linspace(0, np.pi, 200)
    p1_th, ps_th = np.array([pctc.grandfather_p1(theta, p) for p in phis]).T
    d_phis = np.linspace(0, np.pi, 11)
    d_p1 = [
        float(np.real(dctc.apply(pctc.grandfather_unitary(p), pctc.coin_state(theta))[0][1, 1]))
        for p in d_phis
    ]

    shots = 20_000
    grid = np.linspace(0, np.pi, 9)
    sims = {}
    for noisy in (False, True):
        rows = []
        for i, phi in enumerate(grid):
            c = circuits.parse_pctc(
                circuits.run(circuits.pctc_circuit(theta, phi), shots, noisy, seed=100 + i)
            )
            rows.append((phi, c.p1, c.p_success, c.successes))
        sims["noisy" if noisy else "ideal"] = rows

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.5))
    ax1.plot(phis, p1_th, color=BLUE, label="P-CTC, exact")
    ax1.plot(d_phis, d_p1, color=AQUA, label="D-CTC, exact")
    for key, color, marker in (("ideal", BLUE, "o"), ("noisy", ORANGE, "s")):
        r = np.array(sims[key])
        err = np.sqrt(r[:, 1] * (1 - r[:, 1]) / r[:, 3])
        where = "noiseless Aer" if key == "ideal" else "IBM noise model"
        label = f"P-CTC circuit, {where}"
        ax1.errorbar(
            r[:, 0],
            r[:, 1],
            yerr=err,
            fmt=marker,
            ms=5,
            color=color,
            mec="white",
            mew=0.8,
            capsize=0,
            label=label,
        )
    ax1.set_xlabel(r"paradox strength $\varphi$ (rad)")
    ax1.set_ylabel(r"$P(\mathrm{coin}=1\mid\mathrm{loop\ consistent})$")
    ax1.set_title("(a) A fair quantum coin, conditioned on the loop")
    ax1.set_ylim(-0.03, 0.6)
    ax1.set_xticks(
        [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi],
        ["0", r"$\pi/4$", r"$\pi/2$", r"$3\pi/4$", r"$\pi$"],
    )
    ax1.legend(loc="lower left", fontsize=8)

    ax2.plot(phis, ps_th, color=BLUE, label="exact")
    for key, color, marker in (("ideal", BLUE, "o"), ("noisy", ORANGE, "s")):
        r = np.array(sims[key])
        label = "noiseless Aer" if key == "ideal" else "IBM noise model"
        ax2.plot(r[:, 0], r[:, 2], marker, ms=5, color=color, mec="white", mew=0.8, label=label)
    ax2.set_xlabel(r"paradox strength $\varphi$ (rad)")
    ax2.set_ylabel("post-selection success probability")
    ax2.set_title("(b) Cost of consistency: discarded runs")
    ax2.set_ylim(0.4, 1.03)
    ax2.set_xticks(
        [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi],
        ["0", r"$\pi/4$", r"$\pi/2$", r"$3\pi/4$", r"$\pi$"],
    )
    ax2.legend(loc="lower left", fontsize=8)
    fig.tight_layout()
    save(fig, "fig1_pctc_vs_dctc")

    ideal_pi = sims["ideal"][-1]
    noisy_pi = sims["noisy"][-1]
    results["pctc"] = {
        "theta": "pi/2",
        "shots_per_point": shots,
        "phi_pi": {
            "exact": {"p1": 0.0, "p_success": 0.5},
            "aer_ideal": {"p1": ideal_pi[1], "p_success": ideal_pi[2]},
            "aer_ibm_noise_model": {"p1": noisy_pi[1], "p_success": noisy_pi[2]},
        },
        "dctc_p1_all_phi": float(np.mean(d_p1)),
        "noisy_max_abs_dev_p1": float(
            np.max(
                np.abs(
                    np.array(sims["noisy"])[:, 1] - [pctc.grandfather_p1(theta, p)[0] for p in grid]
                )
            )
        ),
        "noise_model": "qiskit_ibm_runtime.fake_provider.FakeSherbrooke",
    }


def fig_circuit() -> None:
    qc = circuits.pctc_circuit(np.pi / 2, np.pi)
    fig = qc.draw("mpl", style={"name": "bw"}, fold=-1)
    fig.savefig(FIG / "fig2_pctc_circuit.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print("wrote", FIG / "fig2_pctc_circuit.png")


# ---------------------------------------------------------------------------
# Figure 3: no-signalling test vs crosstalk
# ---------------------------------------------------------------------------


def fig_nosignal() -> None:
    rng = np.random.default_rng(2026)
    ns = np.unique(np.logspace(2, 7, 40).astype(int))
    gammas = [
        (0.0, "no crosstalk", BLUE),
        (1e-3, r"$\gamma=10^{-3}$", AQUA),
        (1e-2, r"$\gamma=10^{-2}$", ORANGE),
    ]

    reps = 400
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.5))
    for g, label, color in gammas:
        med = []
        for n in ns:
            zs = [
                abs(nosignal.signalling_z(nosignal.sample(int(n), rng, gamma=g)))
                for _ in range(reps)
            ]
            med.append(np.median(zs))
        ax1.plot(ns, med, color=color, label=label)
        if g > 0:
            ax1.plot(ns, (g / 2) / np.sqrt(0.5 / ns), color=color, lw=1, ls="--")
    ax1.axhline(5, color=INK2, lw=1)
    ax1.text(ns[0], 5.8, r"$5\sigma$", color=INK2)
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_ylim(0.1, 100)
    ax1.set_xlabel("runs per setting")
    ax1.set_ylabel(rf"median $|z|$ over {reps} simulated runs")
    ax1.set_title("(a) Crosstalk mimics a signal at large N")
    ax1.legend(
        loc="upper left", fontsize=8, title="solid: simulated, dashed: expected", title_fontsize=7.5
    )

    shots = 100_000
    rows = []
    for noisy in (False, True):
        p = []
        for a in (0, 1):
            n, ones = circuits.parse_nosignal(
                circuits.run(circuits.nosignal_circuit(a), shots, noisy, seed=40 + a + 2 * noisy)
            )
            p.append((ones / n, np.sqrt(ones / n * (1 - ones / n) / n), n, ones))
        rows.append(p)
    x = np.arange(2)
    for k, (label, color, marker) in enumerate(
        (("noiseless Aer", BLUE, "o"), ("IBM noise model", ORANGE, "s"))
    ):
        vals = [rows[k][a][0] for a in (0, 1)]
        errs = [rows[k][a][1] for a in (0, 1)]
        ax2.errorbar(
            x + (k - 0.5) * 0.18,
            vals,
            yerr=errs,
            fmt=marker,
            ms=7,
            color=color,
            mec="white",
            mew=0.8,
            ecolor=color,
            elinewidth=1.5,
            label=label,
        )
    ax2.axhline(0.5, color=INK2, lw=1, ls=":")
    ax2.set_xticks(x, ["Alice measures Z", "Alice measures X"])
    ax2.set_xlim(-0.6, 1.6)
    ax2.set_ylim(0.49, 0.51)
    ax2.set_ylabel(r"Bob's $P(b=1)$, $\pm1$ s.e.")
    ax2.set_title(f"(b) Bob's marginal, {shots:,} shots per point")
    ax2.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    save(fig, "fig3_nosignal_crosstalk")

    out = {}
    for k, key in enumerate(("aer_ideal", "aer_ibm_noise_model")):
        c = nosignal.Counts(rows[k][0][2], rows[k][0][3], rows[k][1][2], rows[k][1][3])
        out[key] = {
            "p1_setting0": rows[k][0][0],
            "p1_setting1": rows[k][1][0],
            "z": nosignal.signalling_z(c),
        }
    out["runs_per_setting_for_5sigma"] = {
        f"gamma={g:g}": nosignal.runs_to_detect(g / 2) for g in (1e-2, 1e-3, 1e-4)
    }
    results["nosignal"] = out


# ---------------------------------------------------------------------------
# Figure 4: protocol power and trials per bit
# ---------------------------------------------------------------------------


def fig_protocol() -> None:
    leaks = np.logspace(-5, -1, 300)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.5))
    for n, color in ((10**4, ORANGE), (10**6, AQUA), (10**8, BLUE)):
        ax1.plot(
            leaks,
            [protocol.power(n, e) for e in leaks],
            color=color,
            label=rf"$N=10^{{{int(np.log10(n))}}}$",
        )
    ax1.set_xscale("log")
    ax1.set_xlabel(r"true hit-rate excess $\varepsilon$ (hit rate $=1/2+\varepsilon$)")
    ax1.set_ylabel(r"probability of crossing $5\sigma$")
    ax1.set_title(r"(a) Power of a pre-registered $5\sigma$ test")
    ax1.legend(loc="upper left", fontsize=8)

    eps = np.logspace(-9, -1, 100)
    ax2.plot(eps, [protocol.trials_for_power(e, 0.8) for e in eps], color=BLUE, label="80% power")
    ax2.plot(
        eps,
        [protocol.trials_for_expected_z(e) for e in eps],
        color=AQUA,
        label=r"50% power (expected $z=5$)",
    )
    ax2.set_xscale("log")
    ax2.set_yscale("log")
    ax2.set_xlabel(r"hit-rate excess $\varepsilon$")
    ax2.set_ylabel(r"trials for a one-sided $5\sigma$ test")
    ax2.set_title("(b) Trials needed to detect an excess")
    ax2.legend(loc="lower left", fontsize=8)
    for rate, label in ((1e9, "1 s at 1 GHz"), (3.15e16, "1 yr at 1 GHz")):
        ax2.axhline(rate, color=INK2, lw=1, ls=":")
        ax2.text(1.5e-3, rate * 2.2, label, color=INK2, fontsize=8)
    fig.tight_layout()
    save(fig, "fig4_protocol_power")

    results["protocol"] = {
        "five_sigma_one_sided_p": protocol.sigma_to_p(5.0),
        "trials_50pct_power": {
            f"eps={e:g}": protocol.trials_for_expected_z(e) for e in (1e-3, 1e-6, 1e-9)
        },
        "trials_80pct_power": {
            f"eps={e:g}": protocol.trials_for_power(e, 0.8) for e in (1e-3, 1e-6, 1e-9)
        },
        "power_at_N1e6": {f"eps={e:g}": protocol.power(10**6, e) for e in (1e-3, 2.5e-3, 5e-3)},
    }


# ---------------------------------------------------------------------------
# Figure 5: optional stopping
# ---------------------------------------------------------------------------


def fig_stopping() -> None:
    rng = np.random.default_rng(1957)
    looks = [1, 2, 5, 10, 20, 50, 100]
    n_max, chunk, chunks = 2000, 5000, 8
    series = {}
    for thr in (1.645, 3.0):
        vals = []
        for k in looks:
            v = np.mean(
                [protocol.optional_stopping_fpr(n_max, k, thr, chunk, rng) for _ in range(chunks)]
            )
            vals.append(float(v))
        series[thr] = vals

    fig, ax = plt.subplots(figsize=(4.8, 3.4))
    for thr, color, label in (
        (1.645, ORANGE, r"nominal $p=0.05$ ($1.645\sigma$)"),
        (3.0, BLUE, r"nominal $p=1.35\times10^{-3}$ ($3\sigma$)"),
    ):
        nominal = protocol.sigma_to_p(thr)
        ax.plot(
            looks,
            np.array(series[thr]) / nominal,
            "o-",
            color=color,
            ms=5,
            mec="white",
            mew=0.8,
            label=label,
        )
    ax.axhline(1, color=INK2, lw=1, ls=":")
    ax.set_xscale("log")
    ax.set_xlabel("interim looks at the same null data")
    ax.set_ylabel("false-positive rate / nominal rate")
    ax.set_title("Optional stopping on pure noise")
    ax.legend(loc="upper left", fontsize=8)
    fig.tight_layout()
    save(fig, "fig5_optional_stopping")

    results["optional_stopping"] = {
        "n_max": n_max,
        "campaigns": chunk * chunks,
        "looks": looks,
        "fpr_1.645sigma": series[1.645],
        "fpr_3sigma": series[3.0],
        "mc_standard_error_at_100_looks": {
            "1.645sigma": float(
                np.sqrt(series[1.645][-1] * (1 - series[1.645][-1]) / (chunk * chunks))
            ),
            "3sigma": float(np.sqrt(series[3.0][-1] * (1 - series[3.0][-1]) / (chunk * chunks))),
        },
    }


if __name__ == "__main__":
    fig_pctc()
    fig_circuit()
    fig_nosignal()
    fig_protocol()
    fig_stopping()
    (RES / "results.json").write_text(json.dumps(results, indent=2) + "\n")
    print("wrote", RES / "results.json")
