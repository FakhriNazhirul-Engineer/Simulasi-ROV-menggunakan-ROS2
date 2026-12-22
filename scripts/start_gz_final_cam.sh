#!/bin/bash
# Arena MUVEC27 Final + ROV berkamera (memakai ArduPilotPlugin).
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[ -d "$HERE/models/bluerov2_cam" ] || { echo "models/bluerov2_cam belum ada. Jalankan: python3 $HERE/scripts/add_cameras.py"; exit 1; }
[ -f "$HERE/worlds/muvec27_final_cam.sdf" ] || { echo "worlds/muvec27_final_cam.sdf belum ada. Jalankan: python3 $HERE/scripts/generate_final.py"; exit 1; }
# Gunakan Gazebo sistem (gz-jetty), jangan source ROS 2 agar vendor gz_* tidak bentrok.
unset GZ_CONFIG_PATH
export LD_LIBRARY_PATH="$(echo "${LD_LIBRARY_PATH:-}" | tr ':' '\n' | grep -v '/opt/ros/[^/]*/opt/gz_' | paste -sd: -)"
export QT_QPA_PLATFORM=xcb
export GZ_SIM_SYSTEM_PLUGIN_PATH=$HOME/ardupilot_gazebo/build:${GZ_SIM_SYSTEM_PLUGIN_PATH}
export GZ_SIM_RESOURCE_PATH=$HERE/models:$HERE/worlds:$HOME/ros2_ws/src/bluerov2_ignition/models:$HOME/ros2_ws/src/bluerov2_ignition/worlds:${GZ_SIM_RESOURCE_PATH}
exec /usr/bin/gz sim -v 3 -r "$HERE/worlds/muvec27_final_cam.sdf"
