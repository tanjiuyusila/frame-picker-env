# ui/save_feedback.py
from PyQt5.QtWidgets import QLabel, QWidget
from PyQt5.QtCore import QPropertyAnimation, QEasingCurve, QPoint, Qt, QTimer
from PyQt5.QtGui import QPixmap, QPainter, QTransform


class SaveFeedbackOverlay(QLabel):
    """
    保存成功时的动画反馈组件。
    显示一个缩略图，从中心放大后飞向左下角并消失。
    """

    def __init__(self, parent: QWidget, thumbnail_pixmap: QPixmap):
        super().__init__(parent)
        self.setParent(parent)
        self.setPixmap(thumbnail_pixmap)
        self.setScaledContents(False)  # 保持原始比例
        
        # 初始隐藏
        self.hide()
        
        # 设置样式：圆角 + 阴影感（可选）
        self.setStyleSheet("""
            border-radius: 8px;
            background-color: rgba(0, 0, 0, 100);
        """)

    def start_animation(self, start_pos: QPoint, end_pos: QPoint):
        """
        启动保存反馈动画
        :param start_pos: 动画起始中心点（通常是预览区中心）
        :param end_pos: 动画结束位置（左下角）
        """
        self.move(start_pos - QPoint(self.width() // 2, self.height() // 2))
        self.show()

        # === 动画1：先轻微放大（弹性效果）===
        anim1 = QPropertyAnimation(self, b"pos")
        anim1.setDuration(0)  # 瞬间到位，靠 scale 做效果

        scale_anim = QPropertyAnimation(self, b"geometry")
        scale_anim.setStartValue(
            self.geometry().adjusted(-10, -10, 10, 10)  # 放大 20px
        )
        scale_anim.setEndValue(self.geometry())
        scale_anim.setDuration(150)
        scale_anim.setEasingCurve(QEasingCurve.OutCubic)

        # === 动画2：飞向左下角 + 缩小 + 淡出 ===
        fly_anim = QPropertyAnimation(self, b"pos")
        fly_anim.setStartValue(self.pos())
        fly_anim.setEndValue(end_pos - QPoint(self.width(), self.height()))
        fly_anim.setDuration(400)
        fly_anim.setEasingCurve(QEasingCurve.InOutQuad)

        # 缩小动画
        shrink_anim = QPropertyAnimation(self, b"geometry")
        shrink_anim.setStartValue(self.geometry())
        shrink_anim.setEndValue(
            self.geometry().adjusted(5, 5, -5, -5)  # 缩小一点
        )
        shrink_anim.setDuration(400)
        shrink_anim.setEasingCurve(QEasingCurve.InOutQuad)

        # 淡出
        fade_timer = QTimer(self)
        fade_timer.timeout.connect(self._fade_out)
        fade_timer.setSingleShot(True)
        fade_timer.start(300)  # 300ms 后开始淡出

        # 启动动画
        scale_anim.start()
        QTimer.singleShot(150, lambda: [fly_anim.start(), shrink_anim.start()])

    def _fade_out(self):
        """淡出并隐藏"""
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setStyleSheet("background: transparent;")
        self.clear()
        self.hide()