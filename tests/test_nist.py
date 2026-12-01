import numpy as np
import pytest

from retrosignal import nist


def _fake_run(n, rng, p_click=1e-3, leak=0.0, drift=0.0):
    a = rng.integers(0, 2, n).astype(np.uint8)
    b = rng.integers(0, 2, n).astype(np.uint8)
    t = np.linspace(-1, 1, n)
    pc = p_click * (1 + drift * t) * (1 + 0.3 * a)  # outcome depends on own setting
    ao = rng.random(n) < pc
    bo = rng.random(n) < p_click
    if leak:  # forward leak: Alice's next setting copies her click with prob leak
        copy = ao[:-1] & (rng.random(n - 1) < leak)
        a[1:][copy] = 1
    if drift:  # common cause: RNG bias drifts with the click rate
        flip = rng.random(n) < drift * (t + 1) / 4
        a[flip] = 1
    return nist.Run(a, b, ao, bo, np.zeros(n, bool))


def test_cmh_null_is_standard_normal():
    rng = np.random.default_rng(0)
    zs = [
        nist.lagged(_fake_run(200_000, rng), "alice", "alice", 1, block=50_000).z for _ in range(60)
    ]
    assert abs(np.mean(zs)) < 0.35
    assert 0.7 < np.std(zs) < 1.3


def test_forward_leak_is_detected():
    rng = np.random.default_rng(1)
    r = _fake_run(2_000_000, rng, p_click=5e-3, leak=0.5)
    res = nist.lagged(r, "alice", "alice", 1)
    assert res.z > 5 and res.rd > 0


def test_time_strata_absorb_a_common_drift():
    rng = np.random.default_rng(2)
    r = _fake_run(2_000_000, rng, p_click=5e-3, drift=0.9)
    strat = nist.lagged(r, "alice", "alice", 5, block=100_000).z
    unstrat = nist.lagged(r, "alice", "alice", 5, block=10**9).z
    assert abs(strat) < 4 < abs(unstrat)


def test_current_setting_is_stratified_out():
    # Outcome depends on its own current setting; settings are i.i.d., so the
    # setting one step later is unrelated and the test stays null.
    rng = np.random.default_rng(3)
    r = _fake_run(2_000_000, rng, p_click=5e-3)
    assert abs(nist.lagged(r, "alice", "alice", 1).z) < 4
    # Positive control at lag 0: own setting vs own outcome, time strata only.
    blocks = np.arange(len(r.a_set)) // nist.BLOCK
    assert nist.cmh(r.a_out, r.a_set, blocks).z > 5


def test_coincidences_peak_at_zero_lag():
    rng = np.random.default_rng(4)
    n = 500_000
    x = rng.random(n) < 0.01
    r = nist.Run(np.zeros(n, np.uint8), np.zeros(n, np.uint8), x, x.copy(), np.zeros(n, bool))
    c = nist.coincidence_by_lag(r)
    assert c[0] > 50 * max(c[-1], c[1], 1)


def test_table_reproduces_layout():
    run = nist.Run(
        np.array([0, 0, 1, 1], np.uint8),
        np.array([0, 1, 0, 1], np.uint8),
        np.array([1, 0, 1, 0], bool),
        np.array([1, 1, 0, 0], bool),
        np.zeros(4, bool),
    )
    t = nist.table(run)
    assert t.sum() == 4 and t[0, 0] == 1 and t[1, 2] == 1 and t[2, 1] == 1 and t[3, 3] == 1


@pytest.mark.parametrize("slots, mask", [([1], 1), ([4, 5, 6, 7, 8], 0b11111000)])
def test_slot_mask(slots, mask):
    assert nist.slot_mask(slots) == mask
