#!/bin/bash
# HUD operator. Memakai python sistem (bukan venv ArduPilot) supaya rclpy terbaca.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source /opt/ros/lyrical/setup.bash
export QT_QPA_PLATFORM=xcb
exec /usr/bin/python3 "$HERE/rov_hud_gz.py"
