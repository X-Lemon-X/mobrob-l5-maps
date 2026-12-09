# 0001 Occupancy grid mapping node

Status: draft · Date: 2026-12-09

## Problem
The [assignment](../knowledge/assignment.md) asks for a log-odds occupancy
grid built from laser scans and odometry. Labs 6 and 7 will reuse it for
planning and navigation. So the map must be a clean, reusable class with a
thin ROS 2 node around it.

## Proposal
A ROS 2 Python package `mobrob_mapping` (`rclpy`, ament_python) in the
folder `mobrob_mapping/` in the repo root; the Python module is
`mobrob_mapping/mobrob_mapping/`. The empty `code/` folder is removed.

Structure:

- `OccupancyGrid` class, no ROS imports. Holds a `numpy` log-odds array,
  resolution and origin. Methods: `world_to_cell`, `update_beam`,
  `update_cells`, `probabilities`. Testable with `pytest` without ROS.
- `InverseSensorModel` class: `l_occ`, `l_free`, `l_0`, clamp limits,
  hit thickness `alpha`, beam width `beta` (for the cell-oriented variant).
- Mapper node:
  - subscribes to the 2D scan from [0002](0002-pointcloud-to-2d-scan.md);
  - looks up `odom → <scan frame>` in TF at the scan's stamp, which also
    covers the scanner offset (Note 1). Odometry in the sim is perfect, so
    no drift correction is needed;
  - updates the grid with the chosen variant (`update_mode: beam | cell`);
  - publishes `nav_msgs/OccupancyGrid` on `/map` in frame `odom` at a fixed
    rate, as probabilities scaled to 0–100, −1 for unknown.
- All values in a parameter file (`config/mapper.yaml`): resolution, map
  size, model constants, `update_mode`, frames, topics.
- A launch file with `use_sim_time: true` and an rviz2 config.

Beam-oriented update: for each beam, walk the cells with Bresenham from the
sensor to the hit. Cells before the hit get `l_free`, the hit cell gets
`l_occ`. Beams at max range or with no return only free cells, without a hit.

Cell-oriented update: for each cell within max range, take the beam closest
in angle; apply the textbook inverse sensor model (Thrun et al.,
*Probabilistic Robotics*, table 9.2).

Starting values (to be tuned and explained in the report): resolution
0.05 m, `p_occ` 0.7, `p_free` 0.35, clamp to ±5 log-odds.

## Alternatives
- **Matplotlib only.** Rejected: rviz2 shows the map live with the robot and
  TF, and `/map` is what labs 6–7 consume (user's choice, 2026-12-09).
- **C++ (`rclcpp`).** Rejected for now: Python is faster to write and the
  grid update can be vectorised with `numpy` (user's choice, 2026-12-09).
- **slam_toolbox / Nav2 costmap.** Not allowed: the lab is to write the map
  update ourselves.

## Open questions
- [Q4](../open-questions.md#open) map size and whether it grows.
