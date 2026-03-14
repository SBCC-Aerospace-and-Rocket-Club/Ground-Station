# RocketGroundStation

<p align="center">
  <img src="rocket.png" alt="RocketGroundStation visual" width="140" />
</p>

<p align="center">
  Desktop ground-station software for static-fire monitoring, simulated flight playback, and live telemetry visualization.
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11%2B-1f6feb?style=for-the-badge&logo=python&logoColor=white">
  <img alt="PyQt6" src="https://img.shields.io/badge/UI-PyQt6-0f766e?style=for-the-badge">
  <img alt="PyQtGraph" src="https://img.shields.io/badge/Plots-PyQtGraph-b45309?style=for-the-badge">
  <img alt="Telemetry" src="https://img.shields.io/badge/Telemetry-CSV%20%7C%20Serial-a21caf?style=for-the-badge">
</p>

## Overview

RocketGroundStation is a Python desktop application for avionics testing and mission monitoring. It gives a launch team a single control surface for:

- static-fire thrust and pressure tracking
- flight telemetry playback and simulated mission rehearsal
- live serial ingest from a radio or onboard telemetry link
- real-time visualization of altitude, velocity, acceleration, pitch, battery, and GPS
- CSV log import and recording for post-flight analysis

The project is designed for quick iteration during development: you can validate the UI with mock sources, replay recorded telemetry from CSV, or connect to live hardware over serial.

## What It Does

### Static Test Mode

- Plots thrust and chamber pressure in real time.
- Supports mock static-fire data for bench validation.
- Can replay recorded CSV test logs.
- Can record incoming static-test sessions to the `logs/` folder.

### Flight Mode

- Plots altitude, velocity, and acceleration continuously.
- Tracks apogee and peak velocity during the mission.
- Shows a pitch-based rocket orientation visualizer.
- Displays GPS and battery telemetry.
- Detects touchdown after descent and raises a prominent status alert.

### Data Ingest Options

- `MockDataSource`: synthetic static-fire data
- `FlightMockSource`: synthetic launch, ascent, coast, descent, and touchdown sequence
- `CSVDataSource`: replay telemetry from a CSV file
- `SerialDataSource`: live telemetry over serial, defaulting to `COM3 @ 9600`

## System Layout

```mermaid
flowchart LR
    A[Mock Sources] --> D[GroundStation]
    B[CSV Logs] --> D
    C[Serial Telemetry] --> D
    D --> E[PyQt6 Control Panel]
    D --> F[PyQtGraph Plots]
    D --> G[Orientation Visualizer]
    D --> H[CSV Recorder]
```

## Repository Structure

```text
RocketGroundStation/
|- main.py                # App entry point and controller logic
|- ui_layout.py           # PyQt6 layout and widgets
|- data_sources.py        # Mock, CSV, and serial telemetry sources
|- rocket.png             # Rocket orientation asset
|- data/
|  \- static_launch.csv   # Sample static-test telemetry
\- logs/                  # Generated session logs
```

## Quick Start

### 1. Install dependencies

```bash
pip install PyQt6 pyqtgraph pandas pyserial
```

### 2. Launch the ground station

```bash
python main.py
```

### 3. Try the built-in workflows

```text
Static Test Mode  -> Run/Stop Static Mock
Flight Mode       -> Run/Stop Flight Mock
Any Mode          -> Load CSV
Any Mode          -> Connect LoRa
Any Mode          -> Record: ON
```

## Operator Workflow

### Bench testing

1. Open the app.
2. Stay in `Static Test Mode`.
3. Start the mock source or load a recorded CSV.
4. Confirm thrust and pressure traces behave as expected.
5. Enable recording if you want a new log file saved under `logs/`.

### Flight rehearsal

1. Switch to `Flight Mode`.
2. Run the flight mock to exercise ascent and descent behavior.
3. Watch the altitude, velocity, acceleration, and pitch view update live.
4. Reset the mission display between runs.

### Live telemetry

1. Connect your telemetry device.
2. Update the serial port in `data_sources.py` if needed.
3. Click `Connect LoRa`.
4. Verify the link indicator remains green as packets arrive.

## Telemetry Formats

### Static telemetry

Expected fields:

```text
timestamp, thrust, pressure, mode
```

Serial parsing currently expects a compact comma-separated packet with static values in the early fields.

### Flight telemetry

Expected fields:

```text
timestamp, alt, vel, accel, pitch, roll, gps, batt, mode
```

This supports both replay and live mission monitoring.

## Key Behaviors

- Link health is monitored with a heartbeat timeout; the indicator flips red if packets stop arriving.
- Apogee and max velocity are tracked continuously through the flight.
- Touchdown is inferred once the vehicle has meaningfully climbed and then returns near ground level.
- Recorded sessions are timestamped and written to the `logs/` directory.

## Why This Project Matters

Ground support software is part of the avionics stack, not just a convenience dashboard. A usable station shortens test cycles, helps catch instrumentation issues before launch, and gives the team immediate visibility into vehicle state during the mission.

RocketGroundStation is aimed at that gap: a lightweight operator console that is fast to run, easy to demo, and practical during iterative development.

## Next Improvements

- configurable serial port and baud rate from the UI
- packet validation and stronger error handling for malformed telemetry
- richer log export and session metadata
- mission event markers for burnout, apogee, and touchdown
- screenshots or GIF demos for the GitHub landing page

## Development Notes

- The UI is built with PyQt6 and uses PyQtGraph for responsive plotting.
- Mock sources run in background threads via `QThread`.
- CSV replay uses pandas for simple row iteration.
- Live serial ingest uses `pyserial`.

## License

Add your preferred license before publishing publicly.