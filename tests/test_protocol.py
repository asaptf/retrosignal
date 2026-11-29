import numpy as np
import pytest

from retrosignal import protocol
from retrosignal.protocol import Event, Preregistration


def test_commitment_round_trip_and_binding():
    digest, salt = protocol.commit(1)
    assert protocol.verify(digest, 1, salt)
    assert not protocol.verify(digest, 0, salt)


def test_preregistration_digest_is_stable_and_sensitive():
    a = Preregistration(n_trials=1000)
    assert a.digest() == Preregistration(n_trials=1000).digest()
    assert a.digest() != Preregistration(n_trials=1001).digest()


def test_null_campaign_is_not_significant():
    rng = np.random.default_rng(1)
    trials = protocol.simulate_campaign(5000, rng)
    res = protocol.analyse(trials, Preregistration(n_trials=5000))
    assert res.rejected_trials == 0
    assert not res.significant


def test_injected_leak_is_detected():
    rng = np.random.default_rng(2)
    n = 5000
    trials = protocol.simulate_campaign(n, rng, leak=0.05)  # expected z = 2*0.05*sqrt(5000) ~ 7
    res = protocol.analyse(trials, Preregistration(n_trials=n))
    assert res.significant


def test_out_of_order_trial_is_rejected_and_blocks_scoring():
    rng = np.random.default_rng(3)
    trials = protocol.simulate_campaign(100, rng)
    trials[10].events = [Event.QRNG_DRAW, *[e for e in trials[10].events if e != Event.QRNG_DRAW]]
    assert not trials[10].valid()
    with pytest.raises(ValueError, match="cannot be scored"):
        protocol.analyse(trials, Preregistration(n_trials=100))


def test_tampered_reveal_is_rejected():
    rng = np.random.default_rng(4)
    trials = protocol.simulate_campaign(10, rng)
    trials[0].guess = 1 - trials[0].guess
    assert not trials[0].valid()


def test_sigma_round_trip():
    assert protocol.p_to_sigma(protocol.sigma_to_p(5.0)) == pytest.approx(5.0)
    assert protocol.sigma_to_p(5.0) == pytest.approx(2.87e-7, rel=0.01)


def test_power_and_trials_per_bit_are_consistent():
    leak = 1e-3
    n = protocol.trials_per_bit(leak)
    assert n == pytest.approx(6.25e6)
    assert protocol.power(int(n), leak) == pytest.approx(0.5, abs=0.02)


def test_optional_stopping_inflates_false_positives():
    rng = np.random.default_rng(9)
    one = protocol.optional_stopping_fpr(2000, 1, 1.645, 4000, rng)
    many = protocol.optional_stopping_fpr(2000, 20, 1.645, 4000, rng)
    assert one == pytest.approx(0.05, abs=0.015)
    assert many > 2 * one
