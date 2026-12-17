import subprocess
from pathlib import Path

from PySide6.QtCore import QRect, Qt
from PySide6.QtGui import (
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

# <-- כדאי להחליף את הטקסטים כאן לפרטים הסופיים שלך
AUTHOR_NAME = "ברק פשחור"
GITHUB_URL = "https://github.com/YOUR_USERNAME/HW5"


class AboutWindow(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setupUI()

    def setupUI(self):
        self.setObjectName("mainWindow")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("About - Heat Transfer Simulation")
        self.resize(420, 470)
        self.setMinimumSize(400, 450)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)
        layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        title_label = QLabel("Heat Transfer Simulation")
        title_label.setObjectName("bodyTitle")
        title_label.setStyleSheet("font-size: 18px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle_label = QLabel("Practical Programming • Lesson 5 (HW5)")
        subtitle_label.setObjectName("fieldLabel")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        image_label = QLabel()
        image_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        image_label.setPixmap(self.load_about_pixmap())

        description_label = QLabel(
            "Interactive simulation of thermal conduction between two bodies "
            "connected by a conductor, featuring a live temperature graph "
            "and CSV data export."
        )
        description_label.setWordWrap(True)
        description_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        description_label.setStyleSheet("color: #0F3556; padding: 2px 6px;")

        author_label = QLabel(f"<b>Created by:</b> {AUTHOR_NAME}")
        author_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        github_url = self.get_github_url()
        link_label = QLabel(
            f'<a href="{github_url}" style="color: #0284C7; font-weight: bold; '
            f'text-decoration: none;">View Project on GitHub</a>'
        )
        link_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        link_label.setTextFormat(Qt.TextFormat.RichText)
        link_label.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextBrowserInteraction
        )
        link_label.setOpenExternalLinks(True)
        link_label.setToolTip(github_url)

        close_button = QPushButton("Close")
        close_button.setFixedWidth(130)
        close_button.setCursor(Qt.CursorShape.PointingHandCursor)
        close_button.clicked.connect(self.close)

        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addSpacing(4)
        layout.addWidget(image_label)
        layout.addSpacing(4)
        layout.addWidget(description_label)
        layout.addWidget(author_label)
        layout.addWidget(link_label)
        layout.addStretch()
        layout.addWidget(close_button, 0, Qt.AlignmentFlag.AlignHCenter)

    def get_github_url(self):
        if "YOUR_USERNAME" not in GITHUB_URL:
            return GITHUB_URL
        try:
            url = subprocess.check_output(
                ["git", "remote", "get-url", "origin"],
                cwd=Path(__file__).parent,
                stderr=subprocess.DEVNULL,
                text=True,
                timeout=2,
            ).strip()
            if url.endswith(".git"):
                url = url[:-4]
            if url.startswith(("https://", "http://")):
                return url
            if url.startswith("git@github.com:"):
                return "https://github.com/" + url.removeprefix("git@github.com:")
        except (OSError, subprocess.SubprocessError):
            pass
        return GITHUB_URL

    def load_about_pixmap(self):
        base_dir = Path(__file__).parent
        for filename in (
            "about_image.png",
            "about_image.jpg",
            "about_image.jpeg",
            "about_image.webp",
        ):
            img_path = base_dir / filename
            if img_path.exists():
                pixmap = QPixmap(str(img_path))
                if not pixmap.isNull():
                    return pixmap.scaled(
                        320,
                        180,
                        Qt.AspectRatioMode.KeepAspectRatio,
                        Qt.TransformationMode.SmoothTransformation,
                    )
        return self.create_default_pixmap()

    def create_default_pixmap(self):
        width, height = 320, 150
        pixmap = QPixmap(width, height)
        pixmap.fill(Qt.GlobalColor.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # רקע כרטיס תכלת רך עם פינות מעוגלות
        card_gradient = QLinearGradient(0, 0, width, height)
        card_gradient.setColorAt(0.0, QColor("#E0F2FE"))
        card_gradient.setColorAt(1.0, QColor("#BAE6FD"))
        painter.setBrush(card_gradient)
        painter.setPen(QPen(QColor("#7DD3FC"), 2))
        painter.drawRoundedRect(2, 2, width - 4, height - 4, 16, 16)

        # מוליך אפור באמצע שמחבר בין שני הגופים
        painter.setBrush(QColor("#94A3B8"))
        painter.setPen(QPen(QColor("#64748B"), 1.5))
        painter.drawRect(110, 62, 100, 26)

        # חץ כיוון מעבר החום על המוליך
        painter.setPen(QPen(QColor("#FFFFFF"), 2.5))
        painter.drawLine(132, 75, 188, 75)
        painter.drawLine(180, 68, 188, 75)
        painter.drawLine(180, 82, 188, 75)

        # גוף 1 (חם - אדום)
        hot_grad = QLinearGradient(42, 34, 42, 116)
        hot_grad.setColorAt(0.0, QColor("#EF4444"))
        hot_grad.setColorAt(1.0, QColor("#991B1B"))
        painter.setBrush(hot_grad)
        painter.setPen(QPen(QColor("#FFFFFF"), 2.5))
        painter.drawRoundedRect(42, 34, 72, 82, 12, 12)

        # גוף 2 (קר - תכלת כהה)
        cold_grad = QLinearGradient(206, 34, 206, 116)
        cold_grad.setColorAt(0.0, QColor("#38BDF8"))
        cold_grad.setColorAt(1.0, QColor("#0369A1"))
        painter.setBrush(cold_grad)
        painter.setPen(QPen(QColor("#FFFFFF"), 2.5))
        painter.drawRoundedRect(206, 34, 72, 82, 12, 12)

        # כיתוב קצר על הגופים
        painter.setPen(QColor("#FFFFFF"))
        font = QFont("Segoe UI", 10)
        font.setBold(True)
        painter.setFont(font)
        painter.drawText(QRect(42, 34, 72, 82), Qt.AlignmentFlag.AlignCenter, "200°C")
        painter.drawText(QRect(206, 34, 72, 82), Qt.AlignmentFlag.AlignCenter, "0°C")

        painter.end()
        return pixmap


if __name__ == "__main__":
    app = QApplication()
    app.setStyle("Fusion")

    style_path = Path(__file__).with_name("style.qss")
    if style_path.exists():
        app.setStyleSheet(style_path.read_text(encoding="utf-8"))

    dialog = AboutWindow()
    dialog.show()
    app.exec()
