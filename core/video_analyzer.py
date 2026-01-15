# core/video_analyzer.py
import subprocess
import json
import re
import logging
from dataclasses import dataclass
from typing import List

logger = logging.getLogger(__name__)


@dataclass
class VideoMetadata:
    width: int
    height: int
    fps: float
    duration: float  # seconds
    total_frames: int
    codec: str


@dataclass
class KeyFrame:
    frame_number: int
    timestamp: float  # seconds


class VideoAnalyzer:
    """
    使用 ffmpeg/ffprobe 分析视频，提取元数据和关键帧（I帧）列表。
    兼容 FFmpeg 8.0+，适配 HEVC（如 iPhone 导出视频）。
    """

    @staticmethod
    def get_video_metadata(video_path: str) -> VideoMetadata:
        """获取视频基本元数据"""
        cmd = [
            "ffmpeg",
            "-i", video_path,
            "-hide_banner",
            "-f", "null",
            "-"
        ]
        result = subprocess.run(cmd, stderr=subprocess.PIPE, text=True)
        stderr = result.stderr

        resolution_match = None
        for line in stderr.splitlines():
            if "Video:" in line and "x" in line:
                res_match = re.search(r"(\d{2,5})x(\d{2,5})", line)
                if res_match:
                    resolution_match = res_match
                    break

        if not resolution_match:
            raise ValueError("无法解析视频分辨率")

        width = int(resolution_match.group(1))
        height = int(resolution_match.group(2))

        fps_match = re.search(r"(\d+\.?\d*)\s*fps", stderr)
        fps = float(fps_match.group(1)) if fps_match else 25.0

        duration_match = re.search(r"Duration:\s*(\d+):(\d+):(\d+\.\d+)", stderr)
        if not duration_match:
            raise ValueError("无法解析视频时长")
        h, m, s = map(float, duration_match.groups())
        duration = h * 3600 + m * 60 + s

        total_frames = int(duration * fps)

        codec_match = re.search(r"Video: ([^,\s]+)", stderr)
        codec = codec_match.group(1) if codec_match else "unknown"

        return VideoMetadata(
            width=width,
            height=height,
            fps=fps,
            duration=duration,
            total_frames=total_frames,
            codec=codec
        )

    @staticmethod
    def get_keyframes(video_path: str) -> List[KeyFrame]:
        """
        使用 ffprobe 提取 I 帧，优先使用 best_effort_timestamp_time（更可靠）。
        """
        cmd = [
            "ffprobe",
            "-v", "quiet",
            "-select_streams", "v:0",
            "-show_frames",
            "-show_entries", "frame=pict_type,best_effort_timestamp_time",
            "-of", "json",
            video_path
        ]

        try:
            result = subprocess.run(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                check=True
            )
            data = json.loads(result.stdout)

            keyframes = []
            for frame in data.get("frames", []):
                # 判断是否为 I 帧
                if frame.get("pict_type") == "I":
                    ts_str = frame.get("best_effort_timestamp_time")
                    if ts_str is not None and ts_str != "N/A":
                        try:
                            timestamp = float(ts_str)
                            # 估算帧号（后续可优化）
                            keyframes.append(KeyFrame(frame_number=-1, timestamp=timestamp))
                        except (ValueError, TypeError):
                            continue

            # 按时间排序
            keyframes.sort(key=lambda kf: kf.timestamp)

            # 补全 frame_number
            if keyframes:
                meta = VideoAnalyzer.get_video_metadata(video_path)
                for kf in keyframes:
                    kf.frame_number = max(0, int(kf.timestamp * meta.fps + 0.5))

            logger.info(f"成功提取 {len(keyframes)} 个关键帧")
            return keyframes

        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"ffprobe 执行失败: {e.stderr}")
        except json.JSONDecodeError:
            raise RuntimeError("无法解析 ffprobe 的 JSON 输出")
        except Exception as e:
            raise RuntimeError(f"提取关键帧时发生未知错误: {e}")

    # 在 class VideoAnalyzer 内部添加
    @staticmethod
    def sample_keyframes(video_path: str, num_samples: int) -> List[KeyFrame]:
        """从关键帧中均匀采样 num_samples 个"""
        keyframes = VideoAnalyzer.get_keyframes(video_path)
        if not keyframes:
            raise RuntimeError("未找到任何关键帧")

        if num_samples >= len(keyframes):
            return keyframes

        step = len(keyframes) // num_samples
        sampled = [keyframes[i * step] for i in range(num_samples)]
        return sampled