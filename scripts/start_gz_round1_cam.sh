#!/bin/bash
# Arena Round 1 + ROV berkamera (jalankan add_cameras.py dulu).
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[ -d "$HERE/models/bluerov2_cam" ] || { echo "models/bluerov2_cam belum ada. Jalankan: python3 $HERE/scripts/add_cameras.py"; exit 1; }
source /opt/ros/jazzy/setup.bash
export QT_QPA_PLATFORM=xcb
export GZ_SIM_SYSTEM_PLUGIN_PATH=$HOME/ardupilot_gazebo/build:${GZ_SIM_SYSTEM_PLUGIN_PATH}
export GZ_SIM_RESOURCE_PATH=$HERE/models:$HERE/worlds:$HOME/ros2_ws/src/bluerov2_ignition/models:$HOME/ros2_ws/src/bluerov2_ignition/worlds:${GZ_SIM_RESOURCE_PATH}
exec gz sim -v 3 -r "$HERE/worlds/muvec27_round1_cam.sdf"
