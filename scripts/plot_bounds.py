"""Plot the experimental bounds of docs/bounds.md (Phase 1 map).

    python scripts/plot_bounds.py

Writes ``figures/fig7_bounds.png``. The numbers are transcribed from the
sources listed in docs/bounds.md; each entry carries its reference key.
Families are kept on separate axes because their quantities differ.
"""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
from make_figures import BLUE, INK2, ORANGE  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]

# (year, value, label) -- see docs/bounds.md for full citations.
WEINBERG = [  # fraction of binding energy per nucleon
    (1989.8, 4e-27, "Bollinger 1989"),
    (1990.2, 1.6e-26, "Chupp-Hoare 1990"),
    (1990.9, 2.0e-27, "Majumder 1990"),
]
KAPLAN_RAJENDRAN = [  # dimensionless |epsilon|
    (2023.1, 4.7e-11, "Polkovnikov 2023"),
    (2023.4, 5.4e-12, "Broz 2023"),
    (2025.5, 1.15e-12, "Melnychuk 2025"),
]
# Approximate 95% upper limits |kappa| + 2 sigma, from the estimates as stated
# (kappa normalised by the sum of |two-path terms|; Cotter 2017 uses another
# normalisation and is omitted). Conventions differ between papers.
SORKIN_SINGLE = [  # single quanta
    (2010.6, 0.0064 + 2 * 0.0119, "Sinha 2010"),
    (2017.1, 0.0017 + 2 * 0.0045, "Jin 2017 (NV)"),
    (2017.2, 0.0 + 2 * 1.6e-3, "Kauten 2017"),
    (2021.2, 3.96e-4 + 2 * 5.23e-4, "Vogl 2021"),
]
SORKIN_ENSEMBLE = [  # classical light, NMR, homodyne
    (2012.1, 0.0015 + 2 * 0.0029, "Söllner 2012"),
    (2012.8, 0.007 + 2 * 0.003, "Park 2012 (NMR, raw)"),
    (2017.2, 0.0 + 2 * 3.1e-5, "Kauten 2017"),
    (2024.3, 0.002 + 2 * 0.004, "Conlon 2024"),
]
SPEED = [  # lower bound on v / c of a preferred-frame influence
    (2008.6, 1e4, "Salart 2008"),
    (2011.0, 0.6e4, "Cocciaro 2011"),
    (2013.5, 1.38e4, "Yin 2013"),
    (2018.4, 5e6, "Cocciaro 2018"),
]


def scatter(ax, data, color, marker, label):
    ax.plot(
        [d[0] for d in data],
        [d[1] for d in data],
        marker,
        color=color,
        ms=7,
        mec="white",
        mew=0.8,
        label=label,
        ls="none",
    )
    for x, y, name in data:
        ax.annotate(name, (x, y), textcoords="offset points", xytext=(6, 3), fontsize=7, color=INK2)


def main() -> None:
    fig, axes = plt.subplots(2, 2, figsize=(9.6, 6.6))
    (a, b), (c, d) = axes

    scatter(a, WEINBERG, BLUE, "o", None)
    a.set_yscale("log")
    a.set_xlim(1989, 1992)
    a.set_xticks([1989, 1990, 1991, 1992])
    a.set_ylim(1e-27, 1e-25)
    a.set_ylabel("fraction of binding energy\nper nucleon")
    a.set_title("(a) Weinberg nonlinearity")

    scatter(b, KAPLAN_RAJENDRAN, BLUE, "o", None)
    b.set_yscale("log")
    b.set_xlim(2022.5, 2027.5)
    b.set_ylim(5e-13, 2e-10)
    b.set_ylabel(r"$|\varepsilon|$ (dimensionless)")
    b.set_title("(b) Kaplan–Rajendran nonlinearity")

    scatter(c, SORKIN_SINGLE, BLUE, "o", "single quanta")
    scatter(c, SORKIN_ENSEMBLE, ORANGE, "s", "ensembles (classical light, NMR)")
    c.set_yscale("log")
    c.set_xlim(2008, 2027)
    c.set_xticks([2010, 2015, 2020, 2025])
    c.set_ylim(2e-5, 1e-1)
    c.set_ylabel(r"$|\kappa| + 2\sigma$ (approx. 95% limit)")
    c.set_title("(c) Born rule: third-order interference")
    c.legend(loc="lower left", fontsize=7.5)

    scatter(d, SPEED, BLUE, "o", None)
    d.set_yscale("log")
    d.set_xlim(2007, 2021)
    d.set_ylim(1e3, 1e8)
    d.set_ylabel(r"lower bound on $v/c$")
    d.set_title("(d) Speed of a preferred-frame influence")

    for ax in axes.flat:
        ax.set_xlabel("year")
    fig.tight_layout()
    out = ROOT / "figures" / "fig7_bounds.png"
    fig.savefig(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
