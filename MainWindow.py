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
        self.resize(700, 400)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(40, 40, 40, 40)
        main_layout.setSpacing(0)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop)

        # --- צד שמאל: גוף 1 ---
        self.body1_slider = QSlider(Qt.Orientation.Vertical)
        self.body1_slider.setRange(0, 200)
        self.body1_slider.setValue(0)
        self.body1_slider.setFixedHeight(180)
        self.body1_slider.valueChanged.connect(self.body1_temperature_changed)

        self.body1_widget = QLabel()
        self.body1_widget.setFixedSize(130, 180)
        self.body1_widget.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 10px;"
        )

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

        self.body1_mass_spin = QDoubleSpinBox()
        self.body1_mass_spin.setRange(0.01, 10000.0)
        self.body1_mass_spin.setDecimals(2)
        self.body1_mass_spin.setSingleStep(0.5)
        self.body1_mass_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_mass_spin.setFixedWidth(130)

        self.body1_heat_capacity_spin = QDoubleSpinBox()
        self.body1_heat_capacity_spin.setRange(0.01, 10000.0)
        self.body1_heat_capacity_spin.setDecimals(2)
        self.body1_heat_capacity_spin.setSingleStep(0.1)
        self.body1_heat_capacity_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_heat_capacity_spin.setFixedWidth(130)

        body1_column = QVBoxLayout()
        body1_column.setSpacing(10)
        body1_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        body1_column.addWidget(self.body1_widget)
        body1_column.addWidget(self.body1_temp_display)
        body1_column.addWidget(self.body1_mass_spin)
        body1_column.addWidget(self.body1_heat_capacity_spin)

        # --- אמצע: המוליך וערך המוליכות ---
        conductor_container = QWidget()
        conductor_container.setFixedSize(140, 180)
        conductor_layout = QVBoxLayout(conductor_container)
        conductor_layout.setContentsMargins(0, 0, 0, 0)
        conductor_layout.setSpacing(0)

        self.conductivity_spin = QDoubleSpinBox()
        self.conductivity_spin.setRange(0.01, 1000.0)
        self.conductivity_spin.setDecimals(2)
        self.conductivity_spin.setSingleStep(0.1)
        self.conductivity_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.conductivity_spin.setFixedWidth(110)

        self.conductor_widget = QLabel()
        self.conductor_widget.setFixedSize(140, 36)
        self.conductor_widget.setStyleSheet("background-color: #94A3B8;")

        conductor_layout.addSpacing(30)
        conductor_layout.addWidget(
            self.conductivity_spin, 0, Qt.AlignmentFlag.AlignHCenter
        )
        conductor_layout.addSpacing(18)
        conductor_layout.addWidget(self.conductor_widget)
        conductor_layout.addStretch()

        middle_column = QVBoxLayout()
        middle_column.setSpacing(10)
        middle_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        middle_column.addWidget(conductor_container)

        # --- צד ימין: גוף 2 ---
        self.body2_slider = QSlider(Qt.Orientation.Vertical)
        self.body2_slider.setRange(0, 200)
        self.body2_slider.setValue(0)
        self.body2_slider.setFixedHeight(180)
        self.body2_slider.valueChanged.connect(self.body2_temperature_changed)

        self.body2_widget = QLabel()
        self.body2_widget.setFixedSize(130, 180)
        self.body2_widget.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 10px;"
        )

        self.body2_temp_display = QDoubleSpinBox()
        self.body2_temp_display.setRange(0.0, 200.0)
        self.body2_temp_display.setDecimals(1)
        self.body2_temp_display.setValue(0.0)
        self.body2_temp_display.setReadOnly(True)
        self.body2_temp_display.setButtonSymbols(
            QAbstractSpinBox.ButtonSymbols.NoButtons
        )
        self.body2_temp_display.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.body2_temp_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_temp_display.setFixedWidth(130)

        self.body2_mass_spin = QDoubleSpinBox()
        self.body2_mass_spin.setRange(0.01, 10000.0)
        self.body2_mass_spin.setDecimals(2)
        self.body2_mass_spin.setSingleStep(0.5)
        self.body2_mass_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_mass_spin.setFixedWidth(130)

        self.body2_heat_capacity_spin = QDoubleSpinBox()
        self.body2_heat_capacity_spin.setRange(0.01, 10000.0)
        self.body2_heat_capacity_spin.setDecimals(2)
        self.body2_heat_capacity_spin.setSingleStep(0.1)
        self.body2_heat_capacity_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_heat_capacity_spin.setFixedWidth(130)

        body2_column = QVBoxLayout()
        body2_column.setSpacing(10)
        body2_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        body2_column.addWidget(self.body2_widget)
        body2_column.addWidget(self.body2_temp_display)
        body2_column.addWidget(self.body2_mass_spin)
        body2_column.addWidget(self.body2_heat_capacity_spin)

        # הרכבת הפריסה הראשית
        main_layout.addWidget(self.body1_slider, 0, Qt.AlignmentFlag.AlignTop)
        main_layout.addSpacing(20)
        main_layout.addLayout(body1_column)
        main_layout.addLayout(middle_column)
        main_layout.addLayout(body2_column)
        main_layout.addSpacing(20)
        main_layout.addWidget(self.body2_slider, 0, Qt.AlignmentFlag.AlignTop)

        # <-- חדש (סעיף 14): הגדרת ערכי ברירת המחדל לאחר יצירת כל הווידג'טים
        self.body1_mass_spin.setValue(10.0)
        self.body1_heat_capacity_spin.setValue(0.4)
        self.body1_slider.setValue(200)

        self.body2_mass_spin.setValue(10.0)
        self.body2_heat_capacity_spin.setValue(0.4)
        self.body2_slider.setValue(0)

        self.conductivity_spin.setValue(1.0)

        # סנכרון ראשוני של הצבעים והמספרים מול הסליידרים
        self.body1_temperature_changed()
        self.body2_temperature_changed()

    def body1_temperature_changed(self):
        temperature = self.body1_slider.value()
        red_value = int(temperature * 255 / 200)
        self.body1_widget.setStyleSheet(
            f"background-color: rgb({red_value}, 0, 0); border-radius: 10px;"
        )
        self.body1_temp_display.setValue(temperature)

    def body2_temperature_changed(self):
        temperature = self.body2_slider.value()
        red_value = int(temperature * 255 / 200)
        self.body2_widget.setStyleSheet(
            f"background-color: rgb({red_value}, 0, 0); border-radius: 10px;"
        )
        self.body2_temp_display.setValue(temperature)


if __name__ == "__main__":
    app = QApplication()
    window = MainWindow()
    window.show()
    app.exec()
