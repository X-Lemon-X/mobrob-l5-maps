# Decisions

Newest first. One entry per decision: what, why, and where it is described.

## 2026-12-09 — Scan converter

- **Every launch file defaults to `use_sim_time:=true`.** Why: for now all
  data comes from the simulation's `/clock`; pass `use_sim_time:=false` for a
  real robot. → [simulation](knowledge/simulation.md#topics-we-use)
- **Use the installed `pointcloud_to_laserscan` for 3D→2D, started from our
  `launch/scan_converter.launch.py`** (accepts 0002). Why: already installed,
  no code to test; our own node stays the fallback (Q9).
  → [scan converter](knowledge/scan-converter.md)
- **The package is named `mobrob_mapping`.** Why: one package for labs 5–7
  mapping code; the name says what it is.
- **Height band 0.25–2.0 m in `base_view`.** Why: the lidar sits about 0.91 m
  above the floor and looks mostly up, so nearby walls are only hit above it.
  → [0002](proposals/0002-pointcloud-to-2d-scan.md)
- **Ruff as formatter and linter, line length 100, with a pre-commit hook.**
  Why: the user's coding standard. → `pyproject.toml`

## 2026-12-09 — Code layout and odometry

- **The ROS 2 package `mobrob_mapping` is a folder in the repo root:
  `mobrob_mapping/package.xml`, `setup.py`, `launch/`, `config/` and the
  Python module `mobrob_mapping/mobrob_mapping/`.** Why: the user's choice;
  the standard ROS layout, and room for more packages next to it in labs 6–7.
  → [scan converter](knowledge/scan-converter.md#package-layout)
- ~~The code is one ROS 2 package in the repo root, not in `code/`.~~
  Superseded on 2026-12-09 by the entry above: that was a misreading of
  "package in the main folder"; the package is a folder in the root.
- **Use the simulator's `/odom` as is, with no drift handling.** Why: it is
  perfect odometry from `IsaacComputeOdometry`, so the lab's step 3 needs only
  the TF lookup. → [simulation](knowledge/simulation.md#known-limitations-as-of-2026-12-09)

## 2026-12-09 — Stack, display and test platform

- **Write the mapper in Python with ROS 2 `rclpy`.** Why: fastest to write;
  the grid update can be vectorised with `numpy`; matches the starter
  `examples/map2d_viz.py`. → [0001](proposals/0001-mapping-node.md)
- **Show the map as `nav_msgs/OccupancyGrid` in `rviz2`.** Why: live view
  with TF and the robot, and `/map` is what labs 6–7 (planning, navigation)
  will read. → [0001](proposals/0001-mapping-node.md)
- **Test on the Nomad rover simulation from `intermidiata_project`.** Why: it
  already runs with odometry, TF and a lidar, so no new simulation is needed.
  → [simulation](knowledge/simulation.md)
- **Add a 3D→2D conversion step before the mapper.** Why: the simulated lidar
  is a 3D Livox Mid-360, and the assignment's models are for a 2D scan.
  → [0002](proposals/0002-pointcloud-to-2d-scan.md)
