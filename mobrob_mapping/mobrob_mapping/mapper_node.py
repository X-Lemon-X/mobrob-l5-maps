"""ROS 2 node: /scan + TF -> log-odds grid -> nav_msgs/OccupancyGrid on /map."""

import array
import math
import time
from dataclasses import asdict

import numpy as np
import rclpy
from geometry_msgs.msg import TransformStamped
from nav_msgs.msg import OccupancyGrid as OccupancyGridMsg
from rclpy.duration import Duration
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import LaserScan
from tf2_ros import Buffer, StaticTransformBroadcaster, TransformException, TransformListener

from mobrob_mapping.occupancy_grid import GridConfig, OccupancyGrid

NODE_PARAMETERS = {
    "map_frame": "map",
    "map_tf_child_frame": "odom",  # map -> this frame is published as identity
    "scan_topic": "/scan",
    "map_topic": "/map",
    "publish_rate_hz": 2.0,
    "tf_timeout_s": 0.1,
    "log_period_s": 5.0,
}
MS_PER_S = 1000.0


def yaw_from_quaternion(q) -> float:
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class MapperNode(Node):
    def __init__(self) -> None:
        super().__init__("mapper")
        self.settings = {
            name: self.declare_parameter(name, value).value
            for name, value in NODE_PARAMETERS.items()
        }
        grid_values = {
            name: self.declare_parameter(name, value).value
            for name, value in asdict(GridConfig()).items()
        }
        self.grid = OccupancyGrid(GridConfig(**grid_values))
        self.tf_buffer = Buffer()
        # TF arrives in a reentrant group, so a scan callback can wait for it (see main()).
        self.tf_listener = TransformListener(self.tf_buffer, self)
        self.update_times_s: list[float] = []
        self.static_tf_broadcaster = StaticTransformBroadcaster(self)
        self.publish_map_tf()

        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.map_publisher = self.create_publisher(
            OccupancyGridMsg, self.settings["map_topic"], latched
        )
        self.create_subscription(
            LaserScan, self.settings["scan_topic"], self.on_scan, qos_profile_sensor_data
        )
        self.create_timer(1.0 / self.settings["publish_rate_hz"], self.publish_map)
        self.create_timer(self.settings["log_period_s"], self.log_update_time)

    def on_scan(self, scan: LaserScan) -> None:
        pose = self.scanner_pose(scan)
        if pose is None:
            return
        start = time.perf_counter()
        angles = scan.angle_min + np.arange(len(scan.ranges)) * scan.angle_increment
        ranges = np.asarray(scan.ranges, dtype=np.float32)
        self.grid.update_beams(pose, angles, ranges, scan.range_min)
        self.update_times_s.append(time.perf_counter() - start)

    def scanner_pose(self, scan: LaserScan) -> tuple | None:
        """(x, y, yaw) of the scan frame in the map frame at the scan's time.

        TF includes the scanner's offset from the robot centre (assignment Note 1).
        """
        try:
            transform = self.tf_buffer.lookup_transform(
                self.settings["map_frame"],
                scan.header.frame_id,
                Time.from_msg(scan.header.stamp),
                timeout=Duration(seconds=self.settings["tf_timeout_s"]),
            )
        except TransformException as error:
            self.get_logger().warning(f"Scan skipped, no TF: {error}", throttle_duration_sec=2.0)
            return None
        translation = transform.transform.translation
        return translation.x, translation.y, yaw_from_quaternion(transform.transform.rotation)

    def publish_map_tf(self) -> None:
        """Identity map -> odom: mapping with known poses, so odometry is not corrected.

        A localiser or SLAM would replace this with a moving correction.
        """
        transform = TransformStamped()
        transform.header.stamp = self.get_clock().now().to_msg()
        transform.header.frame_id = self.settings["map_frame"]
        transform.child_frame_id = self.settings["map_tf_child_frame"]
        transform.transform.rotation.w = 1.0
        self.static_tf_broadcaster.sendTransform(transform)

    def publish_map(self) -> None:
        message = OccupancyGridMsg()
        message.header.frame_id = self.settings["map_frame"]
        message.header.stamp = self.get_clock().now().to_msg()
        message.info.resolution = self.grid.resolution
        message.info.width = message.info.height = self.grid.cells_per_side
        message.info.origin.position.x = message.info.origin.position.y = self.grid.origin
        message.info.origin.orientation.w = 1.0
        message.data = array.array("b", self.grid.to_occupancy_percent().tobytes())
        self.map_publisher.publish(message)

    def log_update_time(self) -> None:
        if not self.update_times_s:
            return
        mean_ms = MS_PER_S * float(np.mean(self.update_times_s))
        self.get_logger().info(f"{len(self.update_times_s)} scans, {mean_ms:.1f} ms per update")
        self.update_times_s.clear()


def main() -> None:
    rclpy.init()
    node = MapperNode()
    try:
        # More than one thread: TF keeps coming in while on_scan waits for a transform.
        rclpy.spin(node, executor=MultiThreadedExecutor())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
