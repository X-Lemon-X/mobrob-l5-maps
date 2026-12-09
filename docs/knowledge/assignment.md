# Assignment: lab 5, occupancy grid map (`README.md`)

What the course asks for in this lab, taken from the repo's
[`README.md`](../../README.md). It sets the scope of everything in `docs/`.

## Goal

Build an occupancy grid map of the robot's surroundings from a laser
scanner. Labs 5–7 (mapping, path planning, navigation) are later merged into
one controller. That controller follows a planned path, maps obstacles and
replans when needed. So the mapping code must be reusable, not a one-off
script.

## Required (T1)

1. A 2D array grid map. Each cell is a square of a given size.
2. Update the map from the laser scanner with the robot standing still. A
   beam can be treated as a line of zero width. The map is updated
   iteratively, once per measurement.
3. Use the robot pose from odometry (the pose topic) and map while the robot
   moves.

Constraints from the notes:

- Use **log-odds** for the map itself and plain probability for display.
- The scanner is mounted **ahead of the robot centre**; the transform must
  account for that (Note 1).
- Display with matplotlib or as `nav_msgs/OccupancyGrid` in `rviz2` (Note 2).
- The robot may be driven by a separate script (Note 3).

## Extension

- Two update variants: **beam-oriented** (walk along each beam) and
  **cell-oriented** (for each cell in range, find the beam that covers it).

## Deliverables

The submission is this repository: the code and the report in
[`report/report.md`](../../report/report.md). The README does not fix where
the code goes; we put the ROS 2 package in the folder `mobrob_mapping/` in the repo root (see
[decisions](../decisions.md#2026-12-09--code-layout-and-odometry)). Packed as zip or tar.gz and
uploaded to eportal. No generated files or binaries in the archive.

The report must contain:

1. The algorithms and example maps, in particular the inverse sensor model.
2. The chosen parameters and how each one changes the result.
3. A map made in the laboratory.

## Starter files

- [`examples/map2d_viz.py`](../../examples/map2d_viz.py): a 3×3 array shown
  with `plt.imshow`. Only a display example.
- Example maps from earlier years are linked at the end of `README.md`
  (see [sources](../sources.md)).
