"""Start the occupancy grid mapper alone (/scan + TF -> /map)."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

PACKAGE_NAME = "mobrob_mapping"
CONFIG_FILE_NAME = "mapper.yaml"
NODE_NAME = "mapper"

DEFAULT_ARGUMENTS = {
    "use_sim_time": ("true", "Use /clock from the simulation"),
    "scan_topic": ("/scan", "Input 2D scan (sensor_msgs/LaserScan)"),
    "map_topic": ("/map", "Output map (nav_msgs/OccupancyGrid)"),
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
            description="Parameter file for the mapper",
        )
    )
    return arguments


def mapper_node() -> Node:
    use_sim_time = ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool)
    return Node(
        package=PACKAGE_NAME,
        executable="mapper",
        name=NODE_NAME,
        output="screen",
        parameters=[LaunchConfiguration("config"), {"use_sim_time": use_sim_time}],
        remappings=[
            ("/scan", LaunchConfiguration("scan_topic")),
            ("/map", LaunchConfiguration("map_topic")),
        ],
    )


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([*declare_arguments(), mapper_node()])
