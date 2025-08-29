import time
import threading
import paho.mqtt.client as mqtt

from src.core.virtual_gpio import VirtualGPIOPi3, PinMode
from src.gui.sensor_panel import SensorPanel
from src.gui.main_window import MainWindow
from src.core.virtual_wifi import VirtualWiFi

# ============================
# Virtual Raspberry Pi Setup
# ============================
gpio = VirtualGPIOPi3()
wifi = VirtualWiFi()

# LED Pin
LED_PIN = 17
gpio.setup(LED_PIN, PinMode.OUTPUT)

# Start GUI in a separate thread
def start_gui():
    global app
    app = MainWindow()
    # Replace default sensor panel with our panel
    app.sensor_panel = SensorPanel(app.notebook, gpio)
    app.run()

gui_thread = threading.Thread(target=start_gui, daemon=True)
gui_thread.start()

time.sleep(1)  # wait GUI to initialize

# ============================
# MQTT Setup
# ============================
BROKER = "localhost"
PORT = 8883
CONTROL_TOPIC = "control/ultraX"    # Admin sends 1/0 here
SENSOR_TOPIC_PREFIX = "virtualPi3"
USERNAME = "admin"
PASSWORD = "StrongPassword123"
CLIENT_ID = "virtual_pi_001"

client = mqtt.Client(client_id=CLIENT_ID, clean_session=False)
client.tls_set(ca_certs="server.crt")
client.username_pw_set(USERNAME, PASSWORD)
client.will_set(CONTROL_TOPIC, payload="offline", qos=1, retain=True)

# ============================
# MQTT Callbacks
# ============================
def on_connect(c, userdata, flags, rc):
    print("[MQTT] Connected to broker, rc=", rc)
    c.subscribe(CONTROL_TOPIC, qos=1)

def on_message(c, userdata, msg):
    payload = msg.payload.decode()
    if payload == "1":
        gpio.output(LED_PIN, 1)
        print("[LED] ON")
    elif payload == "0":
        gpio.output(LED_PIN, 0)
        print("[LED] OFF")
    else:
        print(f"[MQTT] Unknown command: {payload}")

client.on_connect = on_connect
client.on_message = on_message
client.connect(BROKER, PORT)
client.loop_start()

# ============================
# Sensor Publishing Loop
# ============================
def sensor_loop():
    while True:
        try:
            # Read values directly from GUI
            temp = app.sensor_panel.temp_value.get()
            humidity = app.sensor_panel.humid_value.get()
            light = app.sensor_panel.light_value.get()
            motion = app.sensor_panel.motion_value.get()

            # Publish to MQTT
            client.publish(f"{SENSOR_TOPIC_PREFIX}/temp", f"{temp:.2f}", qos=1, retain=False)
            client.publish(f"{SENSOR_TOPIC_PREFIX}/humidity", str(humidity), qos=1, retain=False)
            client.publish(f"{SENSOR_TOPIC_PREFIX}/light", str(light), qos=1, retain=False)
            client.publish(f"{SENSOR_TOPIC_PREFIX}/motion", str(int(motion)), qos=1, retain=False)

            # Console log
            print(f"[Sensors] Temp={temp:.1f}°C Humidity={humidity}% Light={light} lux Motion={'Yes' if motion else 'No'}")
            print(f"[LED] Pin17={'ON' if gpio.input(LED_PIN) else 'OFF'}")
            print("-"*50)
        except Exception as e:
            print("[Error]", e)

        time.sleep(2)

# Start sensor loop in a separate thread
threading.Thread(target=sensor_loop, daemon=True).start()

# ============================
# Keep Script Running
# ============================
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("[VirtualPi] Stopping...")
    gpio.cleanup()
    client.loop_stop()
    client.disconnect()
