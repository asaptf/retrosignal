import numpy as np
import pytest

from retrosignal import protocol
from retrosignal.protocol import Event, Preregistration, Trial


def test_commitment_round_trip_and_binding():
    digest, salt = protocol.commit(1)
    assert protocol.verify(digest, 1, salt)
    assert not protocol.verify(digest, 0, salt)


def test_preregistration_digest_is_stable_and_sensitive():
    a = Preregistration(n_attempts=1000)
    assert a.digest() == Preregistration(n_attempts=1000).digest()
    assert a.digest() != Preregistration(n_attempts=1001).digest()


def test_null_campaign_is_not_significant():
    rng = np.random.default_rng(1)
    trials = protocol.simulate_campaign(5000, rng)
    res = protocol.analyse(trials, Preregistration(n_attempts=5000))
    assert res.invalid == 0
    assert not res.significant


def test_forward_leak_through_the_trigger_is_detected():
    rng = np.random.default_rng(2)
    n = 5000
    trials = protocol.simulate_campaign(n, rng, leak=0.05)  # expected z ~ 7
    res = protocol.analyse(trials, Preregistration(n_attempts=n))
    assert res.significant


def test_matched_marginal_biases_fool_the_hit_rate_but_not_the_association_test():
    rng = np.random.default_rng(12)
    n = 40_000
    trials = protocol.simulate_campaign(n, rng, guess_bias=0.1, qrng_bias=0.1)
    res = protocol.analyse(trials, Preregistration(n_attempts=n))
    assert protocol.p_to_sigma(res.naive_hit_p) > 5  # hit rate 0.52
    assert not res.significant


def test_out_of_order_attempt_is_imputed_as_a_miss():
    rng = np.random.default_rng(3)
    trials = protocol.simulate_campaign(100, rng)
    trials[10].events = [Event.QRNG_DRAW, *[e for e in trials[10].events if e != Event.QRNG_DRAW]]
    assert not trials[10].valid()
    res = protocol.analyse(trials, Preregistration(n_attempts=100))
    assert res.invalid == 1
    assert res.n == 100


def test_invalidating_misses_cannot_manufacture_a_signal():
    rng = np.random.default_rng(4)
    n = 4000
    trials = protocol.simulate_campaign(n, rng)
    for t in trials:
        if t.guess != t.bit:
            t.qrng_ok = False  # an experimenter "discarding" every miss
    res = protocol.analyse(trials, Preregistration(n_attempts=n))
    assert res.invalid > n // 3
    assert not res.significant


def _campaign_from_cells(cells: dict[tuple[int, int], int], invalidate: set) -> list[Trial]:
    trials, i = [], 0
    for (g, b), n in cells.items():
        for _ in range(n):
            t = Trial(i, guess=g, bit=b, events=list(protocol.REQUIRED_ORDER))
            t.digest, t.salt = protocol.commit(g, salt=bytes(16))
            t.qrng_ok = (g, b) not in invalidate
            trials.append(t)
            i += 1
    return trials


@pytest.mark.parametrize("cell", [(1, 0), (0, 1)])
def test_invalidating_one_kind_of_miss_cannot_manufacture_a_signal(cell):
    # Independent data, exactly 50% hits. A fixed imputation rule (e.g. split
    # invalid attempts evenly between the two kinds of miss) turns this into a
    # >6 sigma "discovery"; the worst-case rule must not.
    cells = {(1, 1): 2500, (1, 0): 2500, (0, 1): 2500, (0, 0): 2500}
    trials = _campaign_from_cells(cells, invalidate={cell})
    res = protocol.analyse(trials, Preregistration(n_attempts=10_000))
    assert res.invalid == 2500
    assert not res.significant
    assert res.p_value > 0.4


def test_worst_case_imputation_matches_brute_force():
    rng = np.random.default_rng(21)
    for _ in range(40):
        valid = rng.integers(0, 40, size=(2, 2))
        k = int(rng.integers(0, 12))
        _, p = protocol.worst_case_imputation(valid, k)
        brute = max(
            protocol._fisher_greater(valid + np.array([[a, b], [c, k - a - b - c]]))
            for a in range(k + 1)
            for b in range(k + 1 - a)
            for c in range(k + 1 - a - b)
        )
        assert p == pytest.approx(brute, rel=1e-9, abs=1e-15)


@pytest.mark.parametrize("mutate", ["drop", "duplicate", "extra"])
def test_attempt_set_must_match_the_schedule(mutate):
    rng = np.random.default_rng(5)
    trials = protocol.simulate_campaign(50, rng)
    if mutate == "drop":
        trials = trials[:-1]
    elif mutate == "duplicate":
        trials[-1].index = 0
    else:
        trials.append(Trial(50))
    with pytest.raises(ValueError, match="cannot be scored"):
        protocol.analyse(trials, Preregistration(n_attempts=50))


def test_tampered_reveal_is_invalid():
    rng = np.random.default_rng(6)
    trials = protocol.simulate_campaign(10, rng)
    trials[0].guess = 1 - trials[0].guess
    assert not trials[0].valid()


def test_sigma_round_trip():
    assert protocol.p_to_sigma(protocol.sigma_to_p(5.0)) == pytest.approx(5.0)
    assert protocol.sigma_to_p(5.0) == pytest.approx(2.87e-7, rel=0.01)


def test_design_numbers():
    leak = 1e-3
    n50 = protocol.trials_for_expected_z(leak)
    n80 = protocol.trials_for_power(leak, 0.8)
    assert n50 == pytest.approx(6.25e6)
    assert n80 == pytest.approx(8.53e6, rel=0.01)
    assert protocol.power(int(n50), leak) == pytest.approx(0.5, abs=0.02)
    assert protocol.power(int(n80), leak) == pytest.approx(0.8, abs=0.02)


def test_optional_stopping_inflates_false_positives():
    rng = np.random.default_rng(9)
    one = protocol.optional_stopping_fpr(2000, 1, 1.645, 4000, rng)
    many = protocol.optional_stopping_fpr(2000, 20, 1.645, 4000, rng)
    assert one == pytest.approx(0.05, abs=0.015)
    assert many > 2 * one
