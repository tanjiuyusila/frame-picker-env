# test_analyzer.py
import os
import sys

# 把当前目录加入 Python 搜索路径，这样能 import core
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core.video_analyzer import VideoAnalyzer

def test_video_analyzer():
    # 🔴【重要】改成你自己的视频路径！
    video_path = r"D:\Python\Videos\sora.mp4"

    if not os.path.exists(video_path):
        print(f"❌ 错误：视频文件不存在！请修改 video_path 变量")
        return

    print("🔍 正在分析视频元数据...")
    meta = VideoAnalyzer.get_video_metadata(video_path)
    print(f"✅ 分辨率: {meta.width}x{meta.height}")
    print(f"✅ 帧率: {meta.fps:.2f} fps")
    print(f"✅ 时长: {meta.duration:.2f} 秒")
    print(f"✅ 总帧数: {meta.total_frames}")
    print(f"✅ 编码: {meta.codec}")

    print("\n🔍 正在提取关键帧（I帧）...")
    keyframes = VideoAnalyzer.get_keyframes(video_path)
    print(f"✅ 共找到 {len(keyframes)} 个关键帧")

    # 打印前5个（避免太多）
    for i, kf in enumerate(keyframes[:5]):
        print(f"   帧 {kf.frame_number:6d} @ {kf.timestamp:6.2f}s")

    if len(keyframes) > 5:
        print(f"   ... 还有 {len(keyframes) - 5} 个")

if __name__ == "__main__":
    test_video_analyzer()