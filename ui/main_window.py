# ui/main_window.py
import sys
import os
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QSlider, QLabel, QFileDialog, QMessageBox, QSpinBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QImage, QPixmap
import cv2

# 添加项目根目录到路径
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from core.video_analyzer import VideoAnalyzer
from core.frame_extractor import extract_frame
from core.utils import generate_output_path


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Frame Picker - 4K 关键帧抽帧工具")
        self.resize(1000, 700)
        self.setFocusPolicy(Qt.StrongFocus)
        self.video_path = ""
        self.cap = None
        self.total_frames = 0
        self.current_frame = 0
        self.fps = 25.0  # 默认值，后续从视频读取

        self.init_ui()

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # === 顶部按钮 ===
        top_layout = QHBoxLayout()
        self.btn_open = QPushButton("📂 打开视频")
        self.btn_open.clicked.connect(self.open_video)
        top_layout.addWidget(self.btn_open)

        self.label_info = QLabel("未加载视频")
        top_layout.addWidget(self.label_info)
        layout.addLayout(top_layout)

        # === 视频预览 ===
        self.label_preview = QLabel("请先打开一个视频")
        self.label_preview.setAlignment(Qt.AlignCenter)
        self.label_preview.setMinimumSize(800, 450)
        self.label_preview.setStyleSheet("background-color: #000; color: white;")
        layout.addWidget(self.label_preview)

        # === 进度条 ===
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setEnabled(False)
        self.slider.valueChanged.connect(self.on_slider_change)
        layout.addWidget(self.slider)

        # === 控制区域 ===
        ctrl_layout = QHBoxLayout()

        self.btn_save = QPushButton("💾 保存当前帧")
        self.btn_save.clicked.connect(self.save_current_frame)
        self.btn_save.setEnabled(False)
        ctrl_layout.addWidget(self.btn_save)

        # 自动抽帧设置
        ctrl_layout.addWidget(QLabel("自动抽帧数量:"))
        self.spin_num = QSpinBox()
        self.spin_num.setRange(1, 50)
        self.spin_num.setValue(5)
        ctrl_layout.addWidget(self.spin_num)

        self.btn_auto = QPushButton("🤖 自动抽取关键帧")
        self.btn_auto.clicked.connect(self.auto_extract_keyframes)
        self.btn_auto.setEnabled(False)
        ctrl_layout.addWidget(self.btn_auto)

        layout.addLayout(ctrl_layout)

        hint_label = QLabel(
            "💡 快捷键: ←→ 微调(1帧) | Shift+←→ 快速跳(10帧) | 空格/回车 保存"
        )
        hint_label.setAlignment(Qt.AlignCenter)
        hint_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(hint_label)


    def open_video(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择视频文件", "", "视频 (*.mp4 *.mkv *.mov *.avi)"
        )
        if path:
            self.load_video(path)

    def load_video(self, path):
        if self.cap:
            self.cap.release()

        self.video_path = path
        self.cap = cv2.VideoCapture(path)
        if not self.cap.isOpened():
            QMessageBox.critical(self, "错误", "无法打开视频文件！")
            return

        # 获取元数据
        meta = VideoAnalyzer.get_video_metadata(path)
        self.fps = meta.fps
        self.total_frames = meta.total_frames

        self.slider.setMaximum(self.total_frames - 1)
        self.slider.setEnabled(True)
        self.btn_save.setEnabled(True)
        self.btn_auto.setEnabled(True)

        self.current_frame = 0
        self.update_preview()
        self.label_info.setText(
            f"{os.path.basename(path)} | {meta.width}x{meta.height} | "
            f"{meta.total_frames} 帧 | {meta.fps:.2f} fps"
        )

    def update_preview(self):
        if not self.cap:
            return

        self.cap.set(cv2.CAP_PROP_POS_FRAMES, self.current_frame)
        ret, frame = self.cap.read()
        if ret:
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            h, w, ch = frame_rgb.shape
            bytes_per_line = ch * w
            q_img = QImage(frame_rgb.data, w, h, bytes_per_line, QImage.Format_RGB888)
            pixmap = QPixmap.fromImage(q_img)

            scaled_pixmap = pixmap.scaled(
                self.label_preview.size(),
                Qt.KeepAspectRatio,
                Qt.SmoothTransformation
            )
            self.label_preview.setPixmap(scaled_pixmap)

            # 更新状态栏（显示时间）
            timestamp = self.current_frame / self.fps
            self.statusBar().showMessage(
                f"帧: {self.current_frame} / {self.total_frames} | 时间: {timestamp:.2f}s"
            )

    def on_slider_change(self, value):
        self.current_frame = value
        self.update_preview()

    def save_current_frame(self):
        if not self.video_path:
            return
        output_path = generate_output_path(self.video_path, self.current_frame)
        success = extract_frame(self.video_path, self.current_frame, output_path)
        if success:
            QMessageBox.information(self, "成功", f"帧已保存至:\n{output_path}")
        else:
            QMessageBox.critical(self, "失败", "保存帧失败！")

    def auto_extract_keyframes(self):
        if not self.video_path:
            return

        num_samples = self.spin_num.value()
        try:
            keyframes = VideoAnalyzer.sample_keyframes(self.video_path, num_samples)
            saved = 0
            for kf in keyframes:
                out_path = generate_output_path(self.video_path, kf.frame_number)
                if extract_frame(self.video_path, kf.frame_number, out_path):
                    saved += 1
            QMessageBox.information(self, "完成", f"✅ 成功保存 {saved} 张关键帧！")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"自动抽帧失败:\n{str(e)}")
      # 在 class MainWindow 内部，任意位置（建议放在最后）
    def keyPressEvent(self, event):
      """
      处理全局键盘快捷键。
      仅在视频已加载时生效，避免误触发。
      
      支持的快捷键：
      - ← / →：前后跳 1 帧（精细调整）
      - Shift + ← / →：前后跳 10 帧（快速浏览）
      - 空格 / Enter：保存当前帧
      """
      # 如果视频未加载，直接忽略所有按键（防止空操作）
      if not self.cap or self.total_frames <= 0:
          return

      # 获取按下的键码
      key = event.key()
      
      # 检查是否按下了 Shift 键（用于区分快慢跳帧）
      modifiers = event.modifiers()
      is_shift_pressed = bool(modifiers & Qt.ShiftModifier)

      # 根据是否按住 Shift 决定跳帧步长
      step = 10 if is_shift_pressed else 1

      # 处理左箭头（后退）
      if key == Qt.Key_Left:
          new_frame = self.current_frame - step
          # 确保不跳到负数帧
          new_frame = max(0, new_frame)
          if new_frame != self.current_frame:
              self.current_frame = new_frame
              self.slider.setValue(new_frame)  # 触发滑块更新和预览刷新

      # 处理右箭头（前进）
      elif key == Qt.Key_Right:
          new_frame = self.current_frame + step
          # 确保不超过总帧数
          new_frame = min(self.total_frames - 1, new_frame)
          if new_frame != self.current_frame:
              self.current_frame = new_frame
              self.slider.setValue(new_frame)

      # 保存当前帧：支持空格、回车（主键盘）、小键盘回车
      elif key in (Qt.Key_Space, Qt.Key_Return, Qt.Key_Enter):
          self.save_current_frame()

      else:
          # 其他按键交给父类处理（如 Alt+F4 关闭窗口）
          super().keyPressEvent(event)