#!/usr/bin/env bash
source /opt/ros/jazzy/setup.bash
export ROS_DOMAIN_ID=77
echo '=== Diagnostico UR3e (solo lectura) ==='
echo 'IP Ubuntu:'
hostname -I
echo 'Articulaciones:'
ros2 topic info /joint_states --no-daemon --spin-time 5 2>&1 || true
echo 'Transformaciones:'
ros2 topic info /tf --no-daemon --spin-time 5 2>&1 || true
echo 'Modelo:'
ros2 topic info /robot_description --no-daemon --spin-time 5 2>&1 || true
echo 'Nodos principales:'
ros2 node list --no-daemon --spin-time 5 2>&1 | grep -E 'controller_manager|robot_state_publisher|tcp_pose_broadcaster' || true
echo 'Archivo RViz:'
ls -l "$HOME/lab2_ur3e.rviz" "$HOME/lab2_ros2_ur3e/Configuracion.rviz" 2>/dev/null || true
