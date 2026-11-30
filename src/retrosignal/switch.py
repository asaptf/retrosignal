"""The quantum switch: two operations applied in an order set by a qubit.

With the control in |0> the target sees U then V; with |1>, V then U. For a
control in |+> the joint output is

    (|0> V U |psi> + |1> U V |psi>) / sqrt(2),

and measuring the control in the X basis gives

    P(+) = || (VU + UV) |psi> ||^2 / 4,    P(-) = || (VU - UV) |psi> ||^2 / 4.

So one use of each operation decides with certainty whether U and V commute
(P(+) = 1) or anticommute (P(-) = 1), a task no circuit with a fixed order of
single uses can do perfectly (Chiribella, PRA 86, 040301(R), 2012).

Two remarks keep this in proportion. A gate-model simulation of the switch
(below) applies controlled versions of U and V, i.e. each operation is used
twice, so it reproduces the statistics without realising indefinite order.
And the switch is causally non-separable but does not violate causal
inequalities (Araújo et al., NJP 17, 102001, 2015): nothing in it sends a
message to its own past. It appears in this repository only to illustrate
Route C of the paper.
"""

from __future__ import annotations

import numpy as np

from .linalg import KET0, KET1


def switch_output(u: np.ndarray, v: np.ndarray, psi: np.ndarray) -> np.ndarray:
    """Joint control (x) target state for a control prepared in |+>."""
    a = v @ u @ psi
    b = u @ v @ psi
    return (np.kron(KET0, a) + np.kron(KET1, b)) / np.sqrt(2)


def control_plus_probability(u: np.ndarray, v: np.ndarray, psi: np.ndarray) -> float:
    """P(control = +) after the switch."""
    s = (v @ u + u @ v) @ psi
    return float(np.real(np.vdot(s, s)) / 4)


def switch_circuit_simulation(u: np.ndarray, v: np.ndarray, psi: np.ndarray) -> float:
    """P(+) from a gate-model simulation of the switch.

    A circuit needs the two orders as two branches controlled by the qubit,
    i.e. controlled versions of U and V used once per branch, so each
    operation is used twice. Written here as the block operator
    |0><0| (x) VU + |1><1| (x) UV between Hadamards on the control. It returns
    the same P(+) as ``control_plus_probability``.
    """
    d = u.shape[0]
    h = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)
    block = np.zeros((2 * d, 2 * d), dtype=complex)
    block[:d, :d] = v @ u
    block[d:, d:] = u @ v
    state = np.kron(h @ KET0, psi)
    state = np.kron(h, np.eye(d)) @ (block @ state)
    return float(np.sum(np.abs(state[:d]) ** 2))
