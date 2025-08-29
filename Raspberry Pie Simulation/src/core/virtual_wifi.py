import time
import random
import paho.mqtt.client as mqtt

class VirtualWiFi:
    def __init__(self):
        self.connected = False
        self.ssid = None
        self.strength = 0

        # MQTT
        self.mqtt_client = None
        self.mqtt_connected = False

    # -------------------- Wi-Fi Methods --------------------
    def connect(self, ssid, password):
        print(f"Connecting to Wi-Fi '{ssid}'...")
        time.sleep(1)

        if random.random() < 0.9:  # 90% chance to connect
            self.connected = True
            self.ssid = ssid
            self.strength = random.randint(60, 100)
            print("Wi-Fi connected successfully!")
            print(f"Signal strength: {self.strength}%")
        else:
            print("Wi-Fi connection failed!")

    def disconnect(self):
        if self.connected:
            print(f"Disconnecting from Wi-Fi '{self.ssid}'...")
            self.connected = False
            self.ssid = None
            self.strength = 0
            print("Wi-Fi disconnected")
        else:
            print("Not connected to any Wi-Fi network")

    def scan(self):
        print("Scanning for Wi-Fi networks...")
        time.sleep(1)
        networks = [
            {"ssid": "HomeNetwork", "strength": random.randint(60, 100), "encryption": "WPA2"},
            {"ssid": "GuestWiFi", "strength": random.randint(40, 80), "encryption": "WPA2"},
            {"ssid": "CoffeeShop", "strength": random.randint(20, 60), "encryption": "Open"},
            {"ssid": "Library", "strength": random.randint(30, 70), "encryption": "WPA2"},
        ]
        return networks

    def status(self):
        return {
            "connected": self.connected,
            "ssid": self.ssid,
            "strength": self.strength
        }

    # -------------------- MQTT Methods --------------------
    def connect_mqtt(self, broker="localhost", port=1883, client_id="virtual_pi", username=None, password=None, tls=None):
        if not self.connected:
            print("Wi-Fi not connected! Cannot start MQTT")
            return

        self.mqtt_client = mqtt.Client(client_id=client_id)
        if username and password:
            self.mqtt_client.username_pw_set(username, password)
        if tls:
            self.mqtt_client.tls_set(ca_certs=tls)
            self.mqtt_client.tls_insecure_set(False)

        self.mqtt_client.on_connect = self._on_connect
        self.mqtt_client.on_disconnect = self._on_disconnect

        try:
            self.mqtt_client.connect(broker, port)
            self.mqtt_client.loop_start()
        except Exception as e:
            print(f"MQTT connection failed: {e}")

    def _on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            self.mqtt_connected = True
            print("MQTT connected successfully!")
        else:
            print(f"MQTT connection failed with code {rc}")

    def _on_disconnect(self, client, userdata, rc):
        self.mqtt_connected = False
        print("MQTT disconnected")

    def publish(self, topic, payload, qos=1, retain=False):
        if self.mqtt_client and self.mqtt_connected:
            self.mqtt_client.publish(topic, payload, qos=qos, retain=retain)
        else:
            print(f"[MQTT] Not connected. Topic={topic}, payload={payload}")
