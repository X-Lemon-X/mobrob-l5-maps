# Report: laboratory 5, occupancy grid map

### Authors

- Patryk Dudziński
- Jakub Staudt

## Overview

A ROS 2 node ([`mobrob_mapping`](../mobrob_mapping/)) builds an occupancy grid from laser scans
and the robot pose and publishes it on `/map` for `rviz2`. Both update versions are
implemented: beam-oriented and cell-oriented.

### Robot

All maps were made in simulation, in NVIDIA Isaac Sim, with the Nomad rover: a swerve-drive
robot with a 3D Livox Mid-360 lidar mounted ahead of its centre.

### Data flow

```
3D lidar (point cloud)
   │  pointcloud_to_laserscan: keep one height band → 2D scan
   ▼
2D scan + robot pose from TF (odometry + lidar offset)
   │  mapper node: update the grid in log-odds
   ▼
/map → rviz2
```

The scanner pose comes from TF, so the lidar's offset ahead of the robot centre is
included in every scan.

## Algorithms

### Log-odds

Each cell stores the log-odds of being occupied, $L = \ln \frac{p}{1-p}$. A scan updates a cell
by adding a value, and $L$ is clamped so the map can still change. For display, $L$ is turned
back into $p$; cells never seen are unknown.

### Inverse sensor model

| Cell | Added to $L$ |
|---|---|
| where the beam ended | $l_{occ} > 0$ (from `p_occ`) |
| that the beam passed through | $l_{free} < 0$ (from `p_free`) |
| anything else | nothing |

Readings closer than `range_min` (the robot's body) and `inf` readings (no return) carry no
data. Readings longer than `range_max` only clear cells, with no hit.

### Beam-oriented update

Walk along each beam as a line: the cells it passes are free, the cell where it ends is
occupied. Simple, but far from the robot the beams spread apart and leave gaps.

### Cell-oriented update

For each cell near the robot, find the beam closest in angle and compare the cell's distance
$r$ with that beam's reading $z$:

- $r \approx z$ → occupied
- $r < z$ → free
- $r > z$ → unchanged (behind the obstacle)

Each beam now covers a wedge that widens with distance, so there are no gaps.

## Results

### Beam-oriented update

![Map from the beam-oriented update](beam.png)

### Cell-oriented update

![Map from the cell-oriented update](cell.png)

Both maps show practically the same map with sharp walls. The differences:

- **Edges:** where the beams reach `range_max`, the beam map has a ragged edge and the cell map
  a smooth arc.
- **Streaks:** the beam map has thin lines left by single beams; the cell map almost none.
- **Partly seen areas** behind openings are more filled in the cell map.

Both maps are from the simulation, not from the laboratory.

## Conclusions

- Log-odds turn the probability update into a simple addition per cell.
- The beam-oriented update is the simplest, but it leaves gaps between beams far from the
  robot.
- The cell-oriented update covers the whole field of view without gaps and gives cleaner maps.
- In the simulation the odometry is exact; on the real robot drift will distort the map.
