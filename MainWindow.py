from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import (
    QAbstractSpinBox,
    QApplication,
    QCheckBox,   # <-- חדש: תיבת עצירה אוטומטית בשיווי משקל
    QComboBox,   # <-- חדש: תפריט בחירת חומר
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from About import AboutWindow
from Body import Body
from GraphWindow import GraphWindow

# <-- חדש: קיבול חום סגולי ממוצע (J/g·°C) לחומרים נפוצים
MATERIALS = {
    "Custom": None,
    "Copper": 0.39,
    "Iron": 0.45,
    "Aluminum": 0.90,
    "Glass": 0.84,
    "Water": 4.18,
    "Silver": 0.24,
    "Gold": 0.13,
}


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

        self.about_window = None

        self.setupUI()

    def make_field_label(self, text):
        label = QLabel(text)
        label.setObjectName("fieldLabel")
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFixedHeight(17)
        return label

    def make_material_combo(self, callback):
        combo = QComboBox()
        combo.addItems(list(MATERIALS.keys()))
        combo.setFixedWidth(150)
        combo.currentTextChanged.connect(callback)
        return combo

    def make_heater_spin(self, callback):
        spin = QDoubleSpinBox()
        spin.setRange(-100.0, 100.0)
        spin.setDecimals(1)
        spin.setSingleStep(5.0)
        spin.setSuffix(" W")
        spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        spin.setFixedWidth(150)
        spin.valueChanged.connect(callback)
        return spin

    def setupUI(self):
        self.setObjectName("mainWindow")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Heat Transfer Simulation")
        self.resize(740, 620)  # <-- עודכן לגובה קומפקטי ונוח לכל מסך

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(35, 22, 35, 20)
        outer_layout.setSpacing(12)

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
        self.body1_slider.setFixedHeight(160)
        self.body1_slider.valueChanged.connect(self.body1_temperature_changed)

        body1_slider_column = QVBoxLayout()
        body1_slider_column.setSpacing(0)
        body1_slider_column.addSpacing(26)
        body1_slider_column.addWidget(
            self.body1_slider, 0, Qt.AlignmentFlag.AlignHCenter
        )
        body1_slider_column.addStretch()

        self.body1_title = QLabel("Body 1")
        self.body1_title.setObjectName("bodyTitle")
        self.body1_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_title.setFixedHeight(20)

        self.body1_widget = QLabel()
        self.body1_widget.setFixedSize(150, 160)
        self.body1_widget.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 10px; border: 2px solid #FFFFFF;"
        )

        self.body1_temp_display = QDoubleSpinBox()
        self.body1_temp_display.setObjectName("tempDisplay")
        self.body1_temp_display.setRange(-273.15, 9999.9)  # <-- הורחב עבור גוף חימום/קירור
        self.body1_temp_display.setDecimals(1)
        self.body1_temp_display.setValue(0.0)
        self.body1_temp_display.setReadOnly(True)
        self.body1_temp_display.setButtonSymbols(
            QAbstractSpinBox.ButtonSymbols.NoButtons
        )
        self.body1_temp_display.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.body1_temp_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body1_temp_display.setFixedWidth(150)

        # <-- חדש: בחירת חומר מוכן לגוף 1
        self.body1_material_combo = self.make_material_combo(
            self.on_body1_material_changed
        )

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
        self.body1_heat_capacity_spin.valueChanged.connect(
            self.on_body1_heat_capacity_changed
        )

        # <-- חדש: גוף חימום/קירור לגוף 1 (W)
        self.body1_heater_spin = self.make_heater_spin(self.update_body1_border)

        body1_column = QVBoxLayout()
        body1_column.setSpacing(0)
        body1_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        body1_column.addWidget(self.body1_title)
        body1_column.addSpacing(6)
        body1_column.addWidget(self.body1_widget)
        body1_column.addSpacing(10)
        body1_column.addWidget(self.make_field_label("Temperature (°C)"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_temp_display)
        body1_column.addSpacing(5)
        body1_column.addWidget(self.make_field_label("Material Preset"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_material_combo)
        body1_column.addSpacing(5)
        body1_column.addWidget(self.make_field_label("Mass (g)"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_mass_spin)
        body1_column.addSpacing(5)
        body1_column.addWidget(self.make_field_label("Heat cap. (J/g·°C)"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_heat_capacity_spin)
        body1_column.addSpacing(5)
        body1_column.addWidget(self.make_field_label("Heater / Cooler (W)"))
        body1_column.addSpacing(2)
        body1_column.addWidget(self.body1_heater_spin)

        # --- אמצע: המוליך, ערך המוליכות וחיווי זרימת חום ---
        conductor_container = QWidget()
        conductor_container.setFixedSize(140, 186)
        conductor_layout = QVBoxLayout(conductor_container)
        conductor_layout.setContentsMargins(0, 0, 0, 0)
        conductor_layout.setSpacing(0)

        self.conductivity_spin = QDoubleSpinBox()
        self.conductivity_spin.setRange(0.01, 1000.0)
        self.conductivity_spin.setDecimals(2)
        self.conductivity_spin.setSingleStep(0.1)
        self.conductivity_spin.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.conductivity_spin.setFixedWidth(110)
        self.conductivity_spin.valueChanged.connect(self.update_flow_indicator)

        self.conductor_widget = QLabel()
        self.conductor_widget.setObjectName("conductor")
        self.conductor_widget.setFixedSize(140, 34)

        # <-- חדש: תווית המציגה את כיוון וקצב מעבר החום בזמן אמת
        self.flow_label = QLabel("→ 0.0 W")
        self.flow_label.setObjectName("flowLabel")
        self.flow_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.flow_label.setFixedHeight(20)

        conductor_layout.addSpacing(26)
        conductor_layout.addWidget(self.make_field_label("Conductivity (W/°C)"))
        conductor_layout.addSpacing(2)
        conductor_layout.addWidget(
            self.conductivity_spin, 0, Qt.AlignmentFlag.AlignHCenter
        )
        conductor_layout.addSpacing(10)
        conductor_layout.addWidget(self.conductor_widget)
        conductor_layout.addSpacing(6)
        conductor_layout.addWidget(self.flow_label)
        conductor_layout.addStretch()

        middle_column = QVBoxLayout()
        middle_column.setSpacing(0)
        middle_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        middle_column.addWidget(conductor_container)

        # --- צד ימין: גוף 2 ---
        self.body2_slider = QSlider(Qt.Orientation.Vertical)
        self.body2_slider.setRange(0, 200)
        self.body2_slider.setValue(0)
        self.body2_slider.setFixedHeight(160)
        self.body2_slider.valueChanged.connect(self.body2_temperature_changed)

        body2_slider_column = QVBoxLayout()
        body2_slider_column.setSpacing(0)
        body2_slider_column.addSpacing(26)
        body2_slider_column.addWidget(
            self.body2_slider, 0, Qt.AlignmentFlag.AlignHCenter
        )
        body2_slider_column.addStretch()

        self.body2_title = QLabel("Body 2")
        self.body2_title.setObjectName("bodyTitle")
        self.body2_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_title.setFixedHeight(20)

        self.body2_widget = QLabel()
        self.body2_widget.setFixedSize(150, 160)
        self.body2_widget.setStyleSheet(
            "background-color: rgb(0, 0, 0); border-radius: 10px; border: 2px solid #FFFFFF;"
        )

        self.body2_temp_display = QDoubleSpinBox()
        self.body2_temp_display.setObjectName("tempDisplay")
        self.body2_temp_display.setRange(-273.15, 9999.9)
        self.body2_temp_display.setDecimals(1)
        self.body2_temp_display.setValue(0.0)
        self.body2_temp_display.setReadOnly(True)
        self.body2_temp_display.setButtonSymbols(
            QAbstractSpinBox.ButtonSymbols.NoButtons
        )
        self.body2_temp_display.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.body2_temp_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.body2_temp_display.setFixedWidth(150)

        # <-- חדש: בחירת חומר מוכן לגוף 2
        self.body2_material_combo = self.make_material_combo(
            self.on_body2_material_changed
        )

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
        self.body2_heat_capacity_spin.valueChanged.connect(
            self.on_body2_heat_capacity_changed
        )

        # <-- חדש: גוף חימום/קירור לגוף 2 (W)
        self.body2_heater_spin = self.make_heater_spin(self.update_body2_border)

        body2_column = QVBoxLayout()
        body2_column.setSpacing(0)
        body2_column.setAlignment(Qt.AlignmentFlag.AlignTop)
        body2_column.addWidget(self.body2_title)
        body2_column.addSpacing(6)
        body2_column.addWidget(self.body2_widget)
        body2_column.addSpacing(10)
        body2_column.addWidget(self.make_field_label("Temperature (°C)"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_temp_display)
        body2_column.addSpacing(5)
        body2_column.addWidget(self.make_field_label("Material Preset"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_material_combo)
        body2_column.addSpacing(5)
        body2_column.addWidget(self.make_field_label("Mass (g)"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_mass_spin)
        body2_column.addSpacing(5)
        body2_column.addWidget(self.make_field_label("Heat cap. (J/g·°C)"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_heat_capacity_spin)
        body2_column.addSpacing(5)
        body2_column.addWidget(self.make_field_label("Heater / Cooler (W)"))
        body2_column.addSpacing(2)
        body2_column.addWidget(self.body2_heater_spin)

        # הרכבת אזור הגופים
        bodies_layout.addLayout(body1_slider_column)
        bodies_layout.addSpacing(20)
        bodies_layout.addLayout(body1_column)
        bodies_layout.addLayout(middle_column)
        bodies_layout.addLayout(body2_column)
        bodies_layout.addSpacing(20)
        bodies_layout.addLayout(body2_slider_column)

        # <-- חדש: שורת עצירה אוטומטית בשיווי משקל + הודעת סטטוס
        options_layout = QHBoxLayout()
        options_layout.setSpacing(20)
        options_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.auto_stop_checkbox = QCheckBox("Auto-stop at equilibrium")
        self.auto_stop_checkbox.setChecked(True)

        self.status_label = QLabel("Ready.")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        options_layout.addWidget(self.auto_stop_checkbox)
        options_layout.addWidget(self.status_label)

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

        self.about_button = QPushButton("About")
        self.about_button.setFixedWidth(140)
        self.about_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.about_button.clicked.connect(self.show_about)

        controls_layout.addWidget(self.start_stop_button)
        controls_layout.addWidget(self.graph_button)
        controls_layout.addWidget(self.about_button)

        outer_layout.addLayout(bodies_layout)
        outer_layout.addLayout(options_layout)
        outer_layout.addLayout(controls_layout)

        # הגדרת ערכי ברירת המחדל לאחר יצירת כל הווידג'טים
        self.body1_mass_spin.setValue(10.0)
        self.body1_heat_capacity_spin.setValue(0.4)
        self.body1_slider.setValue(200)
        self.body1_heater_spin.setValue(0.0)

        self.body2_mass_spin.setValue(10.0)
        self.body2_heat_capacity_spin.setValue(0.4)
        self.body2_slider.setValue(0)
        self.body2_heater_spin.setValue(0.0)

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

        # סנכרון ראשוני של הצבעים, המספרים וחיווי זרימת החום
        self.body1_temperature_changed()
        self.body2_temperature_changed()
        self.update_flow_indicator()

    # <-- חדש: עדכון קיבול חום אוטומטי כשבוחרים חומר מהרשימה
    def on_body1_material_changed(self, material_name):
        heat_cap = MATERIALS.get(material_name)
        if heat_cap is not None:
            self.body1_heat_capacity_spin.setValue(heat_cap)

    def on_body2_material_changed(self, material_name):
        heat_cap = MATERIALS.get(material_name)
        if heat_cap is not None:
            self.body2_heat_capacity_spin.setValue(heat_cap)

    # <-- חדש: חזרה אוטומטית ל-Custom אם משנים את קיבול החום ידנית
    def on_body1_heat_capacity_changed(self, value):
        selected = self.body1_material_combo.currentText()
        expected = MATERIALS.get(selected)
        if expected is not None and abs(value - expected) > 0.005:
            self.body1_material_combo.blockSignals(True)
            self.body1_material_combo.setCurrentText("Custom")
            self.body1_material_combo.blockSignals(False)

    def on_body2_heat_capacity_changed(self, value):
        selected = self.body2_material_combo.currentText()
        expected = MATERIALS.get(selected)
        if expected is not None and abs(value - expected) > 0.005:
            self.body2_material_combo.blockSignals(True)
            self.body2_material_combo.setCurrentText("Custom")
            self.body2_material_combo.blockSignals(False)

    # <-- חדש: עדכון מיידי של צבע מסגרת הגוף כשמשנים את הספק החימום/קירור
    def update_body1_border(self):
        if self.body1 is not None:
            self.update_body_visuals(
                self.body1_widget,
                self.body1_temp_display,
                self.body1.temperature,
                self.body1_heater_spin.value(),
            )

    def update_body2_border(self):
        if self.body2 is not None:
            self.update_body_visuals(
                self.body2_widget,
                self.body2_temp_display,
                self.body2.temperature,
                self.body2_heater_spin.value(),
            )

    # <-- חדש: חישוב והצגת כיוון ועוצמת מעבר החום על המוליך
    def update_flow_indicator(self):
        if self.body1 is None or self.body2 is None:
            return
        power = self.conductivity_spin.value() * (
            self.body1.temperature - self.body2.temperature
        )
        if abs(power) < 0.05:
            self.flow_label.setText("Equilibrium (0.0 W)")
        elif power > 0:
            self.flow_label.setText(f"→ {power:.1f} W")
        else:
            self.flow_label.setText(f"← {abs(power):.1f} W")

    def position_windows(self):
        screen = QApplication.primaryScreen().availableGeometry()
        gap = 16
        total_width = self.width() + gap + self.graph_window.width()
        start_x = max(
            screen.left() + 10, screen.left() + (screen.width() - total_width) // 2
        )
        top_y = max(
            screen.top() + 20, screen.top() + (screen.height() - self.height()) // 2
        )
        self.move(start_x, top_y)
        self.graph_window.move(start_x + self.width() + gap, top_y)

    def show_graph(self):
        self.graph_window.show()
        self.graph_window.raise_()
        self.graph_window.activateWindow()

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
        else:
            self.status_label.setText("Ready.")

    def update_body_visuals(
        self, widget, temp_display, temperature, heater_power=0.0
    ):
        clamped_temp = max(0.0, min(200.0, temperature))
        red_value = int(clamped_temp * 255 / 200)
        if heater_power > 0:
            border_style = "3px solid #F97316"  # כתום - חימום פעיל
        elif heater_power < 0:
            border_style = "3px solid #0EA5E9"  # תכלת - קירור פעיל
        else:
            border_style = "2px solid #FFFFFF"  # לבן - כבוי
        widget.setStyleSheet(
            f"background-color: rgb({red_value}, 0, 0); border-radius: 10px; border: {border_style};"
        )
        temp_display.setValue(temperature)

    def body1_temperature_changed(self):
        temperature = self.body1_slider.value()
        if self.body1 is not None:
            self.body1.temperature = float(temperature)
        self.update_body_visuals(
            self.body1_widget,
            self.body1_temp_display,
            temperature,
            self.body1_heater_spin.value(),
        )
        self.update_flow_indicator()

    def body2_temperature_changed(self):
        temperature = self.body2_slider.value()
        if self.body2 is not None:
            self.body2.temperature = float(temperature)
        self.update_body_visuals(
            self.body2_widget,
            self.body2_temp_display,
            temperature,
            self.body2_heater_spin.value(),
        )
        self.update_flow_indicator()

    def toggle_simulation(self):
        if self.timer.isActive():
            self.timer.stop()
            self.start_stop_button.setText("Start")
            self.status_label.setText("Simulation paused.")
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
            self.status_label.setText("Simulation running...")
            print("Simulation started (100 Hz, dt = 0.01s).")

    def on_timer_tick(self):
        self.body1.mass = self.body1_mass_spin.value()
        self.body1.heat_capacity = self.body1_heat_capacity_spin.value()
        self.body2.mass = self.body2_mass_spin.value()
        self.body2.heat_capacity = self.body2_heat_capacity_spin.value()
        conductivity = self.conductivity_spin.value()
        p1 = self.body1_heater_spin.value()
        p2 = self.body2_heater_spin.value()

        # מעבר חום פסיבי דרך המוליך (עם הגנה מפני קפיצה מעבר לשיווי משקל)
        t1 = self.body1.temperature
        t2 = self.body2.temperature
        delta_q = conductivity * (t1 - t2) * self.dt

        c1 = self.body1.mass * self.body1.heat_capacity
        c2 = self.body2.mass * self.body2.heat_capacity
        max_delta_q = (c1 * c2 / (c1 + c2)) * (t1 - t2)
        if abs(delta_q) > abs(max_delta_q):
            delta_q = max_delta_q

        # <-- חדש: הוספת אנרגיה מגופי החימום/קירור (P * dt)
        q_heater1 = p1 * self.dt
        q_heater2 = p2 * self.dt

        new_t1 = self.body1.add_heat(-delta_q + q_heater1)
        new_t2 = self.body2.add_heat(delta_q + q_heater2)

        self.update_body_visuals(
            self.body1_widget, self.body1_temp_display, new_t1, p1
        )
        self.update_body_visuals(
            self.body2_widget, self.body2_temp_display, new_t2, p2
        )

        # הזזת הסליידרים בלי לדרוס את הערך המדויק (גם אם עבר את 0–200 בחימום/קירור)
        self.body1_slider.blockSignals(True)
        self.body1_slider.setValue(max(0, min(200, round(new_t1))))
        self.body1_slider.blockSignals(False)

        self.body2_slider.blockSignals(True)
        self.body2_slider.setValue(max(0, min(200, round(new_t2))))
        self.body2_slider.blockSignals(False)

        self.update_flow_indicator()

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

        # <-- חדש: עצירה אוטומטית בשיווי משקל כשגופי החימום כבויים
        if (
            self.auto_stop_checkbox.isChecked()
            and abs(p1) < 1e-9
            and abs(p2) < 1e-9
            and abs(new_t1 - new_t2) < 0.05
        ):
            self.timer.stop()
            self.start_stop_button.setText("Start")
            self.graph_window.refresh_plot()
            eq_temp = (new_t1 + new_t2) / 2.0
            msg = f"Equilibrium reached at {eq_temp:.1f}°C (t = {self.elapsed_time:.1f}s)"
            self.status_label.setText(msg)
            print(msg)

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
