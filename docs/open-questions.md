# Open questions

When a question is answered, write the answer next to it (or move it to
`decisions.md`) and update the linked proposal.

## Open

| # | Question | Default assumed in proposals | Affects |
|---|---|---|---|
| Q1 | Who are the report's authors? | Placeholders in `report/report.md` | report |
| Q2 | What is the eportal submission deadline? | Unknown | — |
| Q4 | Map size: fixed, or grows as the robot drives? | Fixed square, 60 × 60 m centred on the `odom` origin, 0.05 m cells | 0001 |
| Q5 | Height band for the 2D slice? | 0.7–2.0 m in `base_view` (set by hand on 2026-12-09; floor at about +0.09 m, estimated); why 0.7 and not 0.25? | 0002 |
| Q6 | Accumulate a full lidar revolution before an update, or update from each partial `/point_cloud`? | Partial clouds, `inf` = no data | 0002 |
| Q7 | Which scanner (model, topic, frame, offset) does the lab's Pioneer 3-DX have? The robot is known from labs 2–4 ([lab robot](knowledge/lab-robot.md)); the lab 4 bags have no scan. | A 2D scanner on `/pioneerX/scan`, so 0002 would be skipped there | 0001, 0002, report |
| Q9 | Should `pointcloud_to_laserscan` stay, or do we need our own converter (floor on ramps, blind zone for low obstacles)? | Keep the package until the sim shows a problem | 0002 |
| Q8 | How is this package built next to `intermidiata_project`: own colcon workspace that sources its `install/`, or a symlink into it? | Own workspace with this repo in `src/` (colcon finds `mobrob_mapping/`); the sim only needs to be running, no build dependency | 0001 |

## Answered

| # | Question | Answer |
|---|---|---|
| Q3 | What is the lidar's offset from `base_view`? | **(−0.35, 0, 1.00) m, yaw 180°: 0.35 m ahead of the centre, on the centre line** (2026-12-09, read from the USD). See [simulation](knowledge/simulation.md#lidar-mount). |
