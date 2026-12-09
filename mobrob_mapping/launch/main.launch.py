"""Start the whole mapping stack: scan converter and RViz.

Each part is its own launch file and can still be started alone.
"""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration

PACKAGE_NAME = "mobrob_mapping"

# Included launch file -> launch argument that switches it on.
PARTS = {
    "scan_converter.launch.py": "scan_converter",
    "rviz.launch.py": "rviz",
}

FORWARDED_ARGUMENTS = ("use_sim_time",)


def launch_file_path(file_name: str) -> str:
    share_directory = Path(get_package_share_directory(PACKAGE_NAME))
    return str(share_directory / "launch" / file_name)


def declare_arguments() -> list[DeclareLaunchArgument]:
    switches = [
        DeclareLaunchArgument(switch, default_value="true", description=f"Start {file_name}")
        for file_name, switch in PARTS.items()
    ]
    sim_time = DeclareLaunchArgument(
        "use_sim_time", default_value="true", description="Use /clock from the simulation"
    )
    return [sim_time, *switches]


def include_part(file_name: str, switch: str) -> IncludeLaunchDescription:
    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource(launch_file_path(file_name)),
        launch_arguments={name: LaunchConfiguration(name) for name in FORWARDED_ARGUMENTS}.items(),
        condition=IfCondition(LaunchConfiguration(switch)),
    )


def generate_launch_description() -> LaunchDescription:
    parts = [include_part(file_name, switch) for file_name, switch in PARTS.items()]
    return LaunchDescription([*declare_arguments(), *parts])
