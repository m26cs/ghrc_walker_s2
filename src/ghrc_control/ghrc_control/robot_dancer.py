import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import math
import xml.etree.ElementTree as ET

class RobotDancer(Node):
    def __init__(self):
        super().__init__('robot_dancer')
        self.publisher_ = self.create_publisher(JointState, 'joint_states', 10)
        self.timer = self.create_timer(0.05, self.timer_callback) # 20 Hz
        self.t = 0.0
        self.joint_names = []
        
        # استخراج المفاصل القابلة للحركة من URDF
        try:
            tree = ET.parse('/home/m12cs/ghrc_ws/src/ghrc_robot/urdf/s2_kinematic.urdf')
            root = tree.getroot()
            for joint in root.findall('joint'):
                if joint.get('type') != 'fixed':
                    self.joint_names.append(joint.get('name'))
            self.get_logger().info(f"تم العثور على {len(self.joint_names)} مفصل متحرك!")
        except Exception as e:
            self.get_logger().error(f"خطأ في قراءة URDF: {e}")

    def timer_callback(self):
        msg = JointState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.name = self.joint_names
        # تطبيق موجة جيبية (Sine Wave) على كل مفصل لجعله يتحرك
        msg.position = [0.5 * math.sin(self.t + (i * 0.5)) for i in range(len(self.joint_names))]
        self.publisher_.publish(msg)
        self.t += 0.1

def main(args=None):
    rclpy.init(args=args)
    dancer = RobotDancer()
    rclpy.spin(dancer)
    dancer.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
