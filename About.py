from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

# קישור למאגר של העבודה הזאת ב-GitHub
GITHUB_URL = "https://github.com/barakp1111-sudo/HW5"

# התמונה נטענת מאותה תיקייה של הקובץ, כך שהיא תימצא מכל מקום שממנו מריצים
IMAGE_PATH = Path(__file__).with_name("profile.jpg")


class AboutWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        # כשיש parent, צריך לציין במפורש שזה חלון נפרד ולא ווידג'ט בתוך החלון הראשי
        self.setWindowFlag(Qt.WindowType.Window, True)
        self.initUI()

    def initUI(self):
        self.setWindowTitle("About - Developer Info")
        self.setMinimumWidth(400)
        self.setStyleSheet("background-color: #F4F6F9;")

        main_layout = QVBoxLayout()

        title_lbl = QLabel("Course Assignments - HW5")
        title_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_lbl.setStyleSheet("font-size: 20px; font-weight: bold; color: #1E293B; margin: 10px;")
        main_layout.addWidget(title_lbl)

        subtitle_lbl = QLabel("Heat Transfer Simulation")
        subtitle_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_lbl.setStyleSheet("font-size: 14px; color: #475569; margin-bottom: 6px;")
        main_layout.addWidget(subtitle_lbl)

        self.pic_lbl = QLabel()
        self.pic_lbl.setFixedSize(130, 130)
        self.pic_lbl.setStyleSheet("border: 2px solid #94A3B8; background-color: #E2E8F0;")
        self.pic_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pixmap = QPixmap(str(IMAGE_PATH))
        if not pixmap.isNull():
            self.pic_lbl.setPixmap(
                pixmap.scaled(
                    126,
                    126,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
        else:
            self.pic_lbl.setText("Image not found")

        pic_layout = QHBoxLayout()
        pic_layout.addStretch()
        pic_layout.addWidget(self.pic_lbl)
        pic_layout.addStretch()
        main_layout.addLayout(pic_layout)

        name_row = QHBoxLayout()
        name_title = QLabel("Developer:")
        name_title.setStyleSheet("font-weight: bold; color: #475569; font-size: 14px;")
        name_val = QLabel("Barak Pashur")
        name_val.setStyleSheet("color: #0F172A; font-size: 14px;")
        name_row.addWidget(name_title)
        name_row.addWidget(name_val)
        name_row.addStretch()
        main_layout.addLayout(name_row)

        email_row = QHBoxLayout()
        email_title = QLabel("Email:")
        email_title.setStyleSheet("font-weight: bold; color: #475569; font-size: 14px;")
        email_val = QLabel("barak.pashur@s.afeka.co.il")
        email_val.setStyleSheet("color: #0F172A; font-size: 14px;")
        email_row.addWidget(email_title)
        email_row.addWidget(email_val)
        email_row.addStretch()
        main_layout.addLayout(email_row)

        linkedin_row = QHBoxLayout()
        linkedin_title = QLabel("LinkedIn:")
        linkedin_title.setStyleSheet("font-weight: bold; color: #475569; font-size: 14px;")
        linkedin_val = QLabel('<a href="https://www.linkedin.com">View LinkedIn Profile</a>')
        linkedin_val.setStyleSheet("font-size: 14px;")
        linkedin_val.setOpenExternalLinks(True)
        linkedin_row.addWidget(linkedin_title)
        linkedin_row.addWidget(linkedin_val)
        linkedin_row.addStretch()
        main_layout.addLayout(linkedin_row)

        github_row = QHBoxLayout()
        github_title = QLabel("GitHub:")
        github_title.setStyleSheet("font-weight: bold; color: #475569; font-size: 14px;")
        github_val = QLabel(f'<a href="{GITHUB_URL}">HW5 Repository</a>')
        github_val.setStyleSheet("font-size: 14px;")
        github_val.setToolTip(GITHUB_URL)
        github_val.setOpenExternalLinks(True)
        github_row.addWidget(github_title)
        github_row.addWidget(github_val)
        github_row.addStretch()
        main_layout.addLayout(github_row)

        close_btn = QPushButton("Close")
        close_btn.setStyleSheet(
            "background-color: #2563EB; color: white; font-weight: bold; padding: 8px; border-radius: 6px;"
        )
        close_btn.clicked.connect(self.close)
        main_layout.addWidget(close_btn)

        self.setLayout(main_layout)


if __name__ == "__main__":
    app = QApplication()
    about_win = AboutWindow()
    about_win.show()
    app.exec()
