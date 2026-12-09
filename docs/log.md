# Project log

Chronological record of meetings and work sessions, newest first.
Each entry: what happened, decisions, and next steps. Details live in the
linked pages; this file is the short version.

---

## 2026-12-09 — Scan converter launch file

**Done**
- Created the ROS 2 package in the folder `mobrob_mapping/` and removed `code/`.
  (First put the package files straight in the repo root by mistake; moved
  them into the folder the same day.)
- `mobrob_mapping/launch/scan_converter.launch.py` + `config/scan_converter.yaml` run
  `pointcloud_to_laserscan` → [scan converter](knowledge/scan-converter.md).
- Measured the lidar mount from the USD → [simulation](knowledge/simulation.md#lidar-mount) (answers Q3).
- Ruff config and pre-commit hook; lint and format checks pass.

**Decisions** → [decisions.md](decisions.md#2026-12-09--scan-converter): use
`pointcloud_to_laserscan`, package `mobrob_mapping`, height band 0.25–2.0 m.

**Found**
- The lidar is 0.35 m ahead of the robot centre and about 0.91 m above the floor.
- `pointcloud_to_laserscan` subscribes to the cloud only while `/scan` has a subscriber.
- Low obstacles near the robot are invisible: a 0.5 m box only beyond 3.3 m.

- Added `launch/rviz.launch.py` + `config/mapping.rviz`; Ctrl+S in RViz saves
  back to the repo with `--symlink-install` → [RViz](knowledge/rviz.md).
- Added `launch/main.launch.py`: converter + RViz, each switchable → [main launch](knowledge/main-launch.md).
- Fixed the RViz left panel that could not be narrowed (window state) → [RViz](knowledge/rviz.md#window-layout).
- Checked the lab 4 bags: Pioneer `pioneer4`, no laser scan → [lab robot](knowledge/lab-robot.md).

**Next**
- Run the converter on the sim and check `/scan` in rviz2 (floor, walls, own body).
- Check the floor height in `base_view` in the running sim (Q5).

## 2026-12-09 — Knowledge base set up

**Done**
- Created the knowledge base in [`docs/`](README.md) and the
  [`inbox/`](../inbox/README.md) for source documents (git-ignored).

**Done**
- Recorded the assignment's scope → [assignment](knowledge/assignment.md).
- Read the `intermidiata_project` docs and noted what the mapper needs:
  topics, frames, lidar → [simulation](knowledge/simulation.md).
- Drafted [0001 mapping node](proposals/0001-mapping-node.md) and
  [0002 3D→2D scan](proposals/0002-pointcloud-to-2d-scan.md).

**Decisions** → [decisions.md](decisions.md#2026-12-09--stack-display-and-test-platform):
Python + `rclpy`, map in `rviz2` as `OccupancyGrid`, test on the Nomad sim,
3D→2D step needed; package as a folder in the repo root; sim odometry used as is.

**Found**
- The sim lidar is a 3D Livox Mid-360 with partial scans; only one channel
  is near horizontal.
- No `base_link`: the robot frame is `base_view`, and it faces backwards.
- `ros-jazzy-pointcloud-to-laserscan` 2.0.2 is already installed.
- Sim odometry is perfect (no drift, no noise).

**Next**
- Answer Q1, Q2, Q7 (authors, deadline, lab robot).
- ~~Run the sim and read the lidar offset and height from TF (Q3, Q5).~~ Q3 done from the USD, see the entry above; Q5 still open.
- ~~Try `pointcloud_to_laserscan` on `/point_cloud` in rviz2 (0002).~~ Launch file done, see the entry above; sim test still to do.
- Create the ROS 2 package in `mobrob_mapping/` and the grid class with tests (0001).
