import math
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import PoseStamped, Point
from visualization_msgs.msg import Marker, MarkerArray
from std_msgs.msg import String

class Trazador(Node):
    def __init__(self):
        super().__init__('trazador_tcp')
        self.modo = None
        self.trazas = {'movel': [], 'movej': []}
        self.frame = 'base'

        self.pub = self.create_publisher(
            MarkerArray, '/trayectorias_tcp', 10
        )
        self.create_subscription(
            PoseStamped, '/tcp_pose_broadcaster/pose',
            self.recibir_pose, qos_profile_sensor_data
        )
        self.create_subscription(
            String, '/trazador_tcp/control',
            self.control, 10
        )
        self.create_timer(0.2, self.publicar)
        print("TRAZADOR ACTIVO")
        print("MoveL = azul | MoveJ = naranja")

    def recibir_pose(self, msg):
        if self.modo is None:
            return

        self.frame = msg.header.frame_id or 'base'
        p = msg.pose.position
        punto = Point(x=p.x, y=p.y, z=p.z)
        puntos = self.trazas[self.modo]

        if puntos:
            ultimo = puntos[-1]
            distancia = math.sqrt(
                (p.x - ultimo.x)**2 +
                (p.y - ultimo.y)**2 +
                (p.z - ultimo.z)**2
            )
            if distancia < 0.0005:
                return

        puntos.append(punto)

    def control(self, msg):
        comando = msg.data.strip().lower()

        if comando in ('movel', 'movej'):
            self.modo = comando
            self.trazas[comando] = []

            borrar = Marker()
            borrar.header.frame_id = self.frame
            borrar.ns = 'comparacion_tcp'
            borrar.id = 0 if comando == 'movel' else 1
            borrar.action = Marker.DELETE
            self.pub.publish(MarkerArray(markers=[borrar]))

            print("GRABANDO:", comando.upper())

        elif comando == 'stop':
            print("GRABACIÓN DETENIDA:", self.modo)
            self.modo = None

        elif comando == 'clear':
            self.modo = None
            self.trazas = {'movel': [], 'movej': []}
            borrar = Marker()
            borrar.action = Marker.DELETEALL
            self.pub.publish(MarkerArray(markers=[borrar]))
            print("TRAYECTORIAS BORRADAS")

    def publicar(self):
        marcadores = MarkerArray()

        for nombre, identificador, color in [
            ('movel', 0, (0.0, 0.4, 1.0)),
            ('movej', 1, (1.0, 0.45, 0.0))
        ]:
            puntos = self.trazas[nombre]
            if len(puntos) < 2:
                continue

            m = Marker()
            m.header.frame_id = self.frame
            m.header.stamp = self.get_clock().now().to_msg()
            m.ns = 'comparacion_tcp'
            m.id = identificador
            m.type = Marker.LINE_STRIP
            m.action = Marker.ADD
            m.pose.orientation.w = 1.0
            m.scale.x = 0.004
            m.color.r, m.color.g, m.color.b = color
            m.color.a = 1.0
            m.points = puntos
            marcadores.markers.append(m)

        if marcadores.markers:
            self.pub.publish(marcadores)

rclpy.init()
nodo = Trazador()
try:
    rclpy.spin(nodo)
except KeyboardInterrupt:
    pass
finally:
    nodo.destroy_node()
    rclpy.shutdown()
