"""Selected original motion functions from Agent Sprite Forge rig_animate.py.
MIT, Copyright (c) 2026 0x0funky. See ../LICENSE and ../NOTICE.md.
Only imports and local exception declaration added; upstream function bodies retained.
"""
from bisect import bisect_right
from typing import Any, Callable, Sequence
import math
import numpy as np

class CodeArtError(ValueError):
    pass


def clip_times(frames: int, loop: bool) -> list[float]:
    """Sample times: loops t = i/n (no duplicated wrap frame), one-shots t = i/(n-1)."""
    if frames < 1:
        raise CodeArtError("a clip needs at least one frame")
    if loop:
        return [index / frames for index in range(frames)]
    return [index / (frames - 1) if frames > 1 else 0.0 for index in range(frames)]


def sample_keys(keys: Sequence[tuple[float, Any]], t: float, ease: Callable[[float], float], *,
                hold: bool = False) -> Any:
    """Value of sorted (t, value) keyframes at t. Before the first key the first value holds;
    between keys the segment is eased; `hold` (show, swap) keeps the last key's value."""
    index = bisect_right([key[0] for key in keys], t) - 1
    if index < 0:
        return keys[0][1]
    if hold or index >= len(keys) - 1:
        return keys[index][1]
    (t0, v0), (t1, v1) = keys[index], keys[index + 1]
    u = ease((t - t0) / (t1 - t0))
    if isinstance(v0, tuple):
        return tuple(a + (b - a) * u for a, b in zip(v0, v1))
    return v0 + (v1 - v0) * u


def translate(dx: float, dy: float) -> np.ndarray:
    return np.array([[1.0, 0.0, dx], [0.0, 1.0, dy], [0.0, 0.0, 1.0]])


def rotate(degrees: float, cx: float = 0.0, cy: float = 0.0) -> np.ndarray:
    angle = math.radians(degrees)
    c, s = math.cos(angle), math.sin(angle)
    return translate(cx, cy) @ np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]]) @ translate(-cx, -cy)


def apply(matrix: np.ndarray, point: Sequence[float]) -> tuple[float, float]:
    x, y = float(point[0]), float(point[1])
    return (float(matrix[0, 0] * x + matrix[0, 1] * y + matrix[0, 2]),
            float(matrix[1, 0] * x + matrix[1, 1] * y + matrix[1, 2]))


def matrix_angle(matrix: np.ndarray) -> float:
    """Rotation of a rotation-translation matrix, in degrees."""
    return math.degrees(math.atan2(matrix[1, 0], matrix[0, 0]))


def solve_two_bone(root: tuple[float, float], target: tuple[float, float], upper: float, lower: float,
                   side: float) -> tuple[float, float, tuple[float, float], float]:
    """World angles (radians) of the two bones reaching from `root` toward `target`.

    side > 0 bends the middle joint clockwise on screen from the root-target line (y down).
    Returns (upper angle, lower angle, reached end point, clamp): clamp is how far the
    target lay outside the reachable ring [|upper - lower|, upper + lower] (0 when reached)."""
    dx, dy = target[0] - root[0], target[1] - root[1]
    distance = math.hypot(dx, dy)
    longest, shortest = upper + lower, abs(upper - lower)
    clamp = 0.0
    if distance < 1e-12:
        dx, dy, distance = 0.0, 1.0, 0.0
    if distance > longest:
        clamp = distance - longest
        distance = longest
    elif distance < shortest:
        clamp = shortest - distance
        distance = shortest
    base = math.atan2(dy, dx)
    cosine = (upper * upper + distance * distance - lower * lower) / (2.0 * upper * distance) if distance else 1.0
    bend = math.acos(min(1.0, max(-1.0, cosine)))
    first = base + (1.0 if side > 0 else -1.0) * bend
    middle = (root[0] + upper * math.cos(first), root[1] + upper * math.sin(first))
    end = (root[0] + distance * math.cos(base), root[1] + distance * math.sin(base)) if clamp else target
    second = math.atan2(end[1] - middle[1], end[0] - middle[0])
    return first, second, end, clamp
