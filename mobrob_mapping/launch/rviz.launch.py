"""Start RViz with the mapping layout (config/mapping.rviz).

Save changes in RViz with Ctrl+S. After `colcon build --symlink-install` the
installed config is a symlink, so the saved layout lands in the repo.
"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

PACKAGE_NAME = "mobrob_mapping"
RVIZ_CONFIG_FILE_NAME = "mapping.rviz"
NODE_NAME = "rviz_mapping"


def default_rviz_config_path() -> str:
    share_directory = Path(get_package_share_directory(PACKAGE_NAME))
    return str(share_directory / "config" / RVIZ_CONFIG_FILE_NAME)


def declare_arguments() -> list[DeclareLaunchArgument]:
    return [
        DeclareLaunchArgument(
            "use_sim_time", default_value="true", description="Use /clock from the simulation"
        ),
        DeclareLaunchArgument(
            "rviz_config",
            default_value=default_rviz_config_path(),
            description="RViz config file; Ctrl+S in RViz saves back to it",
        ),
    ]


def rviz_node() -> Node:
    use_sim_time = ParameterValue(LaunchConfiguration("use_sim_time"), value_type=bool)
    return Node(
        package="rviz2",
        executable="rviz2",
        name=NODE_NAME,
        output="screen",
        arguments=["-d", LaunchConfiguration("rviz_config")],
        parameters=[{"use_sim_time": use_sim_time}],
    )


def generate_launch_description() -> LaunchDescription:
    return LaunchDescription([*declare_arguments(), rviz_node()])
