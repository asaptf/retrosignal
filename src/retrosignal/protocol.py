"""The retro-signal protocol: commit, trigger, draw, publish, reveal, analyse.

A trial asks whether a receiver can record a bit that is correlated with a bit
drawn *later*, in the receiver's timelike future, by a quantum random number
generator (QRNG) at the sender. The ordering is enforced physically, not by
clocks:

1. the receiver records a guess and publishes ``SHA-256(salt || guess)``;
2. the receiver emits an ordinary, content-free trigger at a pre-scheduled
   time (its timing and content must not depend on the guess);
3. the sender draws the QRNG bit only after the trigger has arrived;
4. the sender publishes the bit;
5. the receiver reveals ``(salt, guess)``; anyone can check the commitment;
6. guess and bit are tested for positive association with a pre-registered
   one-sided Fisher exact test.

Because the draw is causally downstream of the trigger, and the trigger is
downstream of the commitment, the draw lies in the timelike future of the
commitment in every inertial frame.

The trigger is also a channel *from* the receiver *to* the sender. Ordinary
forward influence through it (or through any shared cause) can correlate guess
and bit without anything travelling to the past. The simulation's ``leak``
models exactly that, so the pipeline is validated against the artefact it is
most likely to meet.

This module only exercises the scoring on synthetic event lists. A physical
campaign additionally needs an authenticated, timestamped log of every
scheduled attempt (see ``docs/protocol.md``).
"""

from __future__ import annotations

import hashlib
import json
import secrets
from dataclasses import asdict, dataclass, field
from enum import StrEnum

import numpy as np
from scipy import stats

# --------------------------------------------------------------------------
# Commitments
# --------------------------------------------------------------------------


def commit(guess: int, salt: bytes | None = None) -> tuple[str, bytes]:
    """Return ``(hex digest, salt)`` for a single-bit commitment."""
    if guess not in (0, 1):
        raise ValueError("guess must be 0 or 1")
    salt = salt if salt is not None else secrets.token_bytes(32)
    digest = hashlib.sha256(salt + bytes([guess])).hexdigest()
    return digest, salt


def verify(digest: str, guess: int, salt: bytes) -> bool:
    return hashlib.sha256(salt + bytes([guess])).hexdigest() == digest


# --------------------------------------------------------------------------
# Pre-registration
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Preregistration:
    """Everything fixed before data are taken. Its hash is published first.

    ``n_attempts`` is the number of *scheduled* attempts, indexed 0..N-1.
    Every scheduled attempt is scored; none can be dropped.
    """

    n_attempts: int
    threshold_sigma: float = 5.0
    alternative: str = "greater"
    analysis: str = (
        "one-sided Fisher exact test of positive association between guess and bit; "
        "invalid attempts imputed as misses"
    )
    stopping_rule: str = "fixed N; no interim looks"
    notes: str = ""

    def digest(self) -> str:
        blob = json.dumps(asdict(self), sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()


# --------------------------------------------------------------------------
# Event log with causal ordering
# --------------------------------------------------------------------------


class Event(StrEnum):
    COMMIT = "commit"
    TRIGGER_SENT = "trigger_sent"
    TRIGGER_RECEIVED = "trigger_received"
    QRNG_DRAW = "qrng_draw"
    BIT_PUBLISHED = "bit_published"
    REVEAL = "reveal"


REQUIRED_ORDER = [
    Event.COMMIT,
    Event.TRIGGER_SENT,
    Event.TRIGGER_RECEIVED,
    Event.QRNG_DRAW,
    Event.BIT_PUBLISHED,
    Event.REVEAL,
]


@dataclass
class Trial:
    index: int
    digest: str = ""
    salt: bytes = b""
    guess: int | None = None
    bit: int | None = None
    qrng_ok: bool = True
    """QRNG health check for this draw, logged before the reveal."""
    events: list[Event] = field(default_factory=list)

    def ordered(self) -> bool:
        return self.events == REQUIRED_ORDER

    def valid(self) -> bool:
        return (
            self.ordered()
            and self.qrng_ok
            and self.guess is not None
            and self.bit is not None
            and verify(self.digest, self.guess, self.salt)
        )


def simulate_campaign(
    n: int,
    rng: np.random.Generator,
    leak: float = 0.0,
    guess_bias: float = 0.0,
    qrng_bias: float = 0.0,
) -> list[Trial]:
    """Simulate ``n`` scheduled attempts, with every draw made after its commit.

    ``leak``: forward influence through the trigger. With probability
    ``2 * leak`` the QRNG output is replaced by the receiver's guess, giving a
    hit rate of ``1/2 + leak`` for fair marginals. It is the injected artefact
    the pipeline must catch: a correlation produced without retrocausality.

    ``guess_bias`` / ``qrng_bias``: each side's marginal is
    ``P(1) = 1/2 + bias``. Two biases in the same direction raise the hit rate
    above 1/2 with guess and bit fully independent. The association test is
    immune to this; a naive hit-rate test is not.
    """
    if not 0.0 <= leak <= 0.5:
        raise ValueError("leak must be in [0, 0.5]")
    trials = []
    for i in range(n):
        t = Trial(i)
        t.guess = int(rng.random() < 0.5 + guess_bias)
        t.digest, t.salt = commit(t.guess, salt=rng.bytes(16))
        t.events.append(Event.COMMIT)
        t.events.append(Event.TRIGGER_SENT)
        t.events.append(Event.TRIGGER_RECEIVED)
        if rng.random() < 2 * leak:
            t.bit = t.guess
        else:
            t.bit = int(rng.random() < 0.5 + qrng_bias)
        t.events.append(Event.QRNG_DRAW)
        t.events.append(Event.BIT_PUBLISHED)
        t.events.append(Event.REVEAL)
        trials.append(t)
    return trials


# --------------------------------------------------------------------------
# Analysis
# --------------------------------------------------------------------------


@dataclass(frozen=True)
class Analysis:
    n: int
    hits: int
    invalid: int
    table: tuple[tuple[int, int], tuple[int, int]]
    """``[[g=1,b=1], [g=1,b=0]], [[g=0,b=1], [g=0,b=0]]`` after imputation."""
    p_value: float
    sigma: float
    significant: bool
    naive_hit_p: float
    """Binomial test of hits against 1/2. Descriptive only: biased marginals
    inflate it without any association."""


def p_to_sigma(p: float) -> float:
    """One-sided Gaussian-equivalent significance."""
    return float(stats.norm.isf(p)) if p > 0 else float("inf")


def sigma_to_p(sigma: float) -> float:
    return float(stats.norm.sf(sigma))


def analyse(trials: list[Trial], prereg: Preregistration) -> Analysis:
    """Score a campaign exactly as pre-registered.

    The attempt indices must be exactly ``0 .. n_attempts - 1``; otherwise the
    campaign is not scored. Invalid attempts (broken commitment, wrong event
    order, failed QRNG health check) are counted and imputed as misses,
    alternating ``(g, b) = (1, 0)`` and ``(0, 1)`` so the margins stay
    balanced. Imputation can only weaken a positive association, so
    invalidating inconvenient attempts cannot help the alternative.
    """
    indices = sorted(t.index for t in trials)
    if indices != list(range(prereg.n_attempts)):
        raise ValueError(
            f"expected attempts 0..{prereg.n_attempts - 1} exactly once each, got "
            f"{len(trials)} records; the campaign cannot be scored"
        )
    table = np.zeros((2, 2), dtype=np.int64)
    invalid = 0
    for t in trials:
        if t.valid():
            table[1 - t.guess, 1 - t.bit] += 1
        else:
            table[(0, 1) if invalid % 2 == 0 else (1, 0)] += 1
            invalid += 1
    hits = int(table[0, 0] + table[1, 1])
    n = int(table.sum())
    p = float(stats.fisher_exact(table, alternative="greater").pvalue)
    sigma = p_to_sigma(p)
    naive = float(stats.binom.sf(hits - 1, n, 0.5))
    return Analysis(
        n,
        hits,
        invalid,
        ((int(table[0, 0]), int(table[0, 1])), (int(table[1, 0]), int(table[1, 1]))),
        p,
        sigma,
        sigma >= prereg.threshold_sigma,
        naive,
    )


# --------------------------------------------------------------------------
# Design calculations (fair marginals, normal approximation)
# --------------------------------------------------------------------------


def power(n: int, leak: float, threshold_sigma: float = 5.0) -> float:
    """Power of a one-sided test at hit rate ``1/2 + leak``."""
    p = 0.5 + leak
    mu = n * p
    sd = np.sqrt(n * p * (1 - p))
    k_crit = n / 2 + threshold_sigma * np.sqrt(n) / 2
    return float(stats.norm.sf((k_crit - mu) / sd))


def trials_for_expected_z(leak: float, threshold_sigma: float = 5.0) -> float:
    """Trials at which the expected z equals the threshold: ``(z / 2 leak)^2``.

    This is the ~50 % power point, not a guarantee of detection.
    """
    return (threshold_sigma / (2 * leak)) ** 2


def trials_for_power(leak: float, target: float = 0.8, threshold_sigma: float = 5.0) -> float:
    """Trials for power ``target``: ``((z_alpha + z_beta) / 2 leak)^2``."""
    z_beta = float(stats.norm.isf(1 - target))
    return ((threshold_sigma + z_beta) / (2 * leak)) ** 2


def optional_stopping_fpr(
    n_max: int,
    looks: int,
    threshold_sigma: float,
    campaigns: int,
    rng: np.random.Generator,
) -> float:
    """False-positive rate when null data are peeked at ``looks`` times.

    Each campaign is a fair-coin sequence (no effect at all). The analyst
    computes the normal score ``z = (hits - n/2) / (sqrt(n)/2)`` at ``looks``
    equally spaced points, the last being the final analysis, and stops at the
    first crossing of ``threshold_sigma``. With ``looks = 1`` this is close to
    the nominal one-sided rate; more looks inflate it. (Repeated *exact*
    binomial tests would need their own calibration because of discreteness.)
    """
    checkpoints = np.linspace(n_max / looks, n_max, looks).astype(int)
    steps = rng.integers(0, 2, size=(campaigns, n_max), dtype=np.int8)
    hits = np.cumsum(steps, axis=1, dtype=np.int32)[:, checkpoints - 1]
    z = (hits - checkpoints / 2) / (np.sqrt(checkpoints) / 2)
    return float(np.mean(np.any(z >= threshold_sigma, axis=1)))
