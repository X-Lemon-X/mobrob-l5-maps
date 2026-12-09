from glob import glob

from setuptools import find_packages, setup

PACKAGE_NAME = "mobrob_mapping"
SHARE_DIR = f"share/{PACKAGE_NAME}"

setup(
    name=PACKAGE_NAME,
    version="0.1.0",
    packages=find_packages(include=[PACKAGE_NAME, f"{PACKAGE_NAME}.*"]),
    data_files=[
        ("share/ament_index/resource_index/packages", [f"resource/{PACKAGE_NAME}"]),
        (SHARE_DIR, ["package.xml"]),
        (f"{SHARE_DIR}/launch", glob("launch/*.launch.py")),
        (f"{SHARE_DIR}/config", glob("config/*.yaml") + glob("config/*.rviz")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    description="Occupancy grid mapping from a lidar (Mobile Robots, lab 5).",
    license="MIT",
    entry_points={"console_scripts": [f"mapper = {PACKAGE_NAME}.mapper_node:main"]},
)
