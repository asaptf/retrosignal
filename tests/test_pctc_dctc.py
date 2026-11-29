import numpy as np
import pytest

from retrosignal import dctc, pctc
from retrosignal.linalg import KET0, X, density, is_unitary, random_unitary, ry


def test_identity_loop_always_succeeds_and_is_transparent():
    rho = density(ry(1.1) @ KET0)
    res = pctc.apply(np.eye(4, dtype=complex), rho)
    assert res.p_success == pytest.approx(1.0)
    assert np.allclose(res.rho_out, rho)


def test_self_negating_bit_has_zero_probability():
    # U = I (x) X: the bit sent back flips itself. Tr X = 0, so p = 0.
    u = np.kron(np.eye(2), X)
    res = pctc.apply(u, density(KET0))
    assert res.p_success == 0.0
    assert res.rho_out is None


@pytest.mark.parametrize("theta", np.linspace(0.1, np.pi - 0.1, 5))
@pytest.mark.parametrize("phi", np.linspace(0, np.pi, 5))
def test_grandfather_closed_form_matches_matrix_model(theta, phi):
    res = pctc.apply(pctc.grandfather_unitary(phi), pctc.coin_state(theta))
    p1, ps = pctc.grandfather_p1(theta, phi)
    assert res.p_success == pytest.approx(ps, abs=1e-12)
    assert np.real(res.rho_out[1, 1]) == pytest.approx(p1, abs=1e-12)


def test_full_paradox_forces_the_coin():
    p1, ps = pctc.grandfather_p1(np.pi / 2, np.pi)
    assert p1 == pytest.approx(0.0)
    assert ps == pytest.approx(0.5)


def test_dctc_fixed_point_is_consistent_for_random_unitaries():
    rng = np.random.default_rng(7)
    for _ in range(20):
        u = random_unitary(4, rng)
        assert is_unitary(u)
        rho = density(ry(rng.uniform(0, np.pi)) @ KET0)
        out, tau = dctc.apply(u, rho)
        assert dctc.consistency_residual(u, rho, tau) < 1e-3
        assert np.trace(out).real == pytest.approx(1.0)


def test_dctc_does_not_bias_the_coin_in_grandfather_family():
    # Controlled operations leave the control's Z statistics unchanged.
    for phi in np.linspace(0, np.pi, 7):
        out, _ = dctc.apply(pctc.grandfather_unitary(phi), pctc.coin_state(np.pi / 2))
        assert np.real(out[1, 1]) == pytest.approx(0.5, abs=1e-9)


def test_both_ctc_models_are_nonlinear_in_the_input_state():
    rng = np.random.default_rng(11)
    u = random_unitary(4, rng)
    a, b = density(KET0), density(np.array([0, 1], dtype=complex))
    mix = (a + b) / 2
    d_mix, _ = dctc.apply(u, mix)
    d_avg = (dctc.apply(u, a)[0] + dctc.apply(u, b)[0]) / 2
    assert np.linalg.norm(d_mix - d_avg) > 1e-3
    p_mix = pctc.apply(u, mix).rho_out
    p_avg = (pctc.apply(u, a).rho_out + pctc.apply(u, b).rho_out) / 2
    assert np.linalg.norm(p_mix - p_avg) > 1e-3
