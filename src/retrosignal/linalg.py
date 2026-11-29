"""Small, dependency-light linear-algebra helpers for one- and two-qubit work.

Conventions: tensor products are ordered (first, second), so ``kron(a, b)``
acts on a two-part system whose first factor is ``a``. All operators are
dense ``numpy`` arrays with ``complex128`` entries.
"""

from __future__ import annotations

import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.array([[1, 0], [0, -1]], dtype=complex)
H = np.array([[1, 1], [1, -1]], dtype=complex) / np.sqrt(2)

KET0 = np.array([1, 0], dtype=complex)
KET1 = np.array([0, 1], dtype=complex)
P0 = np.outer(KET0, KET0.conj())
P1 = np.outer(KET1, KET1.conj())


def rx(phi: float) -> np.ndarray:
    """Rotation exp(-i phi X / 2)."""
    return np.cos(phi / 2) * I2 - 1j * np.sin(phi / 2) * X


def ry(theta: float) -> np.ndarray:
    """Rotation exp(-i theta Y / 2)."""
    return np.cos(theta / 2) * I2 - 1j * np.sin(theta / 2) * Y


def controlled(u: np.ndarray) -> np.ndarray:
    """|0><0| (x) I + |1><1| (x) u, control on the first factor."""
    return np.kron(P0, np.eye(u.shape[0])) + np.kron(P1, u)


def density(ket: np.ndarray) -> np.ndarray:
    """Pure-state density matrix |ket><ket|."""
    ket = np.asarray(ket, dtype=complex)
    return np.outer(ket, ket.conj())


def trace_out_first(op: np.ndarray, dims: tuple[int, int]) -> np.ndarray:
    """Reduced operator on the second factor."""
    d0, d1 = dims
    return np.einsum("aiaj->ij", op.reshape(d0, d1, d0, d1))


def trace_out_second(op: np.ndarray, dims: tuple[int, int]) -> np.ndarray:
    """Reduced operator on the first factor."""
    d0, d1 = dims
    return np.einsum("iaja->ij", op.reshape(d0, d1, d0, d1))


def is_unitary(u: np.ndarray, atol: float = 1e-10) -> bool:
    return np.allclose(u.conj().T @ u, np.eye(u.shape[0]), atol=atol)


def random_unitary(d: int, rng: np.random.Generator) -> np.ndarray:
    """Haar-random unitary via QR of a complex Ginibre matrix."""
    z = (rng.standard_normal((d, d)) + 1j * rng.standard_normal((d, d))) / np.sqrt(2)
    q, r = np.linalg.qr(z)
    phases = np.diag(r) / np.abs(np.diag(r))
    return q * phases


def trace_distance(a: np.ndarray, b: np.ndarray) -> float:
    """(1/2) || a - b ||_1 for Hermitian a, b."""
    eig = np.linalg.eigvalsh(a - b)
    return float(0.5 * np.sum(np.abs(eig)))
