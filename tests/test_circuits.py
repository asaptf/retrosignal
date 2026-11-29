import numpy as np
import pytest

pytest.importorskip("qiskit_aer")

from retrosignal import circuits, pctc  # noqa: E402

pytestmark = pytest.mark.qiskit


@pytest.mark.parametrize("phi", [0.0, np.pi / 2, np.pi])
def test_pctc_circuit_matches_closed_form(phi):
    theta = np.pi / 2
    c = circuits.parse_pctc(circuits.run(circuits.pctc_circuit(theta, phi), 40_000, False, 1))
    p1, ps = pctc.grandfather_p1(theta, phi)
    assert c.p_success == pytest.approx(ps, abs=0.01)
    assert c.p1 == pytest.approx(p1, abs=0.015)


def test_nosignal_circuit_marginals_agree():
    shots = 40_000
    p = []
    for a in (0, 1):
        n, ones = circuits.parse_nosignal(
            circuits.run(circuits.nosignal_circuit(a), shots, False, 2)
        )
        p.append(ones / n)
    assert p[0] == pytest.approx(0.5, abs=0.01)
    assert p[1] == pytest.approx(p[0], abs=0.015)


def test_chain_circuit_moves_bobs_half_and_keeps_correlations():
    qc = circuits.nosignal_chain_circuit(0, 4)
    counts = circuits.run(qc, 20_000, False, 3)
    same = sum(n for k, n in counts.items() if k.split()[0] == k.split()[1])
    assert same == sum(counts.values())  # Z-Z outcomes of |Phi+> always agree
    n, ones = circuits.parse_nosignal(counts)
    assert ones / n == pytest.approx(0.5, abs=0.015)
