#!/bin/bash
# Jembatan Gazebo -> ROS 2: dua kamera dan pose model. Jalankan setelah Gazebo berjalan.
# Tanda [ = arah Gazebo ke ROS 2.
[ -n "$VIRTUAL_ENV" ] && deactivate 2>/dev/null
source /opt/ros/lyrical/setup.bash
exec ros2 run ros_gz_bridge parameter_bridge \
  /rov/front_cam/image_color@sensor_msgs/msg/Image[gz.msgs.Image \
  /rov/bottom_cam/image_color@sensor_msgs/msg/Image[gz.msgs.Image \
  /world/muvec27_round1/dynamic_pose/info@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V
