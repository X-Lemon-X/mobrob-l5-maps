# RViz layout (`mobrob_mapping/launch/rviz.launch.py`)

RViz with a saved layout for the mapping labs.

## Run

```bash
ros2 launch mobrob_mapping rviz.launch.py                     # sim time on
ros2 launch mobrob_mapping rviz.launch.py use_sim_time:=false # real robot / no /clock
ros2 launch mobrob_mapping rviz.launch.py rviz_config:=/abs/path/other.rviz
```

## Saving changes

Change the displays in RViz, then **Ctrl+S** (File → Save Config). The
launch opens the installed `share/mobrob_mapping/config/mapping.rviz`. With
`colcon build --symlink-install` that file is a symlink: install → build →
`mobrob_mapping/config/mapping.rviz` in the repo (checked 2026-12-09). So
the save lands in the repo and can be committed. Without `--symlink-install`
the save only changes the installed copy and is lost on the next build.
Saving drops the comment lines at the top of the file.

## Window layout

Panels and the saved window state (`QMainWindow State`) are copied from
`/opt/ros/jazzy/share/rviz_common/default.rviz`: Displays on the left, Views
on the right, Time at the bottom. The first version had no window state, so
RViz put the Time panel in the left column. That panel is a wide row of time
fields, so the column could not be made narrower (fixed 2026-12-09, checked
with a screenshot).

## Displays in `config/mapping.rviz`

Fixed frame `odom`; orbit view that follows `base_view`.

| Display | Topic | Type | On | QoS |
|---|---|---|---|---|
| Grid | — | 1 m cells, 40 × 40 | yes | |
| Occupancy map | `/map` | `nav_msgs/OccupancyGrid` | yes | reliable, volatile (works with a transient-local publisher too) |
| TF | — | axes, no names | yes | |
| Lidar 3D | `/point_cloud` | `PointCloud2`, coloured by z | no (heavy) | best effort |
| Scan 2D | `/scan` | `LaserScan`, red squares 5 cm | yes | best effort |
| Odometry | `/odom` | arrow | yes | reliable |

The "Scan 2D" display subscribes to `/scan`, which also wakes up the
[scan converter](scan-converter.md#behaviour).

## Checks (2026-12-09)

- RViz starts from the launch with this config, no errors. It received
  `base_view` TF at sim time 63.95 s, so a sim was running then.
- With the sim and the converter running (2026-12-09), "Scan 2D" showed wall
  segments around the robot and the TF axes of the robot. The map display
  warns because nothing publishes `/map` yet.
