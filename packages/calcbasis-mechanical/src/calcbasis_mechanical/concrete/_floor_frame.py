"""One floor of a frame: beams over several spans, with columns above and below that are fixed at their far ends."""

from __future__ import annotations

__all__ = ["floor_frame", "largest_sag"]


def floor_frame(
    spans: list[float], loads: list[float], beams: list[float], columns: list[float]
) -> tuple[list[tuple[float, float]], list[float]]:
    """Hogging moments at the left and right end of each beam, and the turn of each joint, by slope deflection.

    beams holds EI/l of each beam and columns the sum of 4·EI/h at each joint. loads are even loads per length.
    """
    size = len(spans) + 1
    fixed = [w * span**2 / 12.0 for w, span in zip(loads, spans, strict=True)]
    main, side, right = list(columns), [2.0 * k for k in beams], [0.0] * size
    for i, k in enumerate(beams):
        main[i] += 4.0 * k
        main[i + 1] += 4.0 * k
        right[i] += fixed[i]
        right[i + 1] -= fixed[i]
    for i in range(1, size):
        share = side[i - 1] / main[i - 1]
        main[i] -= share * side[i - 1]
        right[i] -= share * right[i - 1]
    turn = [0.0] * size
    turn[-1] = right[-1] / main[-1]
    for i in range(size - 2, -1, -1):
        turn[i] = (right[i] - side[i] * turn[i + 1]) / main[i]
    ends = [
        (
            fixed[i] - k * (4.0 * turn[i] + 2.0 * turn[i + 1]),
            fixed[i] + k * (2.0 * turn[i] + 4.0 * turn[i + 1]),
        )
        for i, k in enumerate(beams)
    ]
    return ends, turn


def largest_sag(span: float, load: float, left: float, right: float) -> float:
    """Largest sagging moment of a beam with an even load and hogging moments at its ends."""
    if load <= 0.0:
        return max(-left, -right)
    at = min(max(span / 2.0 + (left - right) / (load * span), 0.0), span)
    return (load * span / 2.0 + (left - right) / span) * at - load * at**2 / 2.0 - left
