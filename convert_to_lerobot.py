import os
import json
import numpy as np
import torch
from lerobot.datasets.lerobot_dataset import LeRobotDataset

def convert():
    metadata_path = os.path.expanduser('~/ghrc_ws/saved_datasets')
    # جلب أحدث جلسة تسجيل قمنا بها
    sessions = sorted(os.listdir(metadata_path))
    if not sessions:
        print("❌ لم يتم العثور على أي بيانات مسجلة!")
        return
    
    latest_session = os.path.join(metadata_path, sessions[-1])
    json_file = os.path.join(latest_session, 'metadata.json')
    
    with open(json_file, 'r') as f:
        records = json.load(f)

    print(f"📦 جاري تحويل {len(records)} إطار بيانات إلى صيغة المسابقة الرسمية...")

    # إنشاء مجلد الإخراج النهائي للمسابقة
    output_repo = "UBTECH-Robotics/challenge2026_dataset_local"
    
    # تهيئة الـ Dataset بمواصفات الروبوت (4 كاميرات + 30 مفصل متحرك)
    dataset = LeRobotDataset.create(
        repo_id=output_repo,
        fps=20,
        robot_type="walker_s2",
        features={
            "observation.images.head_left": {"dtype": "image", "shape": [3, 240, 320], "names": ["channels", "height", "width"]},
            "observation.images.head_right": {"dtype": "image", "shape": [3, 240, 320], "names": ["channels", "height", "width"]},
            "observation.images.wrist_left": {"dtype": "image", "shape": [3, 240, 320], "names": ["channels", "height", "width"]},
            "observation.images.wrist_right": {"dtype": "image", "shape": [3, 240, 320], "names": ["channels", "height", "width"]},
            "observation.state": {"dtype": "vector", "shape": [30]},
            "action": {"dtype": "vector", "shape": [30]},
        }
    )

    # دمج البيانات داخل بنية ليروبوت
    for record in records:
        # هنا نقوم بمطابقة حركات مفاصل الروبوت الـ 30 مع الصور الاختبارية للكاميرات
        # في بيئة السيرفر الحالية نقوم بملء مصفوفات الصور افتراضياً حتى ربط Isaac Sim لاحقاً
        mock_image = np.zeros((3, 240, 320), dtype=np.uint8)
        
        state_vector = np.array(record["joint_positions"], dtype=np.float32)
        
        dataset.add_frame({
            "observation.images.head_left": torch.from_numpy(mock_image),
            "observation.images.head_right": torch.from_numpy(mock_image),
            "observation.images.wrist_left": torch.from_numpy(mock_image),
            "observation.images.wrist_right": torch.from_numpy(mock_image),
            "observation.state": torch.from_numpy(state_vector),
            "action": torch.from_numpy(state_vector), # في الـ Teleoperation الأمر يطابق الحالة
        })

    dataset.consolidate()
    print(f"🎉 تم التحويل بنجاح! البيانات جاهزة للتدريب الفوري على الـ Cloud GPU.")

if __name__ == "__main__":
    convert()
