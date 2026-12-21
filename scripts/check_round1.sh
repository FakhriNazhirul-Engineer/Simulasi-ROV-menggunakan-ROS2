#!/bin/bash
# Periksa sintaks SDF tanpa membuka GUI.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
source /opt/ros/jazzy/setup.bash
export GZ_SIM_RESOURCE_PATH=$HERE/models:$HOME/ros2_ws/src/bluerov2_ignition/models:${GZ_SIM_RESOURCE_PATH}
echo "== model arena"; gz sdf --check "$HERE/models/muvec27_round1_arena/model.sdf"
echo "== world";       gz sdf --check "$HERE/worlds/muvec27_round1.sdf"
echo "== model bluerov2 ada?"; ls "$HOME/ros2_ws/src/bluerov2_ignition/models" 2>/dev/null
