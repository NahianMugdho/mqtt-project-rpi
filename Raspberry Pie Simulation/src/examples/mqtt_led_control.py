import time
import threading
import paho.mqtt.client as mqtt

from src.core.virtual_gpio import VirtualGPIOPi3, PinMode
from src.gui.main_window import MainWindow
from src.gui.sensor_panel import SensorPanel
from src.core.virtual_wifi import VirtualWiFi

# ============================
# Virtual Raspberry Pi Setup
# ============================
gpio = VirtualGPIOPi3()
wifi = VirtualWiFi()

LED_PIN = 17
gpio.setup(LED_PIN, PinMode.OUTPUT)

# Start GUI in a separate thread
def start_gui():
    app = MainWindow(gpio_instance=gpio)   # <-- pass gpio here
    app.sensor_panel = SensorPanel(app.notebook, gpio)
    app.run()

gui_thread = threading.Thread(target=start_gui, daemon=True)
gui_thread.start()

time.sleep(1)

# ============================
# MQTT Setup
# ============================
BROKER = "localhost"
PORT = 8883
CONTROL_TOPIC = "control/ultraX"
USERNAME = "admin"
PASSWORD = "StrongPassword123"
CLIENT_ID = "virtual_pi_led"

client = mqtt.Client(client_id=CLIENT_ID, clean_session=True)
client.tls_set(ca_certs="server.crt")
client.username_pw_set(USERNAME, PASSWORD)

# ============================
# MQTT Callbacks
# ============================
def on_connect(c, userdata, flags, rc):
    print("[MQTT] Connected with result code:", rc)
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
# Keep Running
# ============================
try:
    while True:
        led_state = gpio.input(LED_PIN)
        print(f"[Monitor] Pin {LED_PIN} = {'ON' if led_state else 'OFF'}")
        time.sleep(3)

except KeyboardInterrupt:
    print("[VirtualPi] Stopping...")
    gpio.cleanup()
    client.loop_stop()
    client.disconnect()
