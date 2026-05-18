import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
import math

class RobotCameras(Node):
    def __init__(self):
        super().__init__('robot_cameras')
        self.bridge = CvBridge()
        self.timer = self.create_timer(0.1, self.timer_callback) # 10 Hz (10 صور في الثانية)
        self.t = 0.0

        # إنشاء 4 ناشرين (Publishers) للكاميرات الرسمية للمسابقات
        self.pub_head_left = self.create_publisher(Image, 'camera/head_left/image_raw', 10)
        self.pub_head_right = self.create_publisher(Image, 'camera/head_right/image_raw', 10)
        self.pub_wrist_left = self.create_publisher(Image, 'camera/wrist_left/image_raw', 10)
        self.pub_wrist_right = self.create_publisher(Image, 'camera/wrist_right/image_raw', 10)
        
        self.get_logger().info("✅ تم تشغيل الكاميرات الأربع بنجاح وبث القنوات المعتمدة!")

    def generate_test_image(self, cam_name, color_channel):
        # إنشاء صورة فارغة بدقة 320x240 (مناسبة للشبكة والتدريب الأولي)
        img = np.zeros((240, 320, 3), dtype=np.uint8)
        
        # رسم دوائر متحركة لإثبات أن البث مباشر (Live Video)
        cx = int(160 + 50 * math.sin(self.t))
        cy = int(120 + 40 * math.cos(self.t))
        
        # تلوين كل كاميرا بنمط مختلف لتفريقها في Foxglove
        cv2.circle(img, (cx, cy), 30, color_channel, -1)
        cv2.putText(img, cam_name, (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        return img

    def timer_callback(self):
        # توليد الصور الاختبارية (بألوان مختلفة: أزرق، أخضر، أحمر، مجسم)
        img_hl = self.generate_test_image("Head Left", (255, 0, 0))
        img_hr = self.generate_test_image("Head Right", (0, 255, 0))
        img_wl = self.generate_test_image("Wrist Left", (0, 0, 255))
        img_wr = self.generate_test_image("Wrist Right", (0, 255, 255))

        # تحويل الصور إلى رسائل ROS 2 ونشرها
        self.pub_head_left.publish(self.bridge.cv2_to_imgmsg(img_hl, 'bgr8'))
        self.pub_head_right.publish(self.bridge.cv2_to_imgmsg(img_hr, 'bgr8'))
        self.pub_wrist_left.publish(self.bridge.cv2_to_imgmsg(img_wl, 'bgr8'))
        self.pub_wrist_right.publish(self.bridge.cv2_to_imgmsg(img_wr, 'bgr8'))
        
        self.t += 0.2

def main(args=None):
    rclpy.init(args=args)
    cameras = RobotCameras()
    rclpy.spin(cameras)
    cameras.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
