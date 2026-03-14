import sys, os, csv, time
from datetime import datetime
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QFileDialog
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QTransform
from ui_layout import GroundStationUI
from data_sources import MockDataSource, FlightMockSource, CSVDataSource, SerialDataSource

class GroundStation(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SBCC Rocketry Ground Station")
        self.resize(1300, 900)
        self.ui = GroundStationUI()
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.ui.setup_ui(self.central_widget)

        self.active_source = None
        self.is_recording = False
        self.csv_file = None
        self.last_packet_time = 0
        
        self.max_alt = 0.0
        self.max_vel = 0.0
        self.landed = False
        
        self.clear_buffers()

        self.ui.mode_selector.currentIndexChanged.connect(self.switch_mode)
        self.ui.btn_mock_static.clicked.connect(self.toggle_mock)
        self.ui.btn_mock_flight.clicked.connect(self.toggle_mock)
        self.ui.btn_reset_flight.clicked.connect(self.reset_flight_display)
        self.ui.btn_csv.clicked.connect(self.start_csv)
        self.ui.btn_live.clicked.connect(self.start_live)
        self.ui.btn_record.clicked.connect(self.toggle_recording)

        self.timer = QTimer()
        self.timer.timeout.connect(self.heartbeat)
        self.timer.start(500)

    def clear_buffers(self):
        self.buffers = {k: [] for k in ['t', 'thrust', 'pres', 'alt', 'vel', 'accel', 'pitch', 'roll']}

    def reset_flight_display(self):
        self.clear_buffers()
        self.max_alt = 0.0
        self.max_vel = 0.0
        self.landed = False
        self.ui.alt_curve.setData([], [])
        self.ui.vel_curve.setData([], [])
        self.ui.accel_curve.setData([], [])
        self.ui.p_alt.setTitle("Altitude (m)")
        self.ui.p_vel.setTitle("Velocity (m/s)")
        self.update_rocket_visual(90)
        self.ui.status_label.setText("Status: System Ready")
        self.ui.status_label.setStyleSheet("font-family: monospace; color: #00FF00; background: black; padding: 5px;")

    def update_rocket_visual(self, pitch):
        transform = QTransform().rotate(90 - pitch)
        try:
            rotated = self.ui.original_pixmap.transformed(transform, Qt.TransformationMode.SmoothTransformation)
            self.ui.rocket_label.setPixmap(rotated)
            self.ui.rocket_title.setText(f"Pitch: {pitch:.1f}°")
        except: pass

    def handle_new_data(self, data):
        self.last_packet_time = time.time()
        self.ui.connection_led.setStyleSheet("background-color: green; color: white; border-radius: 5px;")
        self.buffers['t'].append(data['timestamp'])
        
        if self.ui.pages.currentIndex() == 0:
            t, p = data.get('thrust', 0), data.get('pressure', 0)
            self.buffers['thrust'].append(t)
            self.buffers['pres'].append(p)
            self.ui.thrust_curve.setData(self.buffers['t'], self.buffers['thrust'])
            self.ui.pressure_curve.setData(self.buffers['t'], self.buffers['pres'])
            self.ui.p_thrust.setTitle(f"Thrust: {t:.2f} N")
            self.ui.p_pressure.setTitle(f"Pressure: {p:.2f} PSI")
        else:
            alt, vel, acc = data.get('alt', 0), data.get('vel', 0), data.get('accel', 0)
            pitch = data.get('pitch', 90)
            
            if alt > self.max_alt: self.max_alt = alt
            if vel > self.max_vel: self.max_vel = vel

            if self.max_alt > 10 and alt <= 0.5 and not self.landed:
                self.landed = True
                self.ui.status_label.setText("!!! TOUCHDOWN CONFIRMED !!!")
                self.ui.status_label.setStyleSheet("font-family: monospace; color: white; background: red; padding: 5px; font-weight: bold;")

            self.buffers['alt'].append(alt)
            self.buffers['vel'].append(vel)
            self.buffers['accel'].append(acc)
            
            self.ui.alt_curve.setData(self.buffers['t'], self.buffers['alt'])
            self.ui.vel_curve.setData(self.buffers['t'], self.buffers['vel'])
            self.ui.accel_curve.setData(self.buffers['t'], self.buffers['accel'])
            
            self.ui.p_alt.setTitle(f"Alt: {alt:.1f} m | APOGEE: {self.max_alt:.1f} m")
            self.ui.p_vel.setTitle(f"Vel: {vel:.1f} m/s | MAX: {self.max_vel:.1f} m/s")
            self.ui.p_accel.setTitle(f"Accel: {acc:.2f} G")
            
            self.update_rocket_visual(pitch)
            self.ui.gps_label.setText(f"GPS: {data.get('gps', 'N/A')}")
            self.ui.batt_label.setText(f"Batt: {data.get('batt', 0):.2f}V")

        if self.is_recording and self.csv_file:
            csv.writer(self.csv_file).writerow(data.values())

    def switch_mode(self, index):
        self.stop_source()
        self.ui.pages.setCurrentIndex(index)
        self.reset_flight_display()

    def heartbeat(self):
        if self.active_source and time.time() - self.last_packet_time > 2.0:
            self.ui.connection_led.setStyleSheet("background-color: red; color: white; border-radius: 5px;")

    def toggle_mock(self):
        if self.active_source: self.stop_source()
        else:
            self.active_source = MockDataSource() if self.ui.pages.currentIndex() == 0 else FlightMockSource()
            self.active_source.data_received.connect(self.handle_new_data)
            self.active_source.start()

    def stop_source(self):
        if self.active_source: self.active_source.stop(); self.active_source.wait()
        self.active_source = None
        self.ui.btn_mock_static.setText("Run Mock")
        self.ui.btn_mock_flight.setText("Run Flight Mock")

    def start_csv(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open Log", "", "CSV Files (*.csv)")
        if path: self.stop_source(); self.active_source = CSVDataSource(path); self.active_source.data_received.connect(self.handle_new_data); self.active_source.start()

    def start_live(self):
        self.stop_source(); self.active_source = SerialDataSource(); self.active_source.data_received.connect(self.handle_new_data); self.active_source.start()

    def toggle_recording(self):
        if self.ui.btn_record.isChecked():
            if not os.makedirs('logs', exist_ok=True): pass
            is_static = (self.ui.pages.currentIndex() == 0)
            self.csv_file = open(f"logs/log_{datetime.now().strftime('%H%M%S')}.csv", 'w', newline='')
            h = ['t','thrust','pres','mode'] if is_static else ['t','alt','vel','acc','pitch','roll','gps','batt','mode']
            csv.writer(self.csv_file).writerow(h)
            self.is_recording = True
        else:
            self.is_recording = False
            if self.csv_file: self.csv_file.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GroundStation()
    window.show()
    sys.exit(app.exec())