# Simulation (from `intermidiata_project`)

We test the mapping on the Nomad rover simulation that already exists in a
separate repo: `~/it/pwr/intermidiata_project/` (GitHub
`X-Lemon-X/intermidiata_project`). This page lists only what the mapping lab
needs. The full description is in that repo's
`docs/knowledge/nomad-simulation.md` and `docs/knowledge/environment.md`
(read on 2026-12-09). If the two disagree, that repo is right; update this page.

## Software

| Item | Value |
|---|---|
| OS | Ubuntu 24.04 |
| ROS 2 | Jazzy, `/opt/ros/jazzy` |
| Simulator | Isaac Sim 6.0.1, `~/isaacsim` |
| `pointcloud_to_laserscan` | `ros-jazzy-pointcloud-to-laserscan` 2.0.2, installed (checked 2026-12-09) |

## Starting the simulation

From `~/it/pwr/intermidiata_project/`, after
`source /opt/ros/jazzy/setup.bash` and `colcon build --symlink-install`:

```bash
simulation/start_sim.sh nvblox:=false planner:=false   # sim, RViz, manual driving
python3 Pilot_6_axis/keyboard_rc.py -i 127.0.0.1         # drive with W/S, A/D, Q/E
```

Other switches: `gui`, `rviz`, `drive`, `world:=industrial_map/nomad_industrial_map_v1`.
Closing Isaac Sim stops everything. Free the GPU first: on 2026-11-23 Isaac
Sim crashed out of GPU memory while another process held 16.7 GB.

## Topics we use

| Topic | Type | Frame | Notes |
|---|---|---|---|
| `/point_cloud` | `sensor_msgs/PointCloud2` | `lidar_livox_Mid360` | 3D lidar, **partial scans**: one message is part of a revolution |
| `/odom` | `nav_msgs/Odometry` | `odom` → `base_view` | Pose **relative to the spawn pose** |
| `/tf` | whole tree | | Everything, sensor frames included; `/tf_static` is empty |
| `/clock` | sim time | | Sim ran at about ⅓ real time on the laptop |
| `/cmd_vel` | `geometry_msgs/TwistStamped` | | Driven by `nomad_swerve` |

Every node must run with `use_sim_time: true`.

## Frames

```
world → odom → base_view → sensors_mount, lidar_livox_Mid360, cameras, wheels…
```

- There is **no `base_link`**. The robot frame is `base_view`.
- `base_view` faces **backwards**: its +x points away from the cameras. The
  `/cmd_vel` frame is `base_view` turned by 180°. Look up sensor poses
  through TF and don't hard-code an orientation.
- `world → odom` is published as identity, but `odom` starts at the spawn
  pose, not the world origin. For this lab the map frame is `odom`.
- The lidar's offset from `base_view` (Note 1 of the assignment) comes from
  the TF edge `base_view → lidar_livox_Mid360`. Values are in
  [Lidar mount](#lidar-mount).

## Lidar mount

Read from `simulation/nomad_r.usd` with headless Isaac Sim (`pxr`
`XformCache`) on 2026-12-09. The URDF in `nomad_software` has no lidar link.

| Frame | Translation in `base_view` (m) | Rotation |
|---|---|---|
| `sensors_mount` | (−0.35, 0, 0.80) | none |
| `lidar_livox_Mid360` | (−0.35, 0, 1.00) | 180° about z (axis tilted 0.08° from vertical) |

- `base_view` faces backwards, so x = −0.35 m means the lidar is **0.35 m
  ahead of the robot centre**, on the centre line. This answers
  [Q3](../open-questions.md#answered).
- **Floor height in `base_view`: about +0.09 m (estimate, not checked in a
  running sim).** Two sources agree: in the USD the front-left wheel's bottom
  is 0.09 m above `base_view`'s origin (wheel −0.245 m, `base_view` −0.336 m
  in world z), and the intermediate project's ESDF test found the floor
  surface 0–0.1 m above the robot's `odom` z. So the lidar is about 0.91 m
  above the floor.

## Lidar: Livox Mid-360 (simulated RTX lidar)

From `simulation/isaac/livox_mid_360.conf` (settings copied from an NVIDIA
forum post, not checked against the real sensor):

| Setting | Value |
|---|---|
| Scan type | rotary, clockwise |
| Range | 0.1 to 40 m |
| Range accuracy / resolution | 0.025 m / 0.004 m |
| Scan rate | 20 Hz |
| Channels | 40 |
| Elevation | −7.0° to +50.5°, about 1.475° apart |
| Azimuth noise | mean 0.1°, std 0.5° |
| Returns | up to 2 |

**Measured on the running Isaac sim, 2026-12-09** (differs from the `.conf` above,
so the sim loads other lidar settings):

| What | Measured |
|---|---|
| `/point_cloud` rate | ~20 Hz, frame `lidar_livox_Mid360`, fields x, y, z |
| Points per message | 67–77 k, **a full 360° in every message** |
| Elevation | −15° to +10°, ~32 rings (some angles have 2 rings) |
| Points per ring per message | ~2400, so ~0.15° average azimuth spacing (irregular, jittered) |
| `/scan` (our converter) | 723 beams, 0.5°, ~20 Hz, QoS best effort; ~225 finite beams per scan in the current scene, the rest `inf` |

So the lidar sees mostly **upward**. Only the lowest channel looks down
(−7°), and one is near horizontal (+0.374°). There is no single horizontal
ring like a 2D scanner, which is why we need a 3D→2D step
([proposal 0002](../proposals/0002-pointcloud-to-2d-scan.md)).

## Robot

- Footprint about 1.08 × 1.05 m, height 0.78 m.
- Swerve drive: moves forward, sideways and turns. Manual limits 1.5 m/s and
  1.0 rad/s.

## Known limitations (as of 2026-12-09)

- The world has ramps (industrial map). A fixed height band will mark a ramp
  as an obstacle when the robot is on flat ground, and the floor as an
  obstacle when the robot tilts on a ramp. Not tested.
- `/odom` comes from `IsaacComputeOdometry` in the simulator and is perfect:
  no drift and no noise. Map errors in the sim therefore come only from the
  lidar and the map update. A real robot in the lab will have drift.
