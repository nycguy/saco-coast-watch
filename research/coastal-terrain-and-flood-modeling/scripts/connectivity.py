"""Small, deterministic static coastal-connectivity algorithms."""

from __future__ import annotations

import heapq
from collections import deque

import numpy as np


NEIGHBORS_4 = ((-1, 0), (1, 0), (0, -1), (0, 1))
NEIGHBORS_8 = NEIGHBORS_4 + ((-1, -1), (-1, 1), (1, -1), (1, 1))


def connected_inundation(
    elevation: np.ndarray,
    water_level: float,
    seed_mask: np.ndarray,
    connectivity: int = 4,
) -> np.ndarray:
    """Return cells reachable from water at or below ``water_level``.

    This is intentionally a bounded static model. It does not simulate flow,
    momentum, overtopping, culverts, drainage, wave setup or time. NoData and
    cells above the water level are barriers.
    """
    if elevation.shape != seed_mask.shape:
        raise ValueError("elevation and seed_mask must have the same shape")
    if connectivity not in (4, 8):
        raise ValueError("connectivity must be 4 or 8")
    valid = np.isfinite(elevation) & (elevation <= water_level)
    seeds = np.asarray(seed_mask, dtype=bool) & valid
    result = np.zeros(elevation.shape, dtype=bool)
    queue = deque(zip(*np.nonzero(seeds)))
    result[seeds] = True
    neighbors = NEIGHBORS_4 if connectivity == 4 else NEIGHBORS_8
    rows, cols = elevation.shape
    while queue:
        row, col = queue.popleft()
        for dr, dc in neighbors:
            rr, cc = row + dr, col + dc
            if 0 <= rr < rows and 0 <= cc < cols and valid[rr, cc] and not result[rr, cc]:
                result[rr, cc] = True
                queue.append((rr, cc))
    return result


def minimax_connection_threshold(
    elevation: np.ndarray,
    seed_mask: np.ndarray,
    connectivity: int = 4,
) -> np.ndarray:
    """Compute the minimum static water elevation needed to reach each cell.

    For each cell, the value is the minimum, over all paths from a seed, of
    the maximum elevation encountered on that path. This is a terrain
    connectivity threshold, not a water-surface forecast.
    """
    if elevation.shape != seed_mask.shape:
        raise ValueError("elevation and seed_mask must have the same shape")
    if connectivity not in (4, 8):
        raise ValueError("connectivity must be 4 or 8")
    valid = np.isfinite(elevation)
    threshold = np.full(elevation.shape, np.inf, dtype=float)
    heap: list[tuple[float, int, int]] = []
    for row, col in zip(*np.nonzero(np.asarray(seed_mask, dtype=bool) & valid)):
        value = float(elevation[row, col])
        if value < threshold[row, col]:
            threshold[row, col] = value
            heapq.heappush(heap, (value, int(row), int(col)))
    neighbors = NEIGHBORS_4 if connectivity == 4 else NEIGHBORS_8
    rows, cols = elevation.shape
    while heap:
        current, row, col = heapq.heappop(heap)
        if current != threshold[row, col]:
            continue
        for dr, dc in neighbors:
            rr, cc = row + dr, col + dc
            if 0 <= rr < rows and 0 <= cc < cols and valid[rr, cc]:
                candidate = max(current, float(elevation[rr, cc]))
                if candidate < threshold[rr, cc]:
                    threshold[rr, cc] = candidate
                    heapq.heappush(heap, (candidate, rr, cc))
    return threshold


def disconnected_low_areas(
    elevation: np.ndarray,
    water_level: float,
    connected: np.ndarray,
) -> np.ndarray:
    """Identify low, valid cells excluded from the connected result."""
    if elevation.shape != connected.shape:
        raise ValueError("elevation and connected must have the same shape")
    return np.isfinite(elevation) & (elevation <= water_level) & ~connected
