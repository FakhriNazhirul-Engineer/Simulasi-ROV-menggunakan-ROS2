#!/bin/bash
# Periksa sintaks SDF tanpa membuka GUI.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# Gunakan Gazebo sistem (gz-jetty), jangan source ROS 2 agar vendor gz_* tidak bentrok.
unset GZ_CONFIG_PATH
export LD_LIBRARY_PATH="$(echo "${LD_LIBRARY_PATH:-}" | tr ':' '\n' | grep -v '/opt/ros/[^/]*/opt/gz_' | paste -sd: -)"
export GZ_SIM_RESOURCE_PATH=$HERE/models:$HOME/ros2_ws/src/bluerov2_ignition/models:${GZ_SIM_RESOURCE_PATH}
echo "== model arena"; /usr/bin/gz sdf --check "$HERE/models/muvec27_round1_arena/model.sdf"
echo "== world";       /usr/bin/gz sdf --check "$HERE/worlds/muvec27_round1.sdf"
echo "== model bluerov2 ada?"; ls "$HOME/ros2_ws/src/bluerov2_ignition/models" 2>/dev/null
