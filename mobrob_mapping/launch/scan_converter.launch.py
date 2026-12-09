"""Start the 3D point cloud -> 2D laser scan converter (pointcloud_to_laserscan)."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

PACKAGE_NAME = "mobrob_mapping"
CONFIG_FILE_NAME = "scan_converter.yaml"
NODE_NAME = "scan_converter"

DEFAULT_ARGUMENTS = {
    "use_sim_time": ("true", "Use /clock from the simulation"),
    "cloud_topic": ("/point_cloud", "Input 3D point cloud (sensor_msgs/PointCloud2)"),
    "scan_topic": ("/scan", "Output 2D scan (sensor_msgs/LaserScan)"),
}


def default_config_path() -> str:
    share_directory = Path(get_package_share_directory(PACKAGE_NAME))
    return str(share_directory / "config" / CONFIG_FILE_NAME)


def declare_arguments() -> list[DeclareLaunchArgument]:
    arguments = [
        DeclareLaunchArgument(name, default_value=default, description=description)
        for name, (default, description) in DEFAULT_ARGUMENTS.items()
    ]
    arguments.append(
        DeclareLaunchArgument(
            "config",
            default_value=default_config_path(),
            description="Parameter file for the converter",
        )
    )
    return arguments


def converter_node() -> Node:
    use_sim_time = ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool)
    return Node(
        package="pointcloud_to_laserscan",
        executable="pointcloud_to_laserscan_node",
        name=NODE_NAME,
        output="screen",
        parameters=[LaunchConfiguration("config"), {"use_sim_time": use_sim_time}],
        remappings=[
            ("cloud_in", LaunchConfiguration("cloud_topic")),
            ("scan", LaunchConfiguration("scan_topic")),
        ],
    )


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([*declare_arguments(), converter_node()])
