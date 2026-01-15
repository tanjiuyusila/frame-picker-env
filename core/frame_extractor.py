# core/frame_extractor.py
import cv2
import os

def extract_frame(video_path: str, frame_number: int, output_path: str) -> bool:
    """
    从视频中抽取指定帧，保存为无损 PNG
    :param video_path: 输入视频路径（如 "sora.mp4"）
    :param frame_number: 要抽取的帧号（从 0 开始）
    :param output_path: 输出 PNG 路径（如 "output/sora_000088.png"）
    :return: 是否成功
    """
    # 1. 打开视频
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"❌ 无法打开视频: {video_path}")
        return False

    # 2. 跳转到目标帧
    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
    
    # 3. 读取一帧
    success, frame = cap.read()
    cap.release()  # 关闭视频文件

    if not success:
        print(f"❌ 无法读取帧 {frame_number}")
        return False

    # 4. 确保输出目录存在
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # 5. 保存为 PNG（cv2.imwrite 默认无损！）
    saved = cv2.imwrite(output_path, frame)
    if saved:
        print(f"✅ 已保存帧 {frame_number} 到 {output_path}")
    else:
        print(f"❌ 保存失败: {output_path}")
    return saved