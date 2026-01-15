# test_extractor.py
import os
import sys
import cv2

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.video_analyzer import VideoAnalyzer
from core.frame_extractor import extract_frame

def test_frame_extraction():
    # 🔴 修改成你的视频路径！
    video_path = r"D:\Python\Videos\sora.mp4"
    
    if not os.path.exists(video_path):
        print("❌ 视频文件不存在，请修改 video_path")
        return

    # 1. 先获取关键帧列表
    print("🔍 获取关键帧...")
    keyframes = VideoAnalyzer.get_keyframes(video_path)

    if not keyframes:
        print("❌ 没有找到关键帧")
        return

    # 2. 取第一个关键帧来测试
    first_kf = keyframes[0]  # 帧号 0
    output_dir = os.path.join(os.path.dirname(video_path), "extracted_frames")
    output_path = os.path.join(output_dir, f"test_frame_{first_kf.frame_number:06d}.png")

    # 3. 抽取并保存
    print(f"🖼️ 正在抽取帧 {first_kf.frame_number} (时间: {first_kf.timestamp:.2f}s)...")
    success = extract_frame(video_path, first_kf.frame_number, output_path)

    if success:
        print(f"✅ 测试成功！PNG 已保存到:\n{output_path}")
        # 验证是否真的是 4K（或原分辨率）
        img = cv2.imread(output_path)
        h, w = img.shape[:2]
        print(f"📏 输出图像分辨率: {w}x{h}")
    else:
        print("❌ 抽帧失败")

if __name__ == "__main__":
    test_frame_extraction()