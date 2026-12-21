#!/bin/bash
# Jalankan arena Round 1 di Gazebo Harmonic (distro ubuntu2404, ROS 2 Jazzy).
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source /opt/ros/jazzy/setup.bash
export QT_QPA_PLATFORM=xcb
export GZ_SIM_SYSTEM_PLUGIN_PATH=$HOME/ardupilot_gazebo/build:${GZ_SIM_SYSTEM_PLUGIN_PATH}
export GZ_SIM_RESOURCE_PATH=$HERE/models:$HERE/worlds:$HOME/ros2_ws/src/bluerov2_ignition/models:$HOME/ros2_ws/src/bluerov2_ignition/worlds:${GZ_SIM_RESOURCE_PATH}
exec gz sim -v 3 -r "$HERE/worlds/muvec27_round1.sdf"
