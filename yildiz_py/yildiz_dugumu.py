import math
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from turtlesim.msg import Pose
from std_srvs.srv import Empty


class YildizDugumu(Node):
    def __init__(self):
        super().__init__('yildiz_dugumu')
        self.declare_parameter('kenar', 4.0)

        self.cmd_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.pose_callback, 10)
        self.clear_client = self.create_client(Empty, '/clear')

        self.pose = None

    def pose_callback(self, msg: Pose):
        self.pose = msg

    @staticmethod
    def normalize_angle(angle: float) -> float:
        while angle > math.pi:
            angle -= 2.0 * math.pi
        while angle < -math.pi:
            angle += 2.0 * math.pi
        return angle

    def stop_turtle(self):
        self.cmd_pub.publish(Twist())

    def wait_for_pose(self):
        while rclpy.ok() and self.pose is None:
            rclpy.spin_once(self, timeout_sec=0.05)

    def go_to_goal(self, goal_x: float, goal_y: float, goal_theta: float):
        self.get_logger().info(f'Baslangic noktasina gidiliyor: ({goal_x}, {goal_y}), yon: {math.degrees(goal_theta):.1f} derece')

        # 1. Hedef noktaya dogru don ve ilerle
        while rclpy.ok():
            dx = goal_x - self.pose.x
            dy = goal_y - self.pose.y
            distance = math.hypot(dx, dy)

            if distance < 0.02:
                break

            target_angle = math.atan2(dy, dx)
            angle_error = self.normalize_angle(target_angle - self.pose.theta)

            twist = Twist()
            if abs(angle_error) > 0.05:
                twist.angular.z = max(-2.0, min(2.0, 3.0 * angle_error))
            else:
                twist.linear.x = max(0.3, min(2.5, 2.0 * distance))
                twist.angular.z = 2.0 * angle_error

            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.01)

        self.stop_turtle()

        # 2. Hedef yone (0 derece) hizalan
        while rclpy.ok():
            angle_error = self.normalize_angle(goal_theta - self.pose.theta)
            if abs(angle_error) < 0.005:
                break

            twist = Twist()
            twist.angular.z = max(-2.0, min(2.0, 2.5 * angle_error))
            if abs(twist.angular.z) < 0.2:
                twist.angular.z = 0.2 if angle_error > 0 else -0.2

            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.01)

        self.stop_turtle()

    def clear_canvas(self):
        if self.clear_client.wait_for_service(timeout_sec=2.0):
            future = self.clear_client.call_async(Empty.Request())
            rclpy.spin_until_future_complete(self, future)
            self.get_logger().info('/clear servisi cagrildi, ekran temizlendi.')
        else:
            self.get_logger().warn('/clear servisine ulasilamadi.')

    def move_forward(self, distance_target: float):
        start_x = self.pose.x
        start_y = self.pose.y

        while rclpy.ok():
            traveled = math.hypot(self.pose.x - start_x, self.pose.y - start_y)
            remaining = distance_target - traveled

            if remaining <= 0.005:
                break

            twist = Twist()
            twist.linear.x = max(0.3, min(2.0, 2.0 * remaining))
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.01)

        self.stop_turtle()

    def rotate_left(self, angle_target: float):
        prev_theta = self.pose.theta
        turned = 0.0

        while rclpy.ok():
            delta = self.normalize_angle(self.pose.theta - prev_theta)
            turned += delta
            prev_theta = self.pose.theta

            remaining = angle_target - turned
            if remaining <= 0.003:
                break

            twist = Twist()
            twist.angular.z = max(0.25, min(2.0, 2.5 * remaining))
            self.cmd_pub.publish(twist)
            rclpy.spin_once(self, timeout_sec=0.01)

        self.stop_turtle()

    def run(self):
        kenar = float(self.get_parameter('kenar').value)
        self.wait_for_pose()

        # Adim 2: (3.0, 3.0) noktasina git ve yonu 0 derece yap
        self.go_to_goal(3.0, 3.0, 0.0)

        # Bonus: Cizime baslamadan once /clear servisini cagir
        self.clear_canvas()

        # Adim 3: 5 koseli yildiz ciz (5 kez kenar birim ileri, 144 derece sola don)
        self.get_logger().info(f'Yildiz ciziliyor (kenar={kenar})...')
        for i in range(5):
            self.move_forward(kenar)
            self.rotate_left(math.radians(144.0))
            self.get_logger().info(f'Kose {i + 1}/5 tamamlandi.')

        self.stop_turtle()
        self.get_logger().info('Yildiz cizimi tamamlandi!')


def main(args=None):
    rclpy.init(args=args)
    node = YildizDugumu()
    try:
        node.run()
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_turtle()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
