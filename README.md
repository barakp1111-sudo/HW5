# HW5 - Heat Transfer Simulation

Course: Programming for Mechatronics (Afeka)
Developer: Barak Pashur

A PySide6 desktop app that simulates heat transfer between two bodies connected by a conductor.

## Features
- Set the starting temperature of each body with a slider (0-200 °C); the body color goes from black to red.
- Set mass, heat capacity (with material presets) and conductivity, all with units.
- Start/Stop toggle button runs the simulation at 100 Hz (dt = 0.01 s).
- Optional heater/cooler (W) per body and auto-stop at thermal equilibrium.
- Graph window (matplotlib): plot Body 1, Body 2 or both, clear, live plot, and export to CSV.
- About window with developer info and a link to this repository.

## Files
- `Body.py` - the `Body` class (mass, heat capacity, temperature, `add_heat`).
- `MainWindow.py` - main window and simulation loop.
- `GraphWindow.py` - graphs and CSV export.
- `About.py` - About window.
- `style.qss` - shared stylesheet for all windows.
- `Bonus.txt` - list of bonus features.

## How to run
```
uv sync
uv run MainWindow.py
```
