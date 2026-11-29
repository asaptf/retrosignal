import numpy as np
import pytest

from retrosignal import nosignal
from retrosignal.linalg import I2, random_unitary


def test_bob_state_is_maximally_mixed_for_any_alice_unitary():
    rng = np.random.default_rng(3)
    for _ in range(50):
        u = random_unitary(2, rng)
        rho_b = nosignal.bob_reduced_state([u])
        assert np.allclose(rho_b, I2 / 2)


@pytest.mark.parametrize("setting", [0, 1])
def test_ideal_marginal_is_one_half(setting):
    assert nosignal.bob_p1(setting) == pytest.approx(0.5)


def test_crosstalk_creates_a_setting_dependent_marginal():
    assert nosignal.bob_p1(0, gamma=0.02) == pytest.approx(0.5)
    assert nosignal.bob_p1(1, gamma=0.02) == pytest.approx(0.49)
    assert nosignal.bob_p1(1, flip=(0.01, 0.03)) == pytest.approx(0.5)  # flips cancel at p = 1/2


def test_null_has_nominal_false_positive_rate():
    rng = np.random.default_rng(5)
    zs = [nosignal.signalling_z(nosignal.sample(20_000, rng)) for _ in range(4000)]
    fpr = np.mean(np.abs(zs) > 1.96)
    assert 0.035 < fpr < 0.065


def test_injected_crosstalk_is_detected_at_design_size():
    rng = np.random.default_rng(6)
    gamma = 0.01  # marginal shift 0.005
    n = int(nosignal.runs_to_detect(gamma / 2, z=5.0))
    zs = [nosignal.signalling_z(nosignal.sample(n, rng, gamma=gamma)) for _ in range(200)]
    assert np.median(np.abs(zs)) == pytest.approx(5.0, abs=0.6)
