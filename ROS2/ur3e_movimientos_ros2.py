#!/usr/bin/env python3
"""Laboratorio 2: UR3e, 4 puntos articulares con ROS 2 Jazzy.

Uso exclusivo con ros2_control MOCK (NO enviar a robot real).
Inicia ur_control.launch.py con use_mock_hardware:=true e
initial_joint_controller:=joint_trajectory_controller.
"""

import argparse
import time
import sys

import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import JointState
from control_msgs.action import FollowJointTrajectory
from trajectory_msgs.msg import JointTrajectoryPoint
from builtin_interfaces.msg import Duration
from action_msgs.msg import GoalStatus

JOINTS = [
    'shoulder_pan_joint',
    'shoulder_lift_joint',
    'elbow_joint',
    'wrist_1_joint',
    'wrist_2_joint',
    'wrist_3_joint',
]

# Desplazamientos articulares relativos (rad), deliberadamente pequenos.
# No son waypoints cartesianos ni equivalen a los guardados en PolyScope.
OFFSETS = [
    ('P1_Trabajo', [0.10, 0.00, 0.00, 0.00, 0.00, 0.00]),
    ('P2_Trabajo', [0.10, -0.08, 0.08, 0.00, 0.00, 0.00]),
    ('P3_Trabajo', [0.05, -0.05, 0.05, 0.08, 0.00, 0.00]),
    ('P4_Trabajo', [0.00, 0.00, 0.00, 0.00, 0.08, 0.08]),
    ('P0_Retorno', [0.00] * 6),
]


class ControlUR3e(Node):
    def __init__(self):
        super().__init__('lab2_ur3e_movimientos')
        self.actual = None
        self.sub = self.create_subscription(
            JointState, '/joint_states', self.on_joint_states, qos_profile_sensor_data
        )
        self.action = ActionClient(
            self, FollowJointTrajectory,
            '/joint_trajectory_controller/follow_joint_trajectory'
        )

    def on_joint_states(self, msg):
        datos = dict(zip(msg.name, msg.position))
        if all(j in datos for j in JOINTS):
            self.actual = [float(datos[j]) for j in JOINTS]

    def ejecutar(self, intervalo):
        self.get_logger().info('Esperando /joint_states ...')
        limite = time.monotonic() + 15.0
        while rclpy.ok() and self.actual is None and time.monotonic() < limite:
            rclpy.spin_once(self, timeout_sec=0.25)
        if self.actual is None:
            raise RuntimeError('No llegaron las 6 articulaciones por /joint_states')

        if not self.action.wait_for_server(timeout_sec=15.0):
            raise RuntimeError('No existe la accion /joint_trajectory_controller/follow_joint_trajectory')

        base = self.actual[:]
        self.get_logger().info('P0 inicial (rad): ' + ', '.join(f'{v:.3f}' for v in base))
        objetivo = FollowJointTrajectory.Goal()
        objetivo.trajectory.joint_names = JOINTS

        for indice, (nombre, desplazamientos) in enumerate(OFFSETS, start=1):
            punto = JointTrajectoryPoint()
            punto.positions = [a + b for a, b in zip(base, desplazamientos)]
            t = indice * intervalo
            segundos = int(t)
            punto.time_from_start = Duration(
                sec=segundos, nanosec=round((t - segundos) * 1e9)
            )
            objetivo.trajectory.points.append(punto)
            self.get_logger().info(f'{nombre}: tiempo acumulado {t:.1f} s')

        self.get_logger().info('Enviando trayectoria MoveJ equivalente (mock)...')
        inicio = time.monotonic()
        envio = self.action.send_goal_async(objetivo)
        rclpy.spin_until_future_complete(self, envio)
        aceptacion = envio.result()
        if aceptacion is None or not aceptacion.accepted:
            raise RuntimeError('El controlador no acepto la trayectoria')

        resultado_futuro = aceptacion.get_result_async()
        rclpy.spin_until_future_complete(self, resultado_futuro)
        respuesta = resultado_futuro.result()
        tiempo_real = time.monotonic() - inicio
        if respuesta is None:
            raise RuntimeError('No llego resultado de la accion')
        exito = (respuesta.status == GoalStatus.STATUS_SUCCEEDED and
                 respuesta.result.error_code == FollowJointTrajectory.Result.SUCCESSFUL)
        self.get_logger().info(
            f'Estado: {"EXITO" if exito else "FALLO"} | Tiempo medido: {tiempo_real:.2f} s'
        )
        if not exito:
            raise RuntimeError(f'Error de trayectoria: {respuesta.result.error_string}')


def main():
    parser = argparse.ArgumentParser(description='MoveJ en ROS 2 con UR3e mock')
    parser.add_argument('--velocidad', choices=['rapida', 'lenta'], default='rapida')
    parser.add_argument('--confirmo-mock', action='store_true',
                        help='Confirmo que conecte SOLO el controlador mock (obligatorio)')
    args, ros_args = parser.parse_known_args()
    if not args.confirmo_mock:
        sys.exit('SEGURIDAD: use --confirmo-mock solo con use_mock_hardware:=true')
    rclpy.init(args=ros_args)
    nodo = ControlUR3e()
    try:
        nodo.ejecutar(intervalo=4.0 if args.velocidad == 'rapida' else 8.0)
    except Exception as exc:
        nodo.get_logger().error(str(exc))
        sys.exit(1)
    finally:
        nodo.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
