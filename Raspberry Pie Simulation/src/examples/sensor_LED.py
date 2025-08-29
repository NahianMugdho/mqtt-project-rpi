# import time
# import threading
# import paho.mqtt.client as mqtt
# from src.core.virtual_gpio import VirtualGPIOPi3, PinMode
# from src.gui.sensor_panel import SensorPanel
# from src.gui.main_window import MainWindow
# from src.core.virtual_wifi import VirtualWiFi
#
# # -----------------------------
# # Virtual Raspberry Pi Setup
# # -----------------------------
# gpio = VirtualGPIOPi3()
# wifi = VirtualWiFi()
#
# LED_PIN = 17
# gpio.setup(LED_PIN, PinMode.OUTPUT)
#
# # Start GUI
# def start_gui():
#     global app
#     app = MainWindow(gpio_instance=gpio)
#     app.sensor_panel = SensorPanel(app.notebook, gpio)
#     app.run()
#
# threading.Thread(target=start_gui, daemon=True).start()
# time.sleep(1)  # wait GUI
#
# # -----------------------------
# # MQTT Setup
# # -----------------------------
# BROKER = "localhost"
# PORT = 8883
# USERNAME = "admin"
# PASSWORD = "StrongPassword123"
# TOPIC_TEMP = "virtualPi3/temp"
# TOPIC_HUMID = "virtualPi3/humidity"
# TOPIC_LIGHT = "virtualPi3/light"
# TOPIC_MOTION = "virtualPi3/motion"
# CONTROL_TOPIC = "control/ultraX"
# CLIENT_ID = "virtual_pi_sensors"
#
# client = mqtt.Client(client_id=CLIENT_ID, clean_session=False)
# client.username_pw_set(USERNAME, PASSWORD)
# client.tls_set(ca_certs="server.crt")  # if using TLS
#
# # Callback
# def on_message(c, userdata, msg):
#     payload = msg.payload.decode()
#     if payload == "1":
#         gpio.output(LED_PIN, 1)
#         print("[LED] ON")
#     elif payload == "0":
#         gpio.output(LED_PIN, 0)
#         print("[LED] OFF")
#     else:
#         print(f"[MQTT] Unknown command: {payload}")
#
# client.on_message = on_message
# client.connect(BROKER, PORT)
# client.loop_start()
# client.subscribe(CONTROL_TOPIC, qos=1)
#
# # -----------------------------
# # Sensor publishing
# # -----------------------------
# def publish_sensors():
#     while True:
#         try:
#             temp = app.sensor_panel.temp_value.get()
#             humidity = app.sensor_panel.humid_value.get()
#             light = app.sensor_panel.light_value.get()
#             motion = app.sensor_panel.motion_value.get()
#
#             client.publish(TOPIC_TEMP, f"{temp:.2f}")
#             client.publish(TOPIC_HUMID, str(humidity))
#             client.publish(TOPIC_LIGHT, str(light))
#             client.publish(TOPIC_MOTION, str(int(motion)))
#
#             print(f"[MQTT] Temp={temp:.1f}°C Humidity={humidity}% Light={light} lux Motion={'Yes' if motion else 'No'}")
#
#         except Exception as e:
#             print("[Error]", e)
#
#         time.sleep(2)
#
# threading.Thread(target=publish_sensors, daemon=True).start()
#
# # -----------------------------
# # Main monitor loop
# # -----------------------------
# try:
#     while True:
#         led_state = gpio.input(LED_PIN)
#         print(f"[Monitor] Pin {LED_PIN} = {'ON' if led_state else 'OFF'}")
#         time.sleep(3)
# except KeyboardInterrupt:
#     print("[VirtualPi] Stopping...")
#     gpio.cleanup()
#     client.loop_stop()
#     client.disconnect()
import time
import threading
import paho.mqtt.client as mqtt
from src.core.virtual_gpio import VirtualGPIOPi3, PinMode
from src.gui.sensor_panel import SensorPanel
from src.gui.main_window import MainWindow
from src.core.virtual_wifi import VirtualWiFi

# -----------------------------
# Virtual Raspberry Pi Setup
# -----------------------------
gpio = VirtualGPIOPi3()
wifi = VirtualWiFi()

LED_PIN = 17
gpio.setup(LED_PIN, PinMode.OUTPUT)

# -----------------------------
# Start GUI
# -----------------------------
app = None

def start_gui():
    global app
    app = MainWindow(gpio_instance=gpio)
    app.sensor_panel = SensorPanel(app.notebook, gpio)
    app.run()

gui_thread = threading.Thread(target=start_gui, daemon=True)
gui_thread.start()

# Wait until GUI is fully initialized
while app is None or not hasattr(app, 'sensor_panel'):
    time.sleep(0.5)

# -----------------------------
# MQTT Setup
# -----------------------------
BROKER = "localhost"
PORT = 8883
USERNAME = "admin"
PASSWORD = "StrongPassword123"
CLIENT_ID = "virtual_pi_sensors"
CONTROL_TOPIC = "control/ultraX"

TOPIC_TEMP = "virtualPi3/temp"
TOPIC_HUMID = "virtualPi3/humidity"
TOPIC_LIGHT = "virtualPi3/light"
TOPIC_MOTION = "virtualPi3/motion"

client = mqtt.Client(client_id=CLIENT_ID, clean_session=True)
client.username_pw_set(USERNAME, PASSWORD)
client.tls_set(ca_certs="server.crt")  # TLS certificate

# -----------------------------
# MQTT Callbacks
# -----------------------------
def on_connect(c, userdata, flags, rc):
    print(f"[MQTT] Connected with result code: {rc}")
    c.subscribe(CONTROL_TOPIC, qos=1)

def on_message(c, userdata, msg):
    payload = msg.payload.decode()
    if payload == "1":
        gpio.output(LED_PIN, 1)
        print("[LED] ON")
        client.publish("virtualPi3/led", "1")  # report LED state back
    elif payload == "0":
        gpio.output(LED_PIN, 0)
        print("[LED] OFF")
        client.publish("virtualPi3/led", "0")  # report LED state back
    else:
        print(f"[MQTT] Unknown command: {payload}")

client.on_connect = on_connect
client.on_message = on_message

client.connect(BROKER, PORT)
client.loop_start()

# -----------------------------
# Sensor publishing
# -----------------------------
def publish_sensors():
    while True:
        try:
            temp = app.sensor_panel.temp_value.get()
            humidity = app.sensor_panel.humid_value.get()
            light = app.sensor_panel.light_value.get()
            motion = app.sensor_panel.motion_value.get()

            client.publish(TOPIC_TEMP, f"{temp:.2f}", qos=1)
            client.publish(TOPIC_HUMID, f"{humidity}", qos=1)
            client.publish(TOPIC_LIGHT, f"{light}", qos=1)
            client.publish(TOPIC_MOTION, f"{int(motion)}", qos=1)

            print(f"[MQTT] Temp={temp:.1f}°C Humidity={humidity}% Light={light} lux Motion={'Yes' if motion else 'No'}")
        except Exception as e:
            print("[Sensor Publish Error]", e)

        time.sleep(2)

threading.Thread(target=publish_sensors, daemon=True).start()

# -----------------------------
# Main monitor loop
# -----------------------------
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

