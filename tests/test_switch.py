import numpy as np
import pytest

from retrosignal import switch
from retrosignal.linalg import X, Y, Z, random_unitary


def _rand_state(rng, d=2):
    v = rng.standard_normal(d) + 1j * rng.standard_normal(d)
    return v / np.linalg.norm(v)


@pytest.mark.parametrize("u, v, expected", [(X, X, 1.0), (X, Z, 0.0), (Y, Z, 0.0), (Z, Z, 1.0)])
def test_switch_decides_commuting_vs_anticommuting(u, v, expected):
    rng = np.random.default_rng(1)
    for _ in range(5):
        psi = _rand_state(rng)
        assert switch.control_plus_probability(u, v, psi) == pytest.approx(expected)


def test_gate_simulation_matches_the_closed_form():
    rng = np.random.default_rng(2)
    for _ in range(20):
        u, v = random_unitary(2, rng), random_unitary(2, rng)
        psi = _rand_state(rng)
        assert switch.switch_circuit_simulation(u, v, psi) == pytest.approx(
            switch.control_plus_probability(u, v, psi)
        )


def test_output_is_normalised():
    rng = np.random.default_rng(3)
    u, v = random_unitary(3, rng), random_unitary(3, rng)
    out = switch.switch_output(u, v, _rand_state(rng, 3))
    assert np.vdot(out, out).real == pytest.approx(1.0)
