# Scan converter (`mobrob_mapping/launch/scan_converter.launch.py`)

Turns the 3D lidar cloud `/point_cloud` into a 2D `sensor_msgs/LaserScan` on
`/scan` for the mapper. It runs `pointcloud_to_laserscan_node` from the
installed `pointcloud_to_laserscan` 2.0.2 package; we wrote no converter code.
Design and alternatives: [0002](../proposals/0002-pointcloud-to-2d-scan.md).

## Package layout

The ROS 2 package `mobrob_mapping` (ament_python) is the folder
`mobrob_mapping/` in the repo root. Paths below are inside it, except the
last row:

| Path | What it is |
|---|---|
| `package.xml`, `setup.py`, `setup.cfg`, `resource/mobrob_mapping` | Package files |
| `mobrob_mapping/` | Python module (empty for now) |
| `launch/scan_converter.launch.py` | Starts the converter |
| `config/scan_converter.yaml` | Converter parameters |
| `launch/main.launch.py` | Starts everything, see [main launch](main-launch.md) |
| `launch/rviz.launch.py`, `config/mapping.rviz` | RViz with a saved layout, see [RViz](rviz.md) |
| `pyproject.toml`, `.pre-commit-config.yaml` (repo root) | Ruff formatter and linter settings (line length 100) |

## Build and run

Clone or symlink the repo into a colcon workspace's `src/` (colcon finds the
package in the subfolder), then:

```bash
source /opt/ros/jazzy/setup.bash
colcon build --symlink-install --packages-select mobrob_mapping
source install/setup.bash
ros2 launch mobrob_mapping scan_converter.launch.py
```

Launch arguments:

| Argument | Default | Meaning |
|---|---|---|
| `use_sim_time` | `true` | Use `/clock` from the simulation |
| `cloud_topic` | `/point_cloud` | Input `PointCloud2` |
| `scan_topic` | `/scan` | Output `LaserScan` |
| `config` | `share/mobrob_mapping/config/scan_converter.yaml` | Parameter file |

The node is named `scan_converter`.

## Parameters (`mobrob_mapping/config/scan_converter.yaml`)

| Parameter | Value | Why |
|---|---|---|
| `target_frame` | `base_view` | Heights are measured in the robot frame; TF also undoes the lidar's 180° yaw |
| `min_height` / `max_height` | 0.7 / 2.0 m in `base_view` | About 0.61 m above the estimated floor, up to 2 m. Raised from 0.25 by hand on 2026-12-09 while watching the sim; reason not recorded |
| `range_min` / `range_max` | 0.8 / 20.0 m | Drops the robot's own body; far cells are too coarse |
| `angle_min` / `angle_max` / `angle_increment` | −π / π / 0.0087 rad (0.5°) | Full circle |
| `scan_time` / `transform_tolerance` | 0.05 / 0.05 s | 20 Hz lidar |
| `use_inf` | `true` | Angles with no point are `inf`, read by the mapper as "no data" |

## Behaviour

- **Lazy subscription.** The node subscribes to the cloud only while
  something subscribes to `/scan`. With no subscriber, `/point_cloud` has no
  subscriber either. Seen on 2026-12-09: `ros2 topic info /point_cloud` gave
  "Unknown topic" while the node was running. Open `/scan` in rviz2 or echo
  it to start the conversion.
- Checked on 2026-12-09 without the simulation: the package builds, the
  launch starts the node, and `ros2 param get` shows `target_frame`,
  `min_height` and `use_sim_time` from the YAML.

## Known limitations (as of 2026-12-09)

- **Not yet run on the simulation.** The floor height in `base_view` is an
  estimate (see [simulation](simulation.md#lidar-mount)).
- With `min_height` 0.7 m, obstacles lower than about 0.61 m above the floor
  are not in the scan at all.
- **Blind zone for low obstacles.** The lidar is about 0.91 m above the floor
  and its lowest beam points 7° down. An obstacle of height `h` is first hit
  at `(0.91 − h) / tan 7°` m: a 0.5 m box only beyond 3.3 m, a 0.2 m kerb
  only beyond 5.8 m. Closer than that it is invisible.
- `max_height` 2.0 m is above the robot (0.78 m), so overhangs between 0.87
  and 2.0 m in `base_view` show up as obstacles although the robot fits
  under them. Walls near the robot are only seen above the lidar's height,
  so the band cannot stop at the robot's height.
- Ramps: see [simulation](simulation.md#known-limitations-as-of-2026-12-09).
