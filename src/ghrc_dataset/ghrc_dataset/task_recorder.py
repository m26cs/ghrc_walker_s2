import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, JointState
from message_filters import ApproximateTimeSynchronizer, Subscriber
import json
import os
import numpy as np
import time

class TaskRecorder(Node):
    def __init__(self):
        super().__init__('task_recorder')
        
        # إنشاء مجلدات خاصة لحفظ بيانات تاسكات المسابقة
        self.dataset_dir = os.path.expanduser('~/ghrc_ws/saved_datasets')
        self.session_dir = os.path.join(self.dataset_dir, f"session_{int(time.time())}")
        os.makedirs(os.path.join(self.session_dir, 'images'), exist_ok=True)
        
        self.records = []
        self.frame_count = 0

        # المشتركون (Subscribers) في قنوات الروبوت الرسمية للمسابقة
        self.joint_sub = Subscriber(self, JointState, '/joint_states')
        self.cam_hl_sub = Subscriber(self, Image, '/camera/head_left/image_raw')
        self.cam_hr_sub = Subscriber(self, Image, '/camera/head_right/image_raw')
        self.cam_wl_sub = Subscriber(self, Image, '/camera/wrist_left/image_raw')
        self.cam_wr_sub = Subscriber(self, Image, '/camera/wrist_right/image_raw')

        # المزامنة الزمنية الدقيقة (Time Synchronization) لضمان مطابقة الصور مع حركة المفاصل في نفس اللحظة
        self.sync = ApproximateTimeSynchronizer(
            [self.joint_sub, self.cam_hl_sub, self.cam_hr_sub, self.cam_wl_sub, self.cam_wr_sub],
            queue_size=10,
            slop=0.05 # المزامنة في حدود 50 ملي ثانية
        )
        self.sync.registerCallback(self.sync_callback)
        
        self.get_logger().info(f"📊 تم تشغيل مسجل بيانات المسابقة! يتم الحفظ في: {self.session_dir}")

    def sync_callback(self, joint_msg, cam_hl, cam_hr, cam_wl, cam_wr):
        self.frame_count += 1
        
        # حفظ بيانات المفاصل الحالية (State & Action)
        step_data = {
            "timestamp": joint_msg.header.stamp.sec + joint_msg.header.stamp.nanosec * 1e-9,
            "frame": self.frame_count,
            "joint_names": joint_msg.name,
            "joint_positions": list(joint_msg.position)
        }
        
        # إضافة المسارات المرجعية للصور (ليتم تحويلها لاحقاً إلى LeRobotDataset v2.1/v3.0)
        step_data["images"] = {
            "head_left": f"images/hl_{self.frame_count}.npy",
            "head_right": f"images/hr_{self.frame_count}.npy",
            "wrist_left": f"images/wl_{self.frame_count}.npy",
            "wrist_right": f"images/wr_{self.frame_count}.npy"
        }
        
        # حفظ السجل النصي
        self.records.append(step_data)
        with open(os.path.join(self.session_dir, 'metadata.json'), 'w') as f:
            json.dump(self.records, f, indent=4)
            
        if self.frame_count % 20 == 0:
            self.get_logger().info(f"💾 تم تسجيل {self.frame_count} إطار بيانات للتاسكات بنجاح...")

def main(args=None):
    rclpy.init(args=args)
    recorder = TaskRecorder()
    try:
        rclpy.spin(recorder)
    except KeyboardInterrupt:
        recorder.get_logger().info("🛑 تم إيقاف التسجيل. البيانات جاهزة للتحويل إلى صيغة LeRobot.")
    finally:
        recorder.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
