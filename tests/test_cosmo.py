import numpy as np
import pytest

from retrosignal import cosmo


@pytest.mark.parametrize("beta, alpha, lam", [(0.0, 1.0, 1.0), (0.78, 0.58, 41.0), (0.5, 2.0, 3.0)])
def test_atan_limits(beta, alpha, lam):
    kc = 1 / 360.0
    assert cosmo.xi_atan(np.array([kc * 1e-6]), kc, beta, alpha, lam)[0] == pytest.approx(
        beta, abs=1e-3
    )
    assert cosmo.xi_atan(np.array([kc * 1e6]), kc, beta, alpha, lam)[0] == pytest.approx(
        1.0, abs=1e-3
    )


def test_atan_beta_one_is_no_deficit():
    k = np.logspace(-5, 0, 50)
    assert np.allclose(cosmo.xi_atan(k, 1e-3, 1.0, 1.0, 1.0), 1.0)


def test_jump_is_a_sharp_step():
    kc = 1 / 360.0
    k = np.array([kc / 1.2, kc * 1.2])
    lo, hi = cosmo.xi_jump(k, kc, 0.78)
    assert lo == pytest.approx(0.78, abs=1e-3)
    assert hi == pytest.approx(1.0, abs=1e-3)


def test_primordial_pk_reduces_to_power_law():
    k = np.logspace(-4, 0, 20)
    p = cosmo.primordial_pk(k, 2.1e-9, 0.965)
    assert np.allclose(p, 2.1e-9 * (k / cosmo.K_PIVOT) ** (0.965 - 1))
