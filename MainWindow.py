from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QHBoxLayout, QLabel, QSlider, QWidget


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setupUI()

    def setupUI(self):
        self.setWindowTitle("Heat Transfer Simulation")
        self.resize(450, 320)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(20)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # סליידר טמפרטורה לגוף 1 (0 עד 200 מעלות)
        self.body1_slider = QSlider(Qt.Orientation.Vertical)
        self.body1_slider.setRange(0, 200)
        self.body1_slider.setValue(0)
        self.body1_slider.setFixedHeight(180)
        self.body1_slider.valueChanged.connect(self.body1_temperature_changed)

        # ייצוג גרפי של גוף 1
        self.body1_widget = QLabel()
        self.body1_widget.setFixedSize(130, 180)
        self.body1_widget.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 10px;"
        )

        main_layout.addWidget(self.body1_slider)
        main_layout.addWidget(self.body1_widget)

    def body1_temperature_changed(self):
        #השינוי של השלב הזה: חישוב עוצמת האדום ועדכון הצבע
        temperature = self.body1_slider.value()
        red_value = int(temperature * 255 / 200)
        self.body1_widget.setStyleSheet(
            f"background-color: rgb({red_value}, 0, 0); border-radius: 10px;"
        )


if __name__ == "__main__":
    app = QApplication()
    window = MainWindow()
    window.show()
    app.exec()
