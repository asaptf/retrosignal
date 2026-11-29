"""The retro-signal protocol: commit, trigger, generate, reveal, analyse.

A trial asks whether a receiver can record a bit that predicts a bit chosen
*later*, in the receiver's timelike future, by a quantum random number
generator (QRNG) at the sender. The ordering is enforced physically, not by
clocks:

1. the receiver records a guess and publishes ``SHA-256(salt || guess)``;
2. the receiver emits an ordinary (light-speed or slower) trigger;
3. the sender draws the QRNG bit only after the trigger has arrived;
4. the receiver reveals ``(salt, guess)``; anyone can check the commitment;
5. hits are scored with a pre-registered one-sided binomial test.

Because the sender's draw is causally downstream of the trigger, and the
trigger is downstream of the commitment, the draw lies in the timelike future
of the commitment in every inertial frame.

This module simulates the protocol so the analysis pipeline can be validated
before any real experiment: it must reject the null at the stated rate, detect
an injected leak of known size, and refuse data whose event order is wrong.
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
    """Everything fixed before data are taken. Its hash is published first."""

    n_trials: int
    threshold_sigma: float = 5.0
    alternative: str = "greater"
    analysis: str = "exact one-sided binomial test against p = 1/2"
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
    REVEAL = "reveal"


REQUIRED_ORDER = [
    Event.COMMIT,
    Event.TRIGGER_SENT,
    Event.TRIGGER_RECEIVED,
    Event.QRNG_DRAW,
    Event.REVEAL,
]


@dataclass
class Trial:
    index: int
    digest: str = ""
    salt: bytes = b""
    guess: int | None = None
    bit: int | None = None
    events: list[Event] = field(default_factory=list)

    def ordered(self) -> bool:
        return self.events == REQUIRED_ORDER

    def valid(self) -> bool:
        return (
            self.ordered()
            and self.guess is not None
            and self.bit is not None
            and verify(self.digest, self.guess, self.salt)
        )


def simulate_campaign(
    n: int,
    rng: np.random.Generator,
    leak: float = 0.0,
) -> list[Trial]:
    """Simulate ``n`` trials.

    ``leak`` is an *injected* correlation used to validate the pipeline: the
    receiver's guess equals the future bit with probability ``1/2 + leak``.
    In a real experiment ``leak = 0`` is the null hypothesis; a non-zero value
    here stands for an unmodelled information path (timing side channel,
    shared seed, analysis bug) that the pipeline must be able to catch.
    """
    if not 0.0 <= leak <= 0.5:
        raise ValueError("leak must be in [0, 0.5]")
    future_bits = rng.integers(0, 2, size=n)
    trials = []
    for i in range(n):
        t = Trial(i)
        if rng.random() < 0.5 + leak:
            guess = int(future_bits[i])
        else:
            guess = int(1 - future_bits[i])
        t.digest, t.salt = commit(guess, salt=rng.bytes(16))
        t.events.append(Event.COMMIT)
        t.events.append(Event.TRIGGER_SENT)
        t.events.append(Event.TRIGGER_RECEIVED)
        t.bit = int(future_bits[i])
        t.events.append(Event.QRNG_DRAW)
        t.guess = guess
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
    p_value: float
    sigma: float
    significant: bool
    rejected_trials: int


def p_to_sigma(p: float) -> float:
    """One-sided Gaussian-equivalent significance."""
    return float(stats.norm.isf(p)) if p > 0 else float("inf")


def sigma_to_p(sigma: float) -> float:
    return float(stats.norm.sf(sigma))


def analyse(trials: list[Trial], prereg: Preregistration) -> Analysis:
    """Score a campaign exactly as pre-registered.

    Trials with a broken commitment or a wrong event order are *excluded and
    counted*, never silently repaired. If the number of valid trials differs
    from the pre-registered ``n_trials``, the analysis refuses to run.
    """
    valid = [t for t in trials if t.valid()]
    rejected = len(trials) - len(valid)
    if len(valid) != prereg.n_trials:
        raise ValueError(
            f"pre-registered {prereg.n_trials} trials, got {len(valid)} valid "
            f"({rejected} rejected); the campaign cannot be scored"
        )
    hits = sum(int(t.guess == t.bit) for t in valid)
    p = float(stats.binom.sf(hits - 1, len(valid), 0.5))
    sigma = p_to_sigma(p)
    return Analysis(len(valid), hits, p, sigma, sigma >= prereg.threshold_sigma, rejected)


# --------------------------------------------------------------------------
# Design calculations
# --------------------------------------------------------------------------


def power(n: int, leak: float, threshold_sigma: float = 5.0) -> float:
    """Normal-approximation power of the one-sided test at hit rate 1/2+leak."""
    p = 0.5 + leak
    mu = n * p
    sd = np.sqrt(n * p * (1 - p))
    k_crit = n / 2 + threshold_sigma * np.sqrt(n) / 2
    return float(stats.norm.sf((k_crit - mu) / sd))


def trials_per_bit(leak: float, threshold_sigma: float = 5.0) -> float:
    """Trials for the *expected* z to reach ``threshold_sigma``: (z / 2 leak)^2."""
    return (threshold_sigma / (2 * leak)) ** 2


def optional_stopping_fpr(
    n_max: int,
    looks: int,
    threshold_sigma: float,
    campaigns: int,
    rng: np.random.Generator,
) -> float:
    """False-positive rate when the null data are peeked at ``looks`` times.

    Each campaign is a fair-coin sequence (no effect at all). The analyst
    checks the running z at ``looks`` equally spaced points and stops at the
    first crossing of ``threshold_sigma``. With ``looks = 1`` this is the
    nominal one-sided rate; more looks inflate it. This is the failure mode
    behind many non-replicating "precognition" results.
    """
    checkpoints = np.linspace(n_max / looks, n_max, looks).astype(int)
    steps = rng.integers(0, 2, size=(campaigns, n_max), dtype=np.int8)
    hits = np.cumsum(steps, axis=1, dtype=np.int32)[:, checkpoints - 1]
    z = (hits - checkpoints / 2) / (np.sqrt(checkpoints) / 2)
    return float(np.mean(np.any(z >= threshold_sigma, axis=1)))
