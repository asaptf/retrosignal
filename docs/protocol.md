# Retro-signal protocol: pre-registration template

This is the template a real campaign fills in and publishes **before** any
data are taken. The SHA-256 digest of the completed JSON block (as produced by
`retrosignal.protocol.Preregistration.digest()`) goes to a public, timestamped
location first; the data go there afterwards.

The simulated version of everything below lives in
[`src/retrosignal/protocol.py`](../src/retrosignal/protocol.py) and is
exercised by [`tests/test_protocol.py`](../tests/test_protocol.py).

## 1. Hypotheses

- **H0 (null).** The receiver's committed guesses are independent of the
  sender's later QRNG bits: hit rate = 1/2.
- **H1 (one-sided).** Hit rate > 1/2.

## 2. Event order, enforced physically

```mermaid
sequenceDiagram
    autonumber
    participant R as Receiver
    participant L as Public ledger
    participant S as Sender + QRNG
    R->>R: record guess g, draw 32-byte salt s
    R->>L: publish SHA-256(s ‖ g)
    R-->>S: ordinary trigger (cable / radio)
    Note over S: QRNG may fire only after the trigger arrives
    S->>L: publish QRNG bit b
    R->>L: reveal (s, g)
    L->>L: verify hash, score g == b
```

The trigger makes the QRNG draw causally downstream of the commitment, so the
draw lies in the commitment's timelike future in **every** inertial frame.
No clock synchronisation is assumed.

## 3. Fixed before data

```json
{
  "n_trials": 0,
  "threshold_sigma": 5.0,
  "alternative": "greater",
  "analysis": "exact one-sided binomial test against p = 1/2",
  "stopping_rule": "fixed N; no interim looks",
  "notes": "QRNG model and serial; trigger channel; site coordinates; who holds the salts"
}
```

Choose `n_trials` from the effect size you want to be able to see:
`N = (5 / 2ε)²` trials give an *expected* z of 5 at hit rate `1/2 + ε`
(`retrosignal.protocol.trials_per_bit`). For 80 % power use
`retrosignal.protocol.power` instead.

## 4. Exclusions (decided now, applied blindly)

A trial is excluded, and **counted**, if any of these hold:

1. the revealed `(salt, guess)` does not reproduce the published digest;
2. the logged event order is not commit → trigger sent → trigger received →
   QRNG draw → reveal;
3. the QRNG self-test flagged the draw before the reveal.

If the number of valid trials differs from `n_trials`, the campaign is not
scored. It is reported as failed, with the exclusion counts.

## 5. Validation run (required before the real run)

On the real apparatus, with the real software:

- a **null run** with the trigger deliberately ignored must be non-significant;
- a **leak run**, in which the receiver is fed the future bit with a known
  probability `1/2 + ε_inject`, must reach the expected z within sampling error;
- a **tamper run**, with one reveal altered, must be rejected by the verifier.

## 6. What counts as a result

A crossing of the threshold is a **candidate**. It becomes a result only after
an independent group repeats the campaign with its own hardware and salts, and
after an audit of timing, cabling and software for paths by which the QRNG bit
could reach the receiver before the reveal. With prior odds of order 10⁻⁶,
a single one-sided 5σ crossing (p ≈ 2.9 × 10⁻⁷) is not decisive on its own.
