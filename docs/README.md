# Knowledge base

Everything we know and decide about Mobile Robots lab 5 (occupancy grid map), in plain Markdown.
Code lives in the repo root; this folder holds explanations, plans and decisions.

## Layout

| Path | What goes there |
|---|---|
| [knowledge/](knowledge/) | Facts: how the code, tools and hardware work. Should stay true until the code changes. |
| [proposals/](proposals/) | Plans and design options that are not built yet. Each has a status. |
| [log.md](log.md) | Project log: meetings and work sessions, newest first. |
| [decisions.md](decisions.md) | Short log of decisions taken, newest first, with the reason. |
| [open-questions.md](open-questions.md) | Things we still have to decide or find out. |
| [sources.md](sources.md) | Where external information came from (documents processed from `inbox/`, links). |

## Pages

Knowledge
- [Assignment: lab 5, occupancy grid map](knowledge/assignment.md)
- [Simulation (from `intermidiata_project`)](knowledge/simulation.md)
- [Scan converter (`mobrob_mapping/launch/scan_converter.launch.py`)](knowledge/scan-converter.md)
- [Main launch (`mobrob_mapping/launch/main.launch.py`)](knowledge/main-launch.md)
- [RViz layout (`mobrob_mapping/launch/rviz.launch.py`)](knowledge/rviz.md)
- [Lab robot (Pioneer 3-DX) and earlier lab recordings](knowledge/lab-robot.md)

Proposals
- [0001 Occupancy grid mapping node](proposals/0001-mapping-node.md)
- [0002 3D point cloud to 2D scan](proposals/0002-pointcloud-to-2d-scan.md)

## Conventions

- English only.
- One topic per file. Link between pages with relative links.
- Write facts in `knowledge/`, opinions and plans in `proposals/`.
- When a proposal is accepted, set its status to `accepted`, add a line to
  `decisions.md`, and move the facts it establishes into `knowledge/` once
  the code exists.
- Dates are YYYY-MM-DD.
- Units are SI: metres, seconds, radians (degrees only where a datasheet
  gives them). Frames follow ROS REP 103/105; the map frame is `odom`, robot
  frame `base_view`, as in [simulation](knowledge/simulation.md#frames).
- External material goes through [`inbox/`](../inbox/README.md).
