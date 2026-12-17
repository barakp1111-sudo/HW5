from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QSlider,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setupUI()

    def setupUI(self):
        self.setWindowTitle("Heat Transfer Simulation")
        self.resize(450, 390)  # <-- הוגדל מעט בגובה כדי לתת מקום לשדות החדשים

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

        # ווידג'ט מספרי לקריאה בלבד לטמפרטורה
        self.body1_temp_display = QDoubleSpinBox()
        self.body1_temp_display.setRange(0.0, 200.0)
        self.body1_temp_display.setDecimals(1)
        self.body1_temp_display.setValue(0.0)
        self.body1_temp_display.setReadOnly(True)
        self.body1_temp_display.setButtonSymbols(
            QAbstractSpinBox.ButtonSymbols.NoButtons
        )
        self.body1_temp_display.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.body1_temp_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_temp_display.setFixedWidth(130)

        # <-- חדש (סעיף 10): שדה מספרי למסה של גוף 1
        self.body1_mass_spin = QDoubleSpinBox()
        self.body1_mass_spin.setRange(0.01, 10000.0)
        self.body1_mass_spin.setDecimals(2)
        self.body1_mass_spin.setSingleStep(0.5)
        self.body1_mass_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_mass_spin.setFixedWidth(130)

        # <-- חדש (סעיף 10): שדה מספרי לקיבול החום של גוף 1
        self.body1_heat_capacity_spin = QDoubleSpinBox()
        self.body1_heat_capacity_spin.setRange(0.01, 10000.0)
        self.body1_heat_capacity_spin.setDecimals(2)
        self.body1_heat_capacity_spin.setSingleStep(0.1)
        self.body1_heat_capacity_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_heat_capacity_spin.setFixedWidth(130)

        # עמודה שממקמת את המספרים מתחת לגוף
        body1_column = QVBoxLayout()
        body1_column.setSpacing(10)
        body1_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        body1_column.addWidget(self.body1_widget)
        body1_column.addWidget(self.body1_temp_display)
        body1_column.addWidget(self.body1_mass_spin)           # <-- חדש
        body1_column.addWidget(self.body1_heat_capacity_spin)  # <-- חדש

        main_layout.addWidget(self.body1_slider, 0, Qt.AlignmentFlag.AlignTop)
        main_layout.addLayout(body1_column)

    def body1_temperature_changed(self):
        temperature = self.body1_slider.value()
        red_value = int(temperature * 255 / 200)
        self.body1_widget.setStyleSheet(
            f"background-color: rgb({red_value}, 0, 0); border-radius: 10px;"
        )
        self.body1_temp_display.setValue(temperature)


if __name__ == "__main__":
    app = QApplication()
    window = MainWindow()
    window.show()
    app.exec()
