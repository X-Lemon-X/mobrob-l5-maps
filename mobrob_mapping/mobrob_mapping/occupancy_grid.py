"""Log-odds occupancy grid with a beam-oriented inverse sensor model. No ROS here.

Each cell stores L = log(p / (1 - p)). A binary Bayes filter then becomes a sum:
cells a beam passed through get l_free, the cell where it ended gets l_occ.
"""

from dataclasses import dataclass

import numpy as np

UNKNOWN = -1  # nav_msgs/OccupancyGrid value for "never observed"
PERCENT = 100  # nav_msgs/OccupancyGrid scale: 0 = free, 100 = occupied
SAMPLES_PER_CELL = 2  # ray samples per cell; 2 keeps a diagonal ray from skipping cells


@dataclass(frozen=True)
class GridConfig:
    size_m: float = 60.0  # square map side, centred on the map frame origin
    resolution: float = 0.05  # m per cell
    p_occ: float = 0.7  # P(occupied) for the cell where a beam ended
    p_free: float = 0.35  # P(occupied) for a cell a beam passed through
    clamp: float = 5.0  # |L| limit, so the map can still change later
    range_max: float = 12.0  # m; longer readings only clear cells up to here
    free_on_no_return: bool = False  # inf reading: clear up to range_max, or ignore the beam


def log_odds(probability: float) -> float:
    return float(np.log(probability / (1.0 - probability)))


class OccupancyGrid:
    def __init__(self, config: GridConfig) -> None:
        self.config = config
        self.resolution = config.resolution
        self.cells_per_side = round(config.size_m / config.resolution)
        self.origin = -config.size_m / 2.0  # world x and y of the corner of cell (0, 0)
        self.log_odds = np.zeros((self.cells_per_side, self.cells_per_side), np.float32)
        self._flat = self.log_odds.reshape(-1)  # view: indexed by row * side + col
        self._l_occ = log_odds(config.p_occ)
        self._l_free = log_odds(config.p_free)
        step = config.resolution / SAMPLES_PER_CELL
        self._sample_distances = np.arange(0.0, config.range_max, step, dtype=np.float32)
        self._no_return_length = config.range_max if config.free_on_no_return else 0.0

    def update_beams(self, pose: tuple, angles: np.ndarray, ranges: np.ndarray, range_min: float):
        """One scan. pose = (x, y, yaw) of the scanner in the map frame."""
        x, y, yaw = pose
        beam_angles = yaw + angles
        is_reading = np.isfinite(ranges) & (ranges >= range_min)
        is_hit = is_reading & (ranges <= self.config.range_max)
        lengths = np.where(is_reading, np.minimum(ranges, self.config.range_max), 0.0)
        lengths[~np.isfinite(ranges)] = self._no_return_length

        hit_cells = self._cells(
            x + ranges[is_hit] * np.cos(beam_angles[is_hit]),
            y + ranges[is_hit] * np.sin(beam_angles[is_hit]),
        )
        free_cells = np.setdiff1d(
            self._cells_along_beams(x, y, beam_angles, lengths), hit_cells, assume_unique=True
        )
        self._flat[free_cells] += self._l_free
        self._flat[hit_cells] += self._l_occ
        np.clip(self.log_odds, -self.config.clamp, self.config.clamp, out=self.log_odds)

    def to_occupancy_percent(self) -> np.ndarray:
        """Row-major int8 grid: 0..100 = P(occupied) in %, -1 = unknown."""
        probability = 1.0 / (1.0 + np.exp(-self.log_odds))
        percent = np.rint(probability * PERCENT).astype(np.int8)
        return np.where(self.log_odds == 0.0, UNKNOWN, percent).astype(np.int8)

    def _cells_along_beams(self, x, y, beam_angles, lengths) -> np.ndarray:
        """All beams at once: a beams x samples table of points, kept where before the end."""
        distances = self._sample_distances[np.newaxis, :]
        is_before_end = distances < lengths[:, np.newaxis]
        xs = x + distances * np.cos(beam_angles)[:, np.newaxis]
        ys = y + distances * np.sin(beam_angles)[:, np.newaxis]
        return self._cells(xs[is_before_end], ys[is_before_end])

    def _cells(self, xs: np.ndarray, ys: np.ndarray) -> np.ndarray:
        """World points -> unique flat cell indices; points outside the map are dropped."""
        cols = np.floor((xs - self.origin) / self.resolution).astype(np.intp)
        rows = np.floor((ys - self.origin) / self.resolution).astype(np.intp)
        side = self.cells_per_side
        is_inside = (cols >= 0) & (cols < side) & (rows >= 0) & (rows < side)
        return np.unique(rows[is_inside] * side + cols[is_inside])
