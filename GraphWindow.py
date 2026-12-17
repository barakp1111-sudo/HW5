import csv
import math
from pathlib import Path

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class GraphWindow(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self._live_line1 = None
        self._live_line2 = None
        self.setupUI()
        self._style_axes()
        self._rescale_axes()
        self.canvas.draw_idle()

    def setupUI(self):
        self.setObjectName("mainWindow")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Graph Window")
        self.resize(650, 480)

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(16)

        # קנבס הגרף בצד שמאל
        self.figure = Figure(figsize=(5.2, 4.2), facecolor="#F0F9FF")
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvas(self.figure)
        main_layout.addWidget(self.canvas, stretch=1)

        # עמודת פקדים בצד ימין (תואמת למבנה המטלה)
        controls_layout = QVBoxLayout()
        controls_layout.setSpacing(10)
        controls_layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        select_label = QLabel("Select Body")
        select_label.setObjectName("fieldLabel")
        select_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.body_combo = QComboBox()
        self.body_combo.addItems(["Body 1", "Body 2", "Both"])
        self.body_combo.setFixedWidth(150)

        self.draw_button = QPushButton("Draw")
        self.draw_button.setFixedWidth(150)
        self.draw_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.draw_button.clicked.connect(self.draw_selected)

        self.clear_button = QPushButton("Clear All")
        self.clear_button.setFixedWidth(150)
        self.clear_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_button.clicked.connect(self.clear_graph)

        self.export_button = QPushButton("Export to CSV")
        self.export_button.setFixedWidth(150)
        self.export_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_button.clicked.connect(self.export_csv)

        self.live_plot_checkbox = QCheckBox("Live plot")
        self.live_plot_checkbox.setChecked(False)
        self.live_plot_checkbox.toggled.connect(self._on_live_plot_toggled)

        controls_layout.addWidget(select_label)
        controls_layout.addWidget(self.body_combo)
        controls_layout.addSpacing(4)
        controls_layout.addWidget(self.draw_button)
        controls_layout.addWidget(self.clear_button)
        controls_layout.addWidget(self.export_button)
        controls_layout.addSpacing(8)
        controls_layout.addWidget(self.live_plot_checkbox)
        controls_layout.addStretch()

        main_layout.addLayout(controls_layout)

    def _style_axes(self):
        self.ax.set_facecolor("#FFFFFF")
        self.ax.set_title(
            "Body Temperatures Over Time",
            fontsize=12,
            fontweight="bold",
            color="#0369A1",
            pad=10,
        )
        self.ax.set_xlabel("Time (s)", fontsize=10, color="#1E5680")
        self.ax.set_ylabel("Temperature (°C)", fontsize=10, color="#1E5680")
        self.ax.tick_params(colors="#1E5680", labelsize=9)
        self.ax.grid(True, linestyle="--", alpha=0.7, color="#BAE6FD")
        for spine in self.ax.spines.values():
            spine.set_color("#7DD3FC")
            spine.set_linewidth(1.2)
        self.figure.tight_layout()

    def _rescale_axes(self):
        if not self.ax.lines:
            self.ax.set_xlim(0.0, 5.0)
            self.ax.set_ylim(-5.0, 205.0)
            return
        self.ax.relim()
        x_min = min(0.0, self.ax.dataLim.x0)
        x_max = max(5.0, self.ax.dataLim.x1 * 1.05)
        y_min = min(-5.0, self.ax.dataLim.y0 - 10.0)
        y_max = max(205.0, self.ax.dataLim.y1 + 10.0)
        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min, y_max)

    def _update_legend(self):
        handles, _ = self.ax.get_legend_handles_labels()
        if handles:
            self.ax.legend(
                loc="best",
                frameon=True,
                facecolor="#F0F9FF",
                edgecolor="#7DD3FC",
                fontsize=9,
            )
        else:
            existing = self.ax.get_legend()
            if existing is not None:
                existing.remove()

    def _on_live_plot_toggled(self, checked):
        if checked:
            self.update_live_plot()

    def reset_live_lines(self):
        if self._live_line1 is not None:
            self._live_line1.set_alpha(0.35)
            self._live_line1.set_linewidth(1.4)
            self._live_line1.set_label("_nolegend_")
            self._live_line1 = None
        if self._live_line2 is not None:
            self._live_line2.set_alpha(0.35)
            self._live_line2.set_linewidth(1.4)
            self._live_line2.set_label("_nolegend_")
            self._live_line2 = None
        self._update_legend()

    def update_live_plot(self):
        if self.main_window is None or not self.live_plot_checkbox.isChecked():
            return
        times = self.main_window.time_list
        if not times:
            return
        t1 = self.main_window.body1_temperatures
        t2 = self.main_window.body2_temperatures
        if self._live_line1 is None:
            (self._live_line1,) = self.ax.plot(
                times, t1, color="#EF4444", linewidth=2.2, label="Body 1 (live)"
            )
            (self._live_line2,) = self.ax.plot(
                times, t2, color="#0284C7", linewidth=2.2, label="Body 2 (live)"
            )
            self._update_legend()
        else:
            self._live_line1.set_data(times, t1)
            self._live_line2.set_data(times, t2)
        self._rescale_axes()
        self.canvas.draw_idle()

    def draw_selected(self):
        selection = self.body_combo.currentText()

        # מצב הרצה עצמאית לבדיקה (ללא MainWindow): שרטוט גל לדוגמה
        if self.main_window is None:
            times = [i * 0.1 for i in range(61)]
            t1 = [100 + 80 * math.cos(t) for t in times]
            t2 = [100 + 80 * math.sin(t) for t in times]
            suffix = " (sample)"
        else:
            times = self.main_window.time_list
            t1 = self.main_window.body1_temperatures
            t2 = self.main_window.body2_temperatures
            if not times:
                QMessageBox.information(
                    self,
                    "No Data",
                    "Run the simulation first before plotting.",
                )
                return
            suffix = f" (Run {self.main_window.run_number})"

        if selection in ("Body 1", "Both"):
            self.ax.plot(
                times,
                t1,
                color="#EF4444",
                linewidth=2.2,
                label=f"Body 1{suffix}",
            )
        if selection in ("Body 2", "Both"):
            self.ax.plot(
                times,
                t2,
                color="#0284C7",
                linewidth=2.2,
                label=f"Body 2{suffix}",
            )

        self._update_legend()
        self._rescale_axes()
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def clear_graph(self):
        self.ax.clear()
        self._live_line1 = None
        self._live_line2 = None
        self._style_axes()
        self._rescale_axes()
        self.canvas.draw_idle()

    def export_csv(self):
        if self.main_window is None or not self.main_window.time_list:
            QMessageBox.information(
                self,
                "No Data",
                "Run the simulation first before exporting to CSV.",
            )
            return

        default_path = str(Path(__file__).with_name("simulation_data.csv"))
        filename, _ = QFileDialog.getSaveFileName(
            self,
            "Save Simulation Data",
            default_path,
            "CSV Files (*.csv)",
        )
        if not filename:
            return

        with open(filename, mode="w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["Time (s)", "Body 1 (°C)", "Body 2 (°C)"])
            for t, t1, t2 in zip(
                self.main_window.time_list,
                self.main_window.body1_temperatures,
                self.main_window.body2_temperatures,
            ):
                writer.writerow([f"{t:.2f}", f"{t1:.3f}", f"{t2:.3f}"])

        # פתיחה אוטומטית חוצת-פלטפורמות דרך PySide6
        opened = QDesktopServices.openUrl(QUrl.fromLocalFile(filename))
        if not opened:
            QMessageBox.information(
                self,
                "CSV Saved",
                f"File saved to:\n{filename}",
            )

    def closeEvent(self, event):
        if self.main_window is not None and not self.main_window._closing:
            self.main_window.close()
        event.accept()


if __name__ == "__main__":
    app = QApplication()
    app.setStyle("Fusion")

    style_path = Path(__file__).with_name("style.qss")
    if style_path.exists():
        app.setStyleSheet(style_path.read_text(encoding="utf-8"))

    graph = GraphWindow()
    graph.draw_selected()
    graph.show()
    app.exec()
