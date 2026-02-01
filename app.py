import serial
import pynmea2
import time
import threading
import random
from flask import Flask, render_template
from flask_socketio import SocketIO

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# --- CONFIGURATION ---
SIMULATION_MODE = True  # เปลี่ยนเป็น False เมื่อเชื่อมต่อ GPS จริง
SERIAL_PORT = 'COM3'    # เปลี่ยนตามพอร์ตที่ตรวจพบใน Device Manager
BAUD_RATE = 9600

data_store = {
    "speed": 0,
    "max_speed": 0,
    "distance": 0.0,
    "satellites": "0/0",
    "elapsed_time": "0:00:00"
}

start_time = None

def gps_monitor():
    global start_time
    ser = None
    
    if not SIMULATION_MODE:
        try:
            ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        except Exception as e:
            print(f"Serial Error: {e}")

    while True:
        if SIMULATION_MODE or ser is None:
            current_speed = random.uniform(80, 110)
            sats = f"{random.randint(5, 12)}/17"
            time.sleep(0.1)
        else:
            try:
                line = ser.readline().decode('ascii', errors='replace')
                if line.startswith(('$GPRMC', '$GNRMC')):
                    msg = pynmea2.parse(line)
                    current_speed = msg.spd_over_grnd * 1.852 if msg.spd_over_grnd else 0
                elif line.startswith(('$GPGGA', '$GNGGA')):
                    msg = pynmea2.parse(line)
                    sats = f"{msg.num_sats}/17"
                else:
                    continue
            except:
                continue

        data_store["speed"] = round(current_speed, 1)
        if current_speed > data_store["max_speed"]:
            data_store["max_speed"] = round(current_speed, 1)
        
        if current_speed > 1:
            if start_time is None: start_time = time.time()
            seconds = int(time.time() - start_time)
            data_store["elapsed_time"] = time.strftime('%H:%M:%S', time.gmtime(seconds))
        
        data_store["satellites"] = sats
        socketio.emit('update_ui', data_store)

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    threading.Thread(target=gps_monitor, daemon=True).start()
    # กำหนด host='0.0.0.0' เfrom flask import Flask, render_template
from flask_socketio import SocketIO
import serial
import pynmea2
import threading

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# ตั้งค่า Serial สำหรับ GPS Module (ถ้ามี)
SERIAL_PORT = 'COM3' 

def read_hardware_gps():
    try:
        ser = serial.Serial(SERIAL_PORT, 9600, timeout=1)
        while True:
            line = ser.readline().decode('ascii', errors='replace')
            if line.startswith(('$GPRMC', '$GNRMC')):
                msg = pynmea2.parse(line)
                speed = msg.spd_over_grnd * 1.852 if msg.spd_over_grnd else 0
                socketio.emit('hw_speed_update', {'speed': round(speed, 1)})
    except:
        print("Hardware GPS not found, waiting for Browser GPS...")

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    threading.Thread(target=read_hardware_gps, daemon=True).start()
    socketio.run(app, host='0.0.0.0', port=5000)พื่อให้มือถือเข้าถึงได้ผ่าน IP
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)