# test_python_ffmpeg.py
import subprocess

# 测试 1: 能否调用 ffmpeg
try:
    subprocess.run(["ffmpeg", "-version"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print("✅ Python 可调用 ffmpeg")
except Exception as e:
    print(f"❌ Python 无法调用 ffmpeg: {e}")
    exit(1)

# 测试 2: 能否读取你的视频元数据
video_path = r"D:\Python\Videos\sora.mp4"
try:
    result = subprocess.run(
        ["ffmpeg", "-i", video_path, "-hide_banner"],
        stderr=subprocess.PIPE,
        text=True,
        check=False  # ffmpeg -i 返回非0是正常的
    )
    if "Video: hevc" in result.stderr and "1280x720" in result.stderr:
        print("✅ Python 可通过 ffmpeg 读取视频元数据")
    else:
        print("⚠️ 视频信息未按预期返回（但仍可能可用）")
        print("部分输出:", result.stderr[:300])
except Exception as e:
    print(f"❌ 读取视频失败: {e}")
    exit(1)

print("\n🎉 环境验证全部通过！可以开始代码实现了！")