# Lab robot (Pioneer 3-DX) and earlier lab recordings

What we know about the robot in the laboratory, from the earlier labs'
repos next to this one in `~/it/pwr/mobile_robotics/` (read on 2026-12-09).

## Robot

- Pioneer 3-DX, differential drive. Docs linked in
  `../mobrob-l2-odom/README.md` (see [sources](../sources.md)).
- Topics are namespaced per robot: `/pioneerX/...` (for example
  `/pioneer4/odom`, `/pioneer5/odom`).
- **Laser scanner: model, topic and frame unknown** (Q7). None of the earlier
  labs used it.

## Recorded bags

| Folder | Robot | Topics | Laser scan |
|---|---|---|---|
| `../mobrob-l4-ekf/data/loc_square_left/`, `loc_square_right/`, `loc_5m_ret/` (31–57 s) | `pioneer4` | `/pioneer4/odom`, `/pioneer4/joint_states`, `/pioneer4/tag_pose`, `/pioneer4/tag_status` | no |
| `../mobrob-l3-decawave/bags/` and `data/` | not checked | same folder names as lab 4, probably the same recordings (not compared) | not checked |
| `../mobrob-l2-odom/odom_*/` | `pioneer5` (from the README's example) | odometry, joint states | not checked |

So **no existing bag can be used to test the mapper**: none has a scan. A
lab map needs a new recording with the scanner, odometry and TF.

Replay with renamed topics, as in lab 2:
`ros2 bag play <folder> -m /pioneer4/odom:=/odom`.

## Known limitations (as of 2026-12-09)

- Scanner type and mounting offset on the Pioneer are not known yet. The
  mapper and the RViz layout use the sim's topic names (`/scan`, `/odom`)
  and frames; for the lab robot they must be remapped.
