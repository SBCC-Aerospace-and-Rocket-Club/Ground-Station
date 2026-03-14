import time
import math
import random
import pandas as pd
import serial
from PyQt6.QtCore import QThread, pyqtSignal

class MockDataSource(QThread):
    """Simulates a Static Fire (Thrust and Pressure)."""
    data_received = pyqtSignal(dict)
    def __init__(self):
        super().__init__()
        self._running = True
        self.start_time = time.time()

    def run(self):
        while self._running:
            elapsed = time.time() - self.start_time
            if 1.0 < elapsed < 6.0:
                thrust = 200 + random.uniform(-5, 5)
                pressure = 400 + random.uniform(-10, 10)
            else:
                thrust = random.uniform(0, 0.5)
                pressure = random.uniform(14.5, 15.0)

            self.data_received.emit({
                "timestamp": round(elapsed, 2),
                "thrust": round(thrust, 2),
                "pressure": round(pressure, 2),
                "mode": "STATIC_MOCK"
            })
            time.sleep(0.05)

    def stop(self): self._running = False

class FlightMockSource(QThread):
    """Simulates an Actual Flight with a capped nose-down descent."""
    data_received = pyqtSignal(dict)
    def __init__(self):
        super().__init__()
        self._running = True
        self.start_time = time.time()

    def run(self):
        while self._running:
            t = time.time() - self.start_time
            if t < 2: 
                alt, vel, accel, pitch = 0, 0, 0, 90
            elif t < 7: 
                accel = 18 + random.uniform(-2, 2)
                vel = (t-2) * accel
                alt = 0.5 * accel * (t-2)**2
                pitch = 88 + random.uniform(-1, 1)
            else: 
                accel = -9.8
                vel = 90 + accel * (t-7)
                alt = 225 + (90 * (t-7)) + (0.5 * accel * (t-7)**2)
                # Pitch over, but cap at -90 (pointing straight down)
                raw_pitch = 90 - (t-7) * 12 
                pitch = max(raw_pitch, -90)
                
                if alt < 0: 
                    alt, vel, accel, pitch = 0, 0, 0, -90
                    self.data_received.emit({
                        "timestamp": round(t, 2), "alt": 0, "vel": 0, "accel": 0,
                        "pitch": -90, "roll": 0, "gps": "34.4140, -119.8489",
                        "batt": 3.7, "mode": "FLIGHT_MOCK"
                    })
                    break 

            self.data_received.emit({
                "timestamp": round(t, 2),
                "alt": round(max(0, alt), 2),
                "vel": round(vel, 2),
                "accel": round(accel / 9.8, 2),
                "pitch": round(pitch, 2),
                "roll": random.uniform(0, 360),
                "gps": "34.4140, -119.8489",
                "batt": 3.9 + random.uniform(-0.1, 0.1),
                "mode": "FLIGHT_MOCK"
            })
            time.sleep(0.1)

    def stop(self): self._running = False

class CSVDataSource(QThread):
    data_received = pyqtSignal(dict)
    def __init__(self, file_path):
        super().__init__()
        self._running = True
        self.file_path = file_path

    def run(self):
        try:
            df = pd.read_csv(self.file_path)
            for _, row in df.iterrows():
                if not self._running: break
                self.data_received.emit(row.to_dict())
                time.sleep(0.05)
        except Exception as e: print(f"CSV Error: {e}")

    def stop(self): self._running = False

class SerialDataSource(QThread):
    data_received = pyqtSignal(dict)
    def __init__(self, port='COM3', baudrate=9600):
        super().__init__()
        self._running = True
        self.port = port
        self.baudrate = baudrate

    def run(self):
        try:
            ser = serial.Serial(self.port, self.baudrate, timeout=1)
            ser.flushInput()
            while self._running:
                if ser.in_waiting > 0:
                    line = ser.readline().decode('utf-8', errors='replace').strip()
                    parts = line.split(',')
                    if len(parts) >= 3:
                        d = {"timestamp": float(parts[0])}
                        if len(parts) == 4:
                            d.update({"thrust": float(parts[1]), "pressure": float(parts[2]), "mode": "LIVE_STATIC"})
                        else:
                            d.update({
                                "alt": float(parts[1]), "vel": float(parts[2]), 
                                "accel": float(parts[3]), "pitch": float(parts[4]), 
                                "roll": float(parts[5]), "gps": parts[6], 
                                "batt": float(parts[7]), "mode": "LIVE_FLIGHT"
                            })
                        self.data_received.emit(d)
        except Exception as e: print(f"Serial Error: {e}")

    def stop(self): self._running = False