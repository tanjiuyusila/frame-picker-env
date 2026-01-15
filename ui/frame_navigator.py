# ui/frame_navigator.py
from PyQt5.QtCore import QTimer, QObject, pyqtSignal

class FrameNavigator(QObject):
    """
    处理方向键长按加速逻辑。
    发出 frame_changed(new_frame) 信号供主窗口响应。
    """
    frame_changed = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._on_timeout)
        self.direction = 0  # -1: left, +1: right
        self.total_frames = 0
        self.current_frame = 0
        self.acceleration_counter = 0

    def start_navigation(self, direction: int, current_frame: int, total_frames: int):
        """开始长按导航"""
        self.direction = direction
        self.current_frame = current_frame
        self.total_frames = total_frames
        self.acceleration_counter = 0
        self.timer.start(200)  # 初始延迟 200ms

    def stop_navigation(self):
        """停止导航"""
        self.timer.stop()

    def _on_timeout(self):
        # 第一次触发：慢速（1帧）
        if self.acceleration_counter == 0:
            step = 1
            self.timer.setInterval(200)  # 维持慢速再触发一次
        # 第二次及以后：加速（5帧/50ms）
        else:
            step = 5
            self.timer.setInterval(50)

        self.acceleration_counter += 1

        # 计算新帧
        new_frame = self.current_frame + self.direction * step
        new_frame = max(0, min(self.total_frames - 1, new_frame))

        if new_frame != self.current_frame:
            self.current_frame = new_frame
            self.frame_changed.emit(new_frame)