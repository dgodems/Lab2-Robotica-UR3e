#!/bin/bash
source /opt/ros/jazzy/setup.bash
unset CYCLONEDDS_URI RMW_IMPLEMENTATION
export ROS_DOMAIN_ID=77
ros2 control list_controllers
ros2 topic info /joint_states --verbose
ros2 action list
