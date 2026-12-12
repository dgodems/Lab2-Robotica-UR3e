#!/bin/bash
set -Ee -o pipefail
source /opt/ros/jazzy/setup.bash
unset CYCLONEDDS_URI RMW_IMPLEMENTATION
export ROS_DOMAIN_ID=77
exec ros2 launch ur_robot_driver ur_control.launch.py \
 ur_type:=ur3e robot_ip:=10.211.55.2 reverse_ip:=10.211.55.9 \
 use_mock_hardware:=false headless_mode:=true \
 initial_joint_controller:=scaled_joint_trajectory_controller launch_rviz:=true
