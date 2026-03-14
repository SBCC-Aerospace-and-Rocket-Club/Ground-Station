import pyqtgraph as pg
from PyQt6.QtWidgets import (QVBoxLayout, QHBoxLayout, QWidget, 
                             QPushButton, QLabel, QStackedWidget, QComboBox)
from PyQt6.QtGui import QPixmap, QTransform
from PyQt6.QtCore import Qt

class GroundStationUI:
    def setup_ui(self, central_widget):
        self.main_layout = QVBoxLayout(central_widget)

        # --- Top Nav Bar ---
        self.nav_layout = QHBoxLayout()
        self.main_layout.addLayout(self.nav_layout)
        self.mode_selector = QComboBox()
        self.mode_selector.addItems(["Static Test Mode", "Flight Mode"])
        self.nav_layout.addWidget(QLabel("Mission:"))
        self.nav_layout.addWidget(self.mode_selector)
        self.nav_layout.addStretch()
        self.btn_record = QPushButton("Record: OFF")
        self.btn_record.setCheckable(True)
        self.connection_led = QLabel("  LINK: IDLE  ")
        self.nav_layout.addWidget(self.btn_record)
        self.nav_layout.addWidget(self.connection_led)

        # --- Shared Status ---
        self.status_label = QLabel("System Ready")
        self.status_label.setStyleSheet("font-family: monospace; color: #00FF00; background: black; padding: 5px;")
        self.main_layout.addWidget(self.status_label)

        self.pages = QStackedWidget()
        self.main_layout.addWidget(self.pages)

        # --- PAGE 1: STATIC ---
        self.static_page = QWidget()
        layout1 = QVBoxLayout(self.static_page)
        self.btn_mock_static = QPushButton("Run/Stop Static Mock")
        layout1.addWidget(self.btn_mock_static)
        self.static_graphs = pg.GraphicsLayoutWidget()
        layout1.addWidget(self.static_graphs)
        self.p_thrust = self.static_graphs.addPlot(title="Thrust (N)")
        self.thrust_curve = self.p_thrust.plot(pen='y')
        self.static_graphs.nextRow()
        self.p_pressure = self.static_graphs.addPlot(title="Pressure (PSI)")
        self.pressure_curve = self.p_pressure.plot(pen='c')
        self.pages.addWidget(self.static_page)

        # --- PAGE 2: FLIGHT ---
        self.flight_page = QWidget()
        layout2 = QVBoxLayout(self.flight_page)
        
        self.flight_ctrls = QHBoxLayout()
        self.btn_mock_flight = QPushButton("Run/Stop Flight Mock")
        self.btn_reset_flight = QPushButton("Reset Flight Data")
        self.flight_ctrls.addWidget(self.btn_mock_flight)
        self.flight_ctrls.addWidget(self.btn_reset_flight)
        layout2.addLayout(self.flight_ctrls)

        # Top Row of Graphs
        self.flight_graphs_top = pg.GraphicsLayoutWidget()
        layout2.addWidget(self.flight_graphs_top)
        self.p_alt = self.flight_graphs_top.addPlot(title="Altitude (m)")
        self.alt_curve = self.p_alt.plot(pen='y')
        self.p_vel = self.flight_graphs_top.addPlot(title="Velocity (m/s)")
        self.vel_curve = self.p_vel.plot(pen='c')

        # Bottom Row: Accel Graph and Rocket Visualizer
        self.bottom_row = QHBoxLayout()
        layout2.addLayout(self.bottom_row)

        self.flight_graphs_bot = pg.GraphicsLayoutWidget()
        self.p_accel = self.flight_graphs_bot.addPlot(title="Acceleration (G)")
        self.accel_curve = self.p_accel.plot(pen='m')
        self.bottom_row.addWidget(self.flight_graphs_bot)

        # Rocket Sprite Container
        self.rocket_container = QWidget()
        self.rocket_container.setMinimumWidth(300)
        self.rocket_layout = QVBoxLayout(self.rocket_container)
        self.rocket_title = QLabel("Orientation (Pitch)")
        self.rocket_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.rocket_label = QLabel()
        self.rocket_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # --- UPDATED SIZE LOGIC (Half Size: 125, 125) ---
        try:
            self.original_pixmap = QPixmap("rocket.png").scaled(125, 125, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
            self.rocket_label.setPixmap(self.original_pixmap)
        except:
            self.rocket_label.setText("rocket.png not found")
            
        self.rocket_layout.addWidget(self.rocket_title)
        self.rocket_layout.addWidget(self.rocket_label)
        self.bottom_row.addWidget(self.rocket_container)
        
        self.flight_info = QHBoxLayout()
        layout2.addLayout(self.flight_info)
        self.gps_label = QLabel("GPS: No Fix")
        self.batt_label = QLabel("Batt: --V")
        self.flight_info.addWidget(self.gps_label)
        self.flight_info.addWidget(self.batt_label)
        self.pages.addWidget(self.flight_page)

        # Global Connections
        self.bottom_btns = QHBoxLayout()
        self.main_layout.addLayout(self.bottom_btns)
        self.btn_csv = QPushButton("Load CSV")
        self.btn_live = QPushButton("Connect LoRa")
        self.bottom_btns.addWidget(self.btn_csv)
        self.bottom_btns.addWidget(self.btn_live)