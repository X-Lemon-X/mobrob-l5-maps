"""Cell-oriented update: every cell within reach finds the beam that covers it.

This is the inverse range sensor model from Thrun et al., Probabilistic Robotics (ch. 9).
Each beam owns the cells whose bearing is closest to it, a wedge that widens with distance,
so far from the robot there are no gaps between beams. For a cell at distance r under a
beam that measured z:
    r inside the hit band |r - z| <= thickness / 2   -> occupied
    r before the end of the beam                     -> free
    r behind the hit, or the beam has no data        -> not changed
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from mobrob_mapping.occupancy_grid import OccupancyGrid, Scan

FULL_TURN = 2.0 * np.pi
CELL_CENTRE = 0.5  # a cell's centre is half a cell from its corner


def cell_oriented_cells(grid: OccupancyGrid, scan: Scan) -> tuple[np.ndarray, np.ndarray]:
    """Flat indices of the free cells and of the occupied cells for one scan."""
    x, y, yaw = scan.pose
    cells, xs, ys = _cells_in_reach(grid, x, y)
    beams, is_in_view = _covering_beams(np.arctan2(ys - y, xs - x) - yaw, scan)
    cells, beams = cells[is_in_view], beams[is_in_view]
    distances = np.hypot(xs[is_in_view] - x, ys[is_in_view] - y)

    lengths, ends_in_hit = grid.beam_lengths(scan.ranges, scan.range_min)
    is_in_hit_band = np.abs(distances - scan.ranges[beams]) <= grid.config.hit_thickness_m / 2.0
    is_hit = ends_in_hit[beams] & is_in_hit_band
    is_free = (distances < lengths[beams]) & ~is_hit
    return cells[is_free], cells[is_hit]


def _cells_in_reach(grid: OccupancyGrid, x: float, y: float) -> tuple[np.ndarray, ...]:
    """Cells of the square of half side range_max around (x, y), clipped to the map.

    Returns the flat index and the world x, y of each cell's centre.
    """
    cols, rows = np.meshgrid(_index_span(grid, x), _index_span(grid, y))
    xs = grid.origin + (cols + CELL_CENTRE) * grid.resolution
    ys = grid.origin + (rows + CELL_CENTRE) * grid.resolution
    return (rows * grid.cells_per_side + cols).ravel(), xs.ravel(), ys.ravel()


def _index_span(grid: OccupancyGrid, centre: float) -> np.ndarray:
    """Cell indices along one axis that lie within range_max of centre."""
    reach = grid.config.range_max
    first = int(np.floor((centre - reach - grid.origin) / grid.resolution))
    last = int(np.floor((centre + reach - grid.origin) / grid.resolution)) + 1
    return np.arange(max(first, 0), min(last, grid.cells_per_side))


def _covering_beams(bearings: np.ndarray, scan: Scan) -> tuple[np.ndarray, np.ndarray]:
    """Nearest beam for each bearing (relative to the scanner's heading).

    Bearings are counted from angle_min and wrapped to one turn, so a full 360 deg scan has
    no seam. A cell is in view when its nearest beam exists in this scan.
    """
    beams_per_turn = round(FULL_TURN / scan.angle_increment)
    steps = np.rint(((bearings - scan.angle_min) % FULL_TURN) / scan.angle_increment)
    beams = steps.astype(np.intp) % beams_per_turn
    return beams, beams < len(scan.ranges)
