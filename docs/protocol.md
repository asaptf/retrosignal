# Retro-signal protocol: pre-registration template

This is the template a real campaign fills in and publishes **before** any
data are taken. The SHA-256 digest of the completed JSON block (as produced by
`retrosignal.protocol.Preregistration.digest()`) goes to a public, timestamped
location first; the data go there afterwards.

The simulated version of everything below lives in
[`src/retrosignal/protocol.py`](../src/retrosignal/protocol.py) and is
exercised by [`tests/test_protocol.py`](../tests/test_protocol.py). The
simulation tests the scoring on synthetic event lists only; it says nothing
about whether a physical setup meets the requirements in section 2.

## 1. Hypotheses

- **H0 (null).** The receiver's committed guess `g` and the sender's later QRNG
  bit `b` are independent.
- **H1 (one-sided).** `g` and `b` are positively associated (more hits than
  independence predicts given the two margins).

The test is for association, not for a hit rate above 1/2: two sources biased
the same way produce more than 1/2 hits with no association at all.

## 2. Event order, enforced physically

```mermaid
sequenceDiagram
    autonumber
    participant R as Receiver
    participant L as Public ledger
    participant S as Sender + QRNG
    R->>R: record guess g, draw 32-byte salt s
    R->>L: publish SHA-256(s ‖ g)
    R-->>S: content-free trigger at a scheduled time
    Note over S: QRNG may fire only after the trigger arrives
    S->>L: publish QRNG bit b
    R->>L: reveal (s, g)
    L->>L: verify hash, record (g, b)
```

The trigger makes the QRNG draw causally downstream of the commitment, so the
draw lies in the commitment's timelike future in **every** inertial frame.
No clock synchronisation is assumed.

The trigger is also a channel from the receiver to the sender, so:

- its content and timing must not depend on the guess (pre-scheduled,
  identical every time);
- the stations must share no other path: power, network, timing reference,
  people who know the guess;
- the sender must not be able to sense the receiver's state, and no common
  cause may feed both the guess and the QRNG.

A correlation produced by any of these is forward influence, not a signal
from the future. The pipeline's validation leak is modelled on exactly this.

## 3. Fixed before data

```json
{
  "n_attempts": 0,
  "threshold_sigma": 5.0,
  "alternative": "greater",
  "analysis": "one-sided Fisher exact test of positive association between guess and bit; invalid attempts imputed as misses, split between the two kinds of miss so as to maximise the p-value (worst case for the alternative)",
  "stopping_rule": "fixed N; no interim looks",
  "notes": "QRNG model and serial; trigger channel; site coordinates; who holds the salts"
}
```

`n_attempts` is the number of **scheduled** attempts, indexed `0 .. N-1`.
Choose it from the effect size you want to be able to see. At hit rate
`1/2 + ε` with fair margins, `retrosignal.protocol.trials_for_expected_z(ε)`
gives about 50 % power and `trials_for_power(ε, 0.8)` gives 80 %
(8.53 × 10⁶ attempts at ε = 10⁻³). Check the final number against the exact
critical count.

## 4. Invalid attempts (decided now, applied blindly)

An attempt is invalid if any of these hold:

1. the revealed `(salt, guess)` does not reproduce the published digest;
2. the logged event order is not commit → trigger sent → trigger received →
   QRNG draw → bit published → reveal;
3. the QRNG health check for that draw failed (logged before the reveal).

Invalid attempts are **not dropped**. They are counted and imputed as misses,
split between `(g, b) = (1, 0)` and `(0, 1)` in whichever way gives the largest
p-value (`retrosignal.protocol.worst_case_imputation`). A fixed split is not
enough: invalidating only one kind of miss would shift the margins and could
turn independent data into a significant association. If the set of attempt
indices in the data differs from `0 .. N-1`, the campaign is not scored and is
reported as failed.

## 5. Validation run (required before the real run)

On the real apparatus, with the real software:

- a **null run** must be non-significant;
- a **leak run**, in which the sender's QRNG output is deliberately replaced by
  the guess with a known probability, must reach the expected z within
  sampling error;
- a **bias run**, with both the guess source and the QRNG deliberately biased
  the same way, must stay non-significant;
- a **tamper run**, with one reveal altered, must flag that attempt invalid.

## 6. What counts as a result

A crossing of the threshold is a **candidate**, not a result. A p-value says
how surprising the data would be if nothing were there, not how likely it is
that something is. A candidate becomes a result only after an independent
group repeats the campaign with its own hardware and salts, and after an audit
of timing, cabling, shared infrastructure and software for any path by which
information could pass between the stations.
