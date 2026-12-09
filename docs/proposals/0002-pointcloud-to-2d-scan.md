# 0002 3D point cloud to 2D scan

Status: accepted · Date: 2026-12-09

## Problem
The simulated robot has a 3D Livox Mid-360 lidar
([simulation](../knowledge/simulation.md#lidar-livox-mid-360-simulated-rtx-lidar)),
publishing `/point_cloud`. The assignment's inverse sensor model is for a 2D
laser scanner. We need a node that turns the cloud into a 2D scan.

Points to handle:

- Each `/point_cloud` message is only **part of a revolution**. Angles with
  no points must be "unknown", not "free to max range". Otherwise every
  partial scan clears the cells it did not see.
- Points on the floor and the robot's own body must be dropped.
- The lidar frame is not level with `base_view` in general (ramps), and
  `base_view` faces backwards.

## Proposal
Use the installed `pointcloud_to_laserscan` package
(`pointcloud_to_laserscan_node`, 2.0.2) in our launch file:

| Parameter | Value | Why |
|---|---|---|
| `target_frame` | `base_view` | Height band measured from the robot, not the tilted sensor |
| `min_height` / `max_height` | ~~about 0.15 / 1.0 m above the floor~~ 0.25 / 2.0 m in `base_view` (changed 2026-12-09, see below) | Above the floor; walls near the robot are seen only above the lidar |
| `range_min` / `range_max` | ~~0.6~~ 0.8 / 20.0 m | Drops the robot's own body (footprint about 1.08 × 1.05 m); 20 m keeps cells small enough to trust |
| `angle_increment` | 0.5° (0.0087 rad) | Near the lidar's azimuth noise |
| `use_inf` | true | Empty angles become `inf` |
| `use_sim_time` | true | |

Output on `/scan` (`sensor_msgs/LaserScan`). The mapper
([0001](0001-mapping-node.md)) treats `inf` as "no data" and skips it, so
partial scans do no harm.

Implemented on 2026-12-09 as `mobrob_mapping/launch/scan_converter.launch.py` with
`mobrob_mapping/config/scan_converter.yaml` → [scan converter](../knowledge/scan-converter.md).
The height band changed after the lidar mount was measured
([simulation](../knowledge/simulation.md#lidar-mount)): the lidar is about
0.91 m above the floor and its lowest beam points 7° down, so a band that
stops at 1.0 m above the floor would see nearby walls only far away.

If the package's behaviour is not enough (for example, the floor shows up on
ramps), write our own small node in the `mobrob_mapping` package that does the same thing with
`numpy`, with a floor estimate.

## Alternatives
- **Own node from the start.** More code to test; keep as the fallback.
- **Project the 3D points straight into the grid, no `LaserScan`.** Skips a
  step, but the beam/cell models of the assignment are defined on beams, and
  the report would no longer match the lab.
- **Pick the single channel nearest horizontal (+0.374°).** Simple, but
  misses low obstacles below the sensor and depends on the sensor height.

## Open questions
- [Q5](../open-questions.md#open) height band.
- [Q6](../open-questions.md#open) accumulate a full revolution, or use partial scans.
