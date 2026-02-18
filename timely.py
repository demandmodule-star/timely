import sys
from PyQt6.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout
from PyQt6.QtCore import Qt, QTimer, QTime, QDate, QPoint
from PyQt6.QtGui import QFont, QMouseEvent, QPainter, QColor, QPainterPath, QFontMetrics, QLinearGradient

class StrokedTextLabel(QLabel):
    """A custom QLabel that draws text with a liquid glass effect."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.m_shadow_color = QColor(0, 0, 0, 100)
        self.m_gradient_start_color = QColor(225, 225, 225, 150)
        self.m_gradient_end_color = QColor(215, 215, 215, 100)
        self.m_shadow_offset = 2.0

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        font = self.font()
        metrics = QFontMetrics(font)
        rect = self.contentsRect()

        text_width = metrics.horizontalAdvance(self.text())
        x = rect.x() + (rect.width() - text_width) / 2
        y = rect.y() + (rect.height() + metrics.ascent() - metrics.descent()) / 2

        path = QPainterPath()
        path.addText(x, y, font, self.text())

        # 1. Draw Drop Shadow
        painter.save()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(self.m_shadow_color)
        painter.drawPath(path.translated(self.m_shadow_offset, self.m_shadow_offset))
        painter.restore()

        # 2. Draw Main Text with Gradient
        text_bounding_rect = path.boundingRect()
        gradient = QLinearGradient(text_bounding_rect.topLeft(), text_bounding_rect.bottomLeft())
        gradient.setColorAt(0, self.m_gradient_start_color)
        gradient.setColorAt(1, self.m_gradient_end_color)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(gradient)
        painter.drawPath(path)

class GlassTimeWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Time Widget")

        # CRITICAL FLAGS: 
        # Tool: Keeps it off the taskbar and helps ignore Win+D
        # Frameless: Removes borders
        # WindowStaysOnBottom: Keeps it on the desktop layer
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.Tool | 
            Qt.WindowType.WindowStaysOnBottomHint |
            Qt.WindowType.WindowDoesNotAcceptFocus
        )

        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("background-color: transparent;")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.time_label = StrokedTextLabel(self)
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setFont(QFont("Orbitron", 80, QFont.Weight.Bold))

        self.date_label = StrokedTextLabel(self)
        self.date_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.date_label.setFont(QFont("Orbitron", 24))

        layout.addWidget(self.time_label)
        layout.addWidget(self.date_label)

        # Update Timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)

        self.update_time()
        self.center_widget()
        self.old_pos = None

    # --- THE "STAY ON DESKTOP" LOGIC ---

    def changeEvent(self, event):
        """Intercepts the 'Minimize' event from Windows/macOS and cancels it."""
        if event.type() == event.Type.WindowStateChange:
            if self.windowState() & Qt.WindowState.WindowMinimized:
                # Use a single-shot timer to reset the state instantly
                QTimer.singleShot(0, self.restore_from_minimize)
        super().changeEvent(event)

    def restore_from_minimize(self):
        """Forces the window back to normal and ensures it stays at the bottom."""
        self.setWindowState(Qt.WindowState.WindowNoState)
        self.show()
        self.lower() # Re-pins it to the desktop level

    # ----------------------------------

    def center_widget(self):
        self.adjustSize()
        screen = QApplication.primaryScreen().geometry()
        target_x = (screen.width() - self.width()) / 2
        target_y = (screen.height() / 2 - self.height()) / 2
        self.move(int(target_x), int(target_y))

    def update_time(self):
        current_time = QTime.currentTime().toString("hh:mm")
        current_date = QDate.currentDate().toString("ddd, MMM d")
        self.time_label.setText(current_time)
        self.date_label.setText(current_date)

    def mousePressEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = event.globalPosition().toPoint()

    def mouseMoveEvent(self, event: QMouseEvent):
        if self.old_pos and event.buttons() == Qt.MouseButton.LeftButton:
            delta = event.globalPosition().toPoint() - self.old_pos
            self.move(self.x() + delta.x(), self.y() + delta.y())
            self.old_pos = event.globalPosition().toPoint()

    def mouseReleaseEvent(self, event: QMouseEvent):
        if event.button() == Qt.MouseButton.LeftButton:
            self.old_pos = None

def main():
    app = QApplication(sys.argv)
    widget = GlassTimeWidget()
    widget.show()
    # Explicitly lower it right after showing
    widget.lower() 
    sys.exit(app.exec())

if __name__ == "__main__":
    main()