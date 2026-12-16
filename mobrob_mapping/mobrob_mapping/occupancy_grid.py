"""Log-odds occupancy grid and the beam-oriented update. No ROS here.

Each cell stores L = log(p / (1 - p)). A binary Bayes filter then becomes a sum:
cells a beam passed through get l_free, the cell where it ended gets l_occ.
The cell-oriented update is in cell_update.py; update_mode picks one of the two.
"""

from dataclasses import dataclass

import numpy as np

from mobrob_mapping.cell_update import cell_oriented_cells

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
    update_mode: str = "beam"  # "beam": walk along each beam; "cell": each cell finds its beam
    hit_thickness_m: float = 0.05  # cell mode: depth of the occupied band at the measured range


@dataclass(frozen=True)
class Scan:
    """One laser scan; pose = (x, y, yaw) of the scanner in the map frame."""

    pose: tuple[float, float, float]
    angle_min: float
    angle_increment: float
    ranges: np.ndarray
    range_min: float

    @property
    def angles(self) -> np.ndarray:
        return self.angle_min + np.arange(len(self.ranges)) * self.angle_increment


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
        self._find_cells = self._pick_update(config.update_mode)

    def update(self, scan: Scan) -> None:
        """One scan: free cells get l_free, occupied cells get l_occ, then clamp."""
        free_cells, hit_cells = self._find_cells(scan)
        self._flat[free_cells] += self._l_free
        self._flat[hit_cells] += self._l_occ
        np.clip(self.log_odds, -self.config.clamp, self.config.clamp, out=self.log_odds)

    def beam_lengths(self, ranges: np.ndarray, range_min: float) -> tuple[np.ndarray, np.ndarray]:
        """Per beam: how far it clears cells, and whether it ends in a hit. Both updates use it."""
        range_max = self.config.range_max
        is_reading = np.isfinite(ranges) & (ranges >= range_min)
        is_no_return = ~np.isfinite(ranges)
        ends_in_hit = is_reading & (ranges <= range_max)
        lengths = np.select(
            [is_reading, is_no_return],
            [np.minimum(ranges, range_max), self._no_return_length],
            default=0.0,  # shorter than range_min: the robot's own body, no data
        )
        return lengths, ends_in_hit

    def to_occupancy_percent(self) -> np.ndarray:
        """Row-major int8 grid: 0..100 = P(occupied) in %, -1 = unknown."""
        probability = 1.0 / (1.0 + np.exp(-self.log_odds))
        percent = np.rint(probability * PERCENT).astype(np.int8)
        return np.where(self.log_odds == 0.0, UNKNOWN, percent).astype(np.int8)

    def _pick_update(self, mode: str):
        updates = {
            "beam": self._beam_oriented_cells,
            "cell": lambda scan: cell_oriented_cells(self, scan),
        }
        if mode not in updates:
            raise ValueError(f"update_mode must be one of {sorted(updates)}, got {mode!r}")
        return updates[mode]

    def _beam_oriented_cells(self, scan: Scan) -> tuple[np.ndarray, np.ndarray]:
        """Walk along each beam: cells before its end are free, the end cell is occupied."""
        x, y, yaw = scan.pose
        beam_angles = yaw + scan.angles
        lengths, ends_in_hit = self.beam_lengths(scan.ranges, scan.range_min)
        hit_ranges, hit_angles = scan.ranges[ends_in_hit], beam_angles[ends_in_hit]
        hit_cells = self._cells(
            x + hit_ranges * np.cos(hit_angles), y + hit_ranges * np.sin(hit_angles)
        )
        passed_cells = self._cells_along_beams(x, y, beam_angles, lengths)
        return np.setdiff1d(passed_cells, hit_cells, assume_unique=True), hit_cells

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
