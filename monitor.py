import paho.mqtt.client as mqtt
import pymysql
import time, sys, datetime

# ==============================
# MySQL config
# ==============================


# ==============================
# MQTT config
# ==============================
BROKER =  "localhost"
PORT = 8883
TOPIC = "virtualPi3/temp"
STATUS_TOPIC = "virtualPi3/light"
CONTROL_TOPIC = "control/ultraX"
client_id = "py_monitor_mongo"
# Username & Password
USERNAME = "admin"
PASSWORD = "StrongPassword123"
mqtt_client = mqtt.Client(client_id=client_id, clean_session=True)
# Set TLS
mqtt_client.tls_set(ca_certs="server.crt")  # self-signed certificate
mqtt_client.tls_insecure_set(False)  # because it's self-signed

# Set username/password
mqtt_client.username_pw_set(USERNAME, PASSWORD)
# ==============================
# MQTT Callbacks
# ==============================
def on_connect(c, userdata, flags, rc):
    if rc == 0:
        print("[monitor] Connected to MQTT broker")
        c.subscribe(TOPIC, qos=2)
        c.subscribe(STATUS_TOPIC, qos=1)
    else:
        print(f"[monitor] Failed to connect, return code {rc}")

def on_message(c, userdata, msg):
    topic = msg.topic
    payload = msg.payload.decode()
    qos = msg.qos
    timestamp = datetime.datetime.now()
    print(f"[monitor] RECV {topic} | qos={qos} | payload={payload}| timestamp={timestamp}")

    doc = {
        "topic": topic,
        "payload": payload,
        "qos": qos,
        "timestamp": timestamp
    }



# ==============================
# Main
# ==============================
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

mqtt_client.connect(BROKER, PORT)
mqtt_client.loop_start()

try:
    toggle = 0
    while True:
        value = "1" if toggle % 2 == 0 else "0"
        mqtt_client.publish(CONTROL_TOPIC, value, qos=1)
        print(f"[monitor] SENT {value} to {CONTROL_TOPIC}")
        toggle += 1
        time.sleep(5)
except KeyboardInterrupt:
    print("\n[monitor] stopping...")
finally:
    mqtt_client.loop_stop()
    mqtt_client.disconnect()


    sys.exit(0)