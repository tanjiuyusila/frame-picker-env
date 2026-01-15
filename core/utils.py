# core/utils.py
import os
from pathlib import Path

def generate_output_path(video_path: str, frame_number: int) -> str:
    """生成输出 PNG 路径，例如: video.mp4 → video_000123.png"""
    video_stem = Path(video_path).stem
    output_dir = os.path.dirname(video_path)
    filename = f"{video_stem}_{frame_number:06d}.png"
    return os.path.join(output_dir, filename)