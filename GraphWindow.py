import csv
import os
import subprocess
import sys
from pathlib import Path

from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QHBoxLayout,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class GraphWindow(QWidget):
    # אות שנשלח אל MainWindow כשלוחצים Clear Graph
    cleared = Signal()

    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.runs = []  # רשימת הרצות מצטברות להשוואה על אותו גרף
        self.setupUI()
        self.refresh_plot()

    def setupUI(self):
        self.setObjectName("mainWindow")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setWindowTitle("Temperature Graph")
        self.resize(600, 520)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        # קנבס matplotlib תואם לערכת הצבעים התכלת
        self.figure = Figure(figsize=(6, 4.2), facecolor="#F0F9FF")
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)

        # שורת כפתורים תחתונה
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(14)
        buttons_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)

        self.clear_button = QPushButton("Clear Graph")
        self.clear_button.setFixedWidth(150)
        self.clear_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.clear_button.clicked.connect(self.clear_graph)

        self.export_button = QPushButton("Export CSV")
        self.export_button.setFixedWidth(150)
        self.export_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.export_button.clicked.connect(self.export_csv)

        buttons_layout.addWidget(self.clear_button)
        buttons_layout.addWidget(self.export_button)
        layout.addLayout(buttons_layout)

    def start_new_run(self):
        # אם ההרצה האחרונה ריקה, ממחזרים אותה במקום ליצור רשומה ריקה
        if self.runs and not self.runs[-1]["times"]:
            return
        self.runs.append({"times": [], "t1": [], "t2": []})

    def add_data_point(self, time_s, temp1, temp2, redraw=False):
        if not self.runs:
            self.start_new_run()
        current_run = self.runs[-1]
        current_run["times"].append(time_s)
        current_run["t1"].append(temp1)
        current_run["t2"].append(temp2)
        if redraw:
            self.refresh_plot()

    def refresh_plot(self):
        self.ax.clear()
        self.ax.set_facecolor("#FFFFFF")
        self.ax.set_title(
            "Body Temperatures Over Time",
            fontsize=13,
            fontweight="bold",
            color="#0369A1",
            pad=12,
        )
        self.ax.set_xlabel("Time (s)", fontsize=10, color="#1E5680")
        self.ax.set_ylabel("Temperature (°C)", fontsize=10, color="#1E5680")
        self.ax.tick_params(colors="#1E5680", labelsize=9)
        self.ax.grid(True, linestyle="--", alpha=0.7, color="#BAE6FD")

        for spine in self.ax.spines.values():
            spine.set_color("#7DD3FC")
            spine.set_linewidth(1.2)

        non_empty_runs = [run for run in self.runs if run["times"]]
        last_index = len(non_empty_runs) - 1

        for idx, run in enumerate(non_empty_runs):
            is_latest = idx == last_index
            alpha = 1.0 if is_latest else 0.35
            linewidth = 2.3 if is_latest else 1.4
            label1 = "Body 1" if is_latest else None
            label2 = "Body 2" if is_latest else None

            self.ax.plot(
                run["times"],
                run["t1"],
                color="#EF4444",
                linewidth=linewidth,
                alpha=alpha,
                label=label1,
            )
            self.ax.plot(
                run["times"],
                run["t2"],
                color="#0284C7",
                linewidth=linewidth,
                alpha=alpha,
                label=label2,
            )

        if non_empty_runs:
            self.ax.legend(
                loc="best",
                frameon=True,
                facecolor="#F0F9FF",
                edgecolor="#7DD3FC",
                fontsize=9,
            )
            max_t = max(run["times"][-1] for run in non_empty_runs)
            self.ax.set_xlim(0, max(5.0, max_t * 1.05))
        else:
            self.ax.set_xlim(0, 5.0)

        self.ax.set_ylim(-5, 205)
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def clear_graph(self):
        self.runs = []
        self.refresh_plot()
        self.cleared.emit()

    def export_csv(self):
        non_empty_runs = [run for run in self.runs if run["times"]]
        if not non_empty_runs:
            QMessageBox.information(
                self,
                "No Data",
                "Run the simulation first before exporting to CSV.",
            )
            return

        default_path = str(Path(__file__).with_name("simulation_data.csv"))
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Simulation Data",
            default_path,
            "CSV Files (*.csv)",
        )
        if not file_path:
            return

        with open(file_path, mode="w", newline="", encoding="utf-8-sig") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(["Run", "Time (s)", "Body 1 (°C)", "Body 2 (°C)"])
            for run_number, run in enumerate(non_empty_runs, start=1):
                for t, t1, t2 in zip(run["times"], run["t1"], run["t2"]):
                    writer.writerow(
                        [run_number, f"{t:.2f}", f"{t1:.3f}", f"{t2:.3f}"]
                    )

        # פתיחה אוטומטית של קובץ ה-CSV לאחר השמירה
        try:
            if sys.platform == "win32":
                os.startfile(file_path)
            elif sys.platform == "darwin":
                subprocess.run(["open", file_path], check=False)
            else:
                subprocess.run(["xdg-open", file_path], check=False)
        except OSError:
            QMessageBox.information(
                self,
                "CSV Saved",
                f"File saved to:\n{file_path}",
            )

    def closeEvent(self, event):
        # סגירת חלון הגרף סוגרת גם את החלון הראשי (ללא לולאה אינסופית)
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
    graph.start_new_run()
    for step in range(51):
        t = step * 0.1
        graph.add_data_point(t, 200 - 1.5 * t, 0 + 1.5 * t)
    graph.refresh_plot()
    graph.show()
    app.exec()
