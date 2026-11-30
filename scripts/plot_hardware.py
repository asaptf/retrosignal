"""Plot a hardware run next to the exact predictions.

    python scripts/plot_hardware.py results/hardware/<run>.json

Writes ``figures/fig6_hardware.png``. Reads only the saved run, so it needs
no IBM account.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from retrosignal import pctc  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from make_figures import AQUA, BLUE, INK2, ORANGE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PI_TICKS = (
    [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi],
    ["0", r"$\pi/4$", r"$\pi/2$", r"$3\pi/4$", r"$\pi$"],
)


def main(path: str) -> None:
    run = json.loads(Path(path).read_text())
    shots = run["shots"]

    phis = np.linspace(0, np.pi, 200)
    p1_th = [pctc.grandfather_p1(np.pi / 2, p)[0] for p in phis]
    r = run["pctc"]
    phi = np.array([x["phi"] for x in r])
    p1 = np.array([x["p1"] for x in r])
    kept = np.array([x["p_success"] for x in r]) * shots
    err = np.sqrt(p1 * (1 - p1) / kept)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.2, 3.5))
    ax1.plot(phis, p1_th, color=BLUE, label="P-CTC, exact")
    ax1.axhline(0.5, color=AQUA, label="D-CTC, exact")
    ax1.errorbar(
        phi,
        p1,
        yerr=err,
        fmt="s",
        ms=5,
        color=ORANGE,
        mec="white",
        mew=0.8,
        label=f"P-CTC circuit on {run['backend']}",
    )
    ax1.set_xticks(*PI_TICKS)
    ax1.set_ylim(-0.03, 0.6)
    ax1.set_xlabel(r"paradox strength $\varphi$ (rad)")
    ax1.set_ylabel(r"$P(\mathrm{coin}=1\mid\mathrm{loop\ consistent})$")
    ax1.set_title("(a) Grandfather family on hardware")
    ax1.legend(loc="lower left", fontsize=8)

    names = list(run["nosignal"])
    labels, deltas, ses = [], [], []
    for name in names:
        v = run["nosignal"][name]
        a, b = v["setting0"], v["setting1"]
        q0, q1 = a["ones"] / a["shots"], b["ones"] / b["shots"]
        deltas.append(q1 - q0)
        ses.append(np.sqrt(q0 * (1 - q0) / a["shots"] + q1 * (1 - q1) / b["shots"]))
        m = a["measured_qubits"]
        labels.append(f"{name}\nq{m['ca[0]']} → q{m['cb[0]']}")
    y = np.arange(len(names))
    ax2.errorbar(
        deltas,
        y,
        xerr=1.96 * np.array(ses),
        fmt="o",
        ms=7,
        color=BLUE,
        mec="white",
        mew=0.8,
        elinewidth=1.5,
        capsize=0,
    )
    ax2.axvline(0, color=INK2, lw=1, ls=":")
    ax2.set_yticks(y, labels)
    ax2.set_ylim(-0.7, len(names) - 0.3)
    ax2.set_xlim(-0.03, 0.03)
    ax2.set_xlabel(r"$P(b{=}1\mid X) - P(b{=}1\mid Z)$, 95% interval")
    ax2.set_title(f"(b) Bob's marginal shift, {shots:,} shots per setting")
    ax2.text(
        0.98,
        0.04,
        f"layout interaction z = {run['layout_interaction_z']:+.2f}",
        transform=ax2.transAxes,
        ha="right",
        color=INK2,
        fontsize=8,
    )
    fig.tight_layout()
    out = ROOT / "figures" / "fig6_hardware.png"
    fig.savefig(out)
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1])
