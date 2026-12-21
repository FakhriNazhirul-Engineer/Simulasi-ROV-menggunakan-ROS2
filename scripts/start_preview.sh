#!/bin/bash
# Pratinjau desain ROV Sagara di arena Round 1 (statis, tanpa ArduSub).
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
[ -f "$HERE/models/sagara_rov/meshes/rov_visual.stl" ] || { echo "Mesh belum ada: ekstrak sagara_rov_assets.zip dulu."; exit 1; }
source /opt/ros/jazzy/setup.bash
export QT_QPA_PLATFORM=xcb
export GZ_SIM_RESOURCE_PATH=$HERE/models:$HERE/worlds:${GZ_SIM_RESOURCE_PATH}
exec gz sim -v 3 -r "$HERE/worlds/muvec27_round1_preview.sdf"
