import time
import threading
import paho.mqtt.client as mqtt

from src.gui.sensor_panel import SensorPanel
from src.core.virtual_gpio import VirtualGPIOPi3
from src.gui.main_window import MainWindow

# ============================
# Virtual Raspberry Pi Setup
# ============================
gpio = VirtualGPIOPi3()

# Start GUI to get sensor panel
def start_gui():
    global app
    app = MainWindow()
    app.sensor_panel = SensorPanel(app.notebook, gpio)
    app.run()

gui_thread = threading.Thread(target=start_gui, daemon=True)
gui_thread.start()

time.sleep(1)  # Wait for GUI to initialize

# ============================
# MQTT Setup
# ============================
BROKER = "localhost"
PORT = 8883
USERNAME = "admin"
PASSWORD = "StrongPassword123"
TOPIC_TEMP = "virtualPi3/temp"
TOPIC_HUMID = "virtualPi3/humidity"
TOPIC_LIGHT = "virtualPi3/light"
TOPIC_MOTION = "virtualPi3/motion"

CLIENT_ID = "virtual_pi_sensors"
client = mqtt.Client(client_id=CLIENT_ID, clean_session=False)
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(ca_certs="server.crt")  # if using TLS
client.connect(BROKER, PORT)
client.loop_start()

# ============================
# Sensor publishing loop
# ============================
def publish_sensors():
    while True:
        try:
            # Read current values from GUI
            temp = app.sensor_panel.temp_value.get()
            humidity = app.sensor_panel.humid_value.get()
            light = app.sensor_panel.light_value.get()
            motion = app.sensor_panel.motion_value.get()

            # Publish to MQTT
            client.publish(TOPIC_TEMP, f"{temp:.2f}")
            client.publish(TOPIC_HUMID, str(humidity))
            client.publish(TOPIC_LIGHT, str(light))
            client.publish(TOPIC_MOTION, str(int(motion)))

            # Console log
            print(f"[MQTT] Temp={temp:.1f}°C Humidity={humidity}% Light={light} lux Motion={'Yes' if motion else 'No'}")

        except Exception as e:
            print("[Error]", e)

        time.sleep(2)

# Start publishing in a separate thread
threading.Thread(target=publish_sensors, daemon=True).start()

# Keep script running
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Stopping...")
    client.loop_stop()
    client.disconnect()
