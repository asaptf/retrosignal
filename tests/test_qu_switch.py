import itertools
from pathlib import Path

import numpy as np

from retrosignal import qu_switch as qs

N = 6400
R = (0, 1)


def _model(rng, leak=0.0):
    """Hidden-variable no-signalling model; leak makes P(b|y) depend on x1."""
    pb = rng.uniform(0.2, 0.8, size=(2, 2))  # [lam, y]
    pac = rng.dirichlet(np.ones(8), size=(2, 2, 2, 2))  # [lam, x1, x2, z] -> (a1 a2 c)
    p = np.zeros((2,) * 8)
    for x1, x2, y, z in itertools.product(R, repeat=4):
        for lam in R:
            b1 = np.clip(pb[lam, y] + leak * (x1 - 0.5), 0, 1)
            joint = np.einsum("b,k->kb", [1 - b1, b1], pac[lam, x1, x2, z]).reshape(2, 2, 2, 2)
            p[x1, x2, y, z] += 0.5 * joint.transpose(0, 1, 3, 2)  # (a1 a2 c b) -> (a1 a2 b c)
    return p


def _sample(p, rng):
    obs = np.zeros_like(p)
    for s in itertools.product(R, repeat=4):
        obs[s] = rng.multinomial(N, p[s].ravel()).reshape(2, 2, 2, 2) / N
    sd = np.sqrt(obs * (1 - obs) / N)
    return obs, sd


def test_model_is_normalised_and_no_signalling():
    p = _model(np.random.default_rng(0))
    assert np.allclose(p.sum(axis=(4, 5, 6, 7)), 1)
    pb = p.sum(axis=(4, 5, 7))  # [x1,x2,y,z,b]
    assert np.allclose(pb, pb[0, 0, :, 0][None, None, :, None])
    pac = p.sum(axis=6)
    assert np.allclose(pac[:, :, 0], pac[:, :, 1])


def test_inferred_n_matches_binomial_sd():
    rng = np.random.default_rng(1)
    obs, sd = _sample(_model(rng), rng)
    _, n = qs.counts(obs, sd)
    assert np.allclose(n, N, rtol=0.02)


def test_null_false_positive_rate():
    rng = np.random.default_rng(2)
    ps = []
    for _ in range(40):
        obs, sd = _sample(_model(rng), rng)
        c, _ = qs.counts(obs, sd)
        ps += [t.p for t in qs.t1(c) + qs.t2(c)]
    ps = np.array(ps)
    assert 0.35 < np.mean(ps) < 0.65  # roughly uniform
    assert np.mean(ps < 0.005) < 0.02


def test_bob_signalling_is_detected():
    rng = np.random.default_rng(3)
    obs, sd = _sample(_model(rng, leak=0.05), rng)
    c, _ = qs.counts(obs, sd)
    assert min(t.p for t in qs.t1(c)) < 1e-6
    assert all(t.p > 1e-4 for t in qs.t2(c))


def test_loader_and_vbc_terms_on_published_tables():
    data = Path(__file__).resolve().parents[1] / "data" / "qu_switch"
    p, sd = qs.load(data)
    terms = qs.vbc_terms(p)
    assert np.allclose(terms, (0.4846, 0.4895, 0.8348), atol=6e-5)
    assert sum(terms) > 1.75


def test_nearest_no_signalling_is_zero_on_an_exact_model():
    p = _model(np.random.default_rng(4))
    eps, vbc, near = qs.nearest_no_signalling(p)
    assert eps < 1e-7
    assert np.isclose(vbc, qs.vbc_weights() @ p.ravel(), atol=1e-6)
    assert vbc <= 1.75 + 1e-9  # a no-signalling model with definite order obeys the bound


def test_vbc_weights_match_terms():
    p = _model(np.random.default_rng(6))
    assert np.isclose(qs.vbc_weights() @ p.ravel(), sum(qs.vbc_terms(p)))
