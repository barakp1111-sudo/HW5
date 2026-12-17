from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from About import AboutWindow  # <-- חדש: ייבוא חלון האודות
from Body import Body
from GraphWindow import GraphWindow


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.dt = 0.01
        self.elapsed_time = 0.0
        self.tick_count = 0
        self._closing = False

        self.body1 = None
        self.body2 = None

        self.timer = QTimer(self)
        self.timer.setInterval(10)
        self.timer.timeout.connect(self.on_timer_tick)

        self.graph_window = GraphWindow(main_window=self)
        self.graph_window.cleared.connect(self.on_graph_cleared)

        self.about_window = None  # <-- חדש: ייווצר בלחיצה הראשונה על About

        self.setupUI()

    def make_field_label(self, text):
        label = QLabel(text)
        label.setObjectName("fieldLabel")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFixedHeight(20)
        return label

    def setupUI(self):
        self.setObjectName("mainWindow")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Heat Transfer Simulation")
        self.resize(720, 560)

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(35, 35, 35, 30)
        outer_layout.setSpacing(24)

        bodies_layout = QHBoxLayout()
        bodies_layout.setContentsMargins(0, 0, 0, 0)
        bodies_layout.setSpacing(0)
        bodies_layout.setAlignment(
            Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop
        )

        # --- צד שמאל: גוף 1 ---
        self.body1_slider = QSlider(Qt.Orientation.Vertical)
        self.body1_slider.setRange(0, 200)
        self.body1_slider.setValue(0)
        self.body1_slider.setFixedHeight(180)
        self.body1_slider.valueChanged.connect(self.body1_temperature_changed)

        body1_slider_column = QVBoxLayout()
        body1_slider_column.setSpacing(0)
        body1_slider_column.addSpacing(30)
        body1_slider_column.addWidget(
            self.body1_slider, 0, Qt.AlignmentFlag.AlignHCenter
        )
        body1_slider_column.addStretch()

        self.body1_title = QLabel("Body 1")
        self.body1_title.setObjectName("bodyTitle")
        self.body1_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_title.setFixedHeight(22)

        self.body1_widget = QLabel()
        self.body1_widget.setFixedSize(150, 180)
        self.body1_widget.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 10px; border: 2px solid #FFFFFF;"
        )

        self.body1_temp_display = QDoubleSpinBox()
        self.body1_temp_display.setObjectName("tempDisplay")
        self.body1_temp_display.setRange(0.0, 200.0)
        self.body1_temp_display.setDecimals(1)
        self.body1_temp_display.setValue(0.0)
        self.body1_temp_display.setReadOnly(True)
        self.body1_temp_display.setButtonSymbols(
            QAbstractSpinBox.ButtonSymbols.NoButtons
        )
        self.body1_temp_display.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.body1_temp_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_temp_display.setFixedWidth(150)

        self.body1_mass_spin = QDoubleSpinBox()
        self.body1_mass_spin.setRange(0.01, 10000.0)
        self.body1_mass_spin.setDecimals(2)
        self.body1_mass_spin.setSingleStep(0.5)
        self.body1_mass_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_mass_spin.setFixedWidth(150)

        self.body1_heat_capacity_spin = QDoubleSpinBox()
        self.body1_heat_capacity_spin.setRange(0.01, 10000.0)
        self.body1_heat_capacity_spin.setDecimals(2)
        self.body1_heat_capacity_spin.setSingleStep(0.1)
        self.body1_heat_capacity_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_heat_capacity_spin.setFixedWidth(150)

        body1_column = QVBoxLayout()
        body1_column.setSpacing(0)
        body1_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        body1_column.addWidget(self.body1_title)
        body1_column.addSpacing(8)
        body1_column.addWidget(self.body1_widget)
        body1_column.addSpacing(14)
        body1_column.addWidget(self.make_field_label("Temperature (°C)"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_temp_display)
        body1_column.addSpacing(8)
        body1_column.addWidget(self.make_field_label("Mass (g)"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_mass_spin)
        body1_column.addSpacing(8)
        body1_column.addWidget(self.make_field_label("Heat cap. (J/g·°C)"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_heat_capacity_spin)

        # --- אמצע: המוליך וערך המוליכות ---
        conductor_container = QWidget()
        conductor_container.setFixedSize(140, 210)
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
        self.conductor_widget.setObjectName("conductor")
        self.conductor_widget.setFixedSize(140, 36)

        conductor_layout.addSpacing(32)
        conductor_layout.addWidget(self.make_field_label("Conductivity (W/°C)"))
        conductor_layout.addSpacing(4)
        conductor_layout.addWidget(
            self.conductivity_spin, 0, Qt.AlignmentFlag.AlignHCenter
        )
        conductor_layout.addSpacing(20)
        conductor_layout.addWidget(self.conductor_widget)
        conductor_layout.addStretch()

        middle_column = QVBoxLayout()
        middle_column.setSpacing(0)
        middle_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        middle_column.addWidget(conductor_container)

        # --- צד ימין: גוף 2 ---
        self.body2_slider = QSlider(Qt.Orientation.Vertical)
        self.body2_slider.setRange(0, 200)
        self.body2_slider.setValue(0)
        self.body2_slider.setFixedHeight(180)
        self.body2_slider.valueChanged.connect(self.body2_temperature_changed)

        body2_slider_column = QVBoxLayout()
        body2_slider_column.setSpacing(0)
        body2_slider_column.addSpacing(30)
        body2_slider_column.addWidget(
            self.body2_slider, 0, Qt.AlignmentFlag.AlignHCenter
        )
        body2_slider_column.addStretch()

        self.body2_title = QLabel("Body 2")
        self.body2_title.setObjectName("bodyTitle")
        self.body2_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_title.setFixedHeight(22)

        self.body2_widget = QLabel()
        self.body2_widget.setFixedSize(150, 180)
        self.body2_widget.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 10px; border: 2px solid #FFFFFF;"
        )

        self.body2_temp_display = QDoubleSpinBox()
        self.body2_temp_display.setObjectName("tempDisplay")
        self.body2_temp_display.setRange(0.0, 200.0)
        self.body2_temp_display.setDecimals(1)
        self.body2_temp_display.setValue(0.0)
        self.body2_temp_display.setReadOnly(True)
        self.body2_temp_display.setButtonSymbols(
            QAbstractSpinBox.ButtonSymbols.NoButtons
        )
        self.body2_temp_display.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.body2_temp_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_temp_display.setFixedWidth(150)

        self.body2_mass_spin = QDoubleSpinBox()
        self.body2_mass_spin.setRange(0.01, 10000.0)
        self.body2_mass_spin.setDecimals(2)
        self.body2_mass_spin.setSingleStep(0.5)
        self.body2_mass_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_mass_spin.setFixedWidth(150)

        self.body2_heat_capacity_spin = QDoubleSpinBox()
        self.body2_heat_capacity_spin.setRange(0.01, 10000.0)
        self.body2_heat_capacity_spin.setDecimals(2)
        self.body2_heat_capacity_spin.setSingleStep(0.1)
        self.body2_heat_capacity_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_heat_capacity_spin.setFixedWidth(150)

        body2_column = QVBoxLayout()
        body2_column.setSpacing(0)
        body2_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        body2_column.addWidget(self.body2_title)
        body2_column.addSpacing(8)
        body2_column.addWidget(self.body2_widget)
        body2_column.addSpacing(14)
        body2_column.addWidget(self.make_field_label("Temperature (°C)"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_temp_display)
        body2_column.addSpacing(8)
        body2_column.addWidget(self.make_field_label("Mass (g)"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_mass_spin)
        body2_column.addSpacing(8)
        body2_column.addWidget(self.make_field_label("Heat cap. (J/g·°C)"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_heat_capacity_spin)

        # הרכבת אזור הגופים
        bodies_layout.addLayout(body1_slider_column)
        bodies_layout.addSpacing(20)
        bodies_layout.addLayout(body1_column)
        bodies_layout.addLayout(middle_column)
        bodies_layout.addLayout(body2_column)
        bodies_layout.addSpacing(20)
        bodies_layout.addLayout(body2_slider_column)

        # שורת כפתורים בתחתית
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(14)
        controls_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.start_stop_button = QPushButton("Start")
        self.start_stop_button.setFixedWidth(140)
        self.start_stop_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_stop_button.clicked.connect(self.toggle_simulation)

        self.graph_button = QPushButton("Show Graph")
        self.graph_button.setFixedWidth(140)
        self.graph_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.graph_button.clicked.connect(self.show_graph)

        # <-- חדש: כפתור פתיחת חלון About
        self.about_button = QPushButton("About")
        self.about_button.setFixedWidth(140)
        self.about_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.about_button.clicked.connect(self.show_about)

        controls_layout.addWidget(self.start_stop_button)
        controls_layout.addWidget(self.graph_button)
        controls_layout.addWidget(self.about_button)  # <-- חדש

        outer_layout.addLayout(bodies_layout)
        outer_layout.addLayout(controls_layout)

        # הגדרת ערכי ברירת המחדל לאחר יצירת כל הווידג'טים
        self.body1_mass_spin.setValue(10.0)
        self.body1_heat_capacity_spin.setValue(0.4)
        self.body1_slider.setValue(200)

        self.body2_mass_spin.setValue(10.0)
        self.body2_heat_capacity_spin.setValue(0.4)
        self.body2_slider.setValue(0)

        self.conductivity_spin.setValue(1.0)

        # יצירת מופעי Body לפי ערכי ברירת המחדל
        self.body1 = Body(
            self.body1_mass_spin.value(),
            self.body1_heat_capacity_spin.value(),
            float(self.body1_slider.value()),
        )
        self.body2 = Body(
            self.body2_mass_spin.value(),
            self.body2_heat_capacity_spin.value(),
            float(self.body2_slider.value()),
        )

        # סנכרון ראשוני של הצבעים והמספרים מול הסליידרים
        self.body1_temperature_changed()
        self.body2_temperature_changed()

    def position_windows(self):
        screen = QApplication.primaryScreen().availableGeometry()
        gap = 16
        total_width = self.width() + gap + self.graph_window.width()
        start_x = max(screen.left() + 10, screen.left() + (screen.width() - total_width) // 2)
        top_y = max(screen.top() + 30, screen.top() + (screen.height() - self.height()) // 2)
        self.move(start_x, top_y)
        self.graph_window.move(start_x + self.width() + gap, top_y)

    def show_graph(self):
        self.graph_window.show()
        self.graph_window.raise_()
        self.graph_window.activateWindow()

    # <-- חדש: פתיחת חלון About (לא חוסם את הסימולציה)
    def show_about(self):
        if self.about_window is None:
            self.about_window = AboutWindow(parent=self)
        self.about_window.show()
        self.about_window.raise_()
        self.about_window.activateWindow()

    def on_graph_cleared(self):
        self.elapsed_time = 0.0
        self.tick_count = 0
        if self.timer.isActive():
            self.graph_window.start_new_run()
            self.graph_window.add_data_point(
                self.elapsed_time,
                self.body1.temperature,
                self.body2.temperature,
                redraw=True,
            )

    def update_body_visuals(self, widget, temp_display, temperature):
        clamped_temp = max(0.0, min(200.0, temperature))
        red_value = int(clamped_temp * 255 / 200)
        widget.setStyleSheet(
            f"background-color: rgb({red_value}, 0, 0); border-radius: 10px; border: 2px solid #FFFFFF;"
        )
        temp_display.setValue(temperature)

    def body1_temperature_changed(self):
        temperature = self.body1_slider.value()
        if self.body1 is not None:
            self.body1.temperature = float(temperature)
        self.update_body_visuals(self.body1_widget, self.body1_temp_display, temperature)

    def body2_temperature_changed(self):
        temperature = self.body2_slider.value()
        if self.body2 is not None:
            self.body2.temperature = float(temperature)
        self.update_body_visuals(self.body2_widget, self.body2_temp_display, temperature)

    def toggle_simulation(self):
        if self.timer.isActive():
            self.timer.stop()
            self.start_stop_button.setText("Start")
            self.graph_window.refresh_plot()
            print("Simulation stopped.")
        else:
            self.body1.mass = self.body1_mass_spin.value()
            self.body1.heat_capacity = self.body1_heat_capacity_spin.value()
            self.body2.mass = self.body2_mass_spin.value()
            self.body2.heat_capacity = self.body2_heat_capacity_spin.value()

            self.graph_window.start_new_run()
            self.graph_window.add_data_point(
                self.elapsed_time,
                self.body1.temperature,
                self.body2.temperature,
                redraw=True,
            )

            self.timer.start()
            self.start_stop_button.setText("Stop")
            print("Simulation started (100 Hz, dt = 0.01s).")

    def on_timer_tick(self):
        self.body1.mass = self.body1_mass_spin.value()
        self.body1.heat_capacity = self.body1_heat_capacity_spin.value()
        self.body2.mass = self.body2_mass_spin.value()
        self.body2.heat_capacity = self.body2_heat_capacity_spin.value()
        conductivity = self.conductivity_spin.value()

        t1 = self.body1.temperature
        t2 = self.body2.temperature
        delta_q = conductivity * (t1 - t2) * self.dt

        c1 = self.body1.mass * self.body1.heat_capacity
        c2 = self.body2.mass * self.body2.heat_capacity
        max_delta_q = (c1 * c2 / (c1 + c2)) * (t1 - t2)
        if abs(delta_q) > abs(max_delta_q):
            delta_q = max_delta_q

        new_t1 = self.body1.add_heat(-delta_q)
        new_t2 = self.body2.add_heat(delta_q)

        self.update_body_visuals(self.body1_widget, self.body1_temp_display, new_t1)
        self.update_body_visuals(self.body2_widget, self.body2_temp_display, new_t2)

        self.body1_slider.blockSignals(True)
        self.body1_slider.setValue(round(new_t1))
        self.body1_slider.blockSignals(False)

        self.body2_slider.blockSignals(True)
        self.body2_slider.setValue(round(new_t2))
        self.body2_slider.blockSignals(False)

        self.tick_count += 1
        self.elapsed_time += self.dt

        self.graph_window.add_data_point(
            self.elapsed_time,
            new_t1,
            new_t2,
            redraw=(self.tick_count % 10 == 0),
        )

        if self.tick_count % 50 == 0:
            print(
                f"t={self.elapsed_time:.1f}s | Body 1: {new_t1:.2f}°C | Body 2: {new_t2:.2f}°C | Sum: {new_t1 + new_t2:.2f}°C"
            )

    def closeEvent(self, event):
        if not self._closing:
            self._closing = True
            self.timer.stop()
            if self.graph_window is not None:
                self.graph_window.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication()
    app.setStyle("Fusion")

    style_path = Path(__file__).with_name("style.qss")
    if style_path.exists():
        app.setStyleSheet(style_path.read_text(encoding="utf-8"))

    window = MainWindow()
    window.position_windows()
    window.show()
    window.graph_window.show()
    app.exec()
