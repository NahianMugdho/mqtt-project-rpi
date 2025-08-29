# import tkinter as tk
# from tkinter import ttk
# import threading
# import time
#
# class MonitorPanel:
#     """
#     Live monitor for GPIO and Sensor values.
#     Updates in real-time from the VirtualPi3 simulator.
#     """
#     def __init__(self, parent, gpio, sensor_panel, wifi):
#         self.gpio = gpio
#         self.sensor_panel = sensor_panel
#         self.wifi = wifi
#         self.frame = ttk.Frame(parent)
#
#         # Sensors
#         sensor_frame = ttk.LabelFrame(self.frame, text="Sensors")
#         sensor_frame.pack(fill=tk.X, padx=10, pady=5)
#
#         self.temp_var = tk.DoubleVar(value=0)
#         self.humid_var = tk.IntVar(value=0)
#         self.light_var = tk.IntVar(value=0)
#         self.motion_var = tk.StringVar(value="No")
#
#         ttk.Label(sensor_frame, text="Temperature:").grid(row=0, column=0, padx=5, pady=5)
#         ttk.Label(sensor_frame, textvariable=self.temp_var).grid(row=0, column=1, padx=5, pady=5)
#         ttk.Label(sensor_frame, text="°C").grid(row=0, column=2, padx=5, pady=5)
#
#         ttk.Label(sensor_frame, text="Humidity:").grid(row=1, column=0, padx=5, pady=5)
#         ttk.Label(sensor_frame, textvariable=self.humid_var).grid(row=1, column=1, padx=5, pady=5)
#         ttk.Label(sensor_frame, text="%").grid(row=1, column=2, padx=5, pady=5)
#
#         ttk.Label(sensor_frame, text="Light:").grid(row=2, column=0, padx=5, pady=5)
#         ttk.Label(sensor_frame, textvariable=self.light_var).grid(row=2, column=1, padx=5, pady=5)
#         ttk.Label(sensor_frame, text="lux").grid(row=2, column=2, padx=5, pady=5)
#
#         ttk.Label(sensor_frame, text="Motion:").grid(row=3, column=0, padx=5, pady=5)
#         ttk.Label(sensor_frame, textvariable=self.motion_var).grid(row=3, column=1, padx=5, pady=5)
#
#         # GPIO
#         gpio_frame = ttk.LabelFrame(self.frame, text="GPIO Pins")
#         gpio_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
#
#         self.gpio_vars = {}
#         for pin in range(2, 28):
#             var = tk.StringVar(value="LOW")
#             ttk.Label(gpio_frame, text=f"GPIO {pin}").grid(row=(pin-2)//7, column=((pin-2)%7)*2, padx=5, pady=5)
#             ttk.Label(gpio_frame, textvariable=var).grid(row=(pin-2)//7, column=((pin-2)%7)*2+1, padx=5, pady=5)
#             self.gpio_vars[pin] = var
#
#         # Start update thread
#         self.running = True
#         threading.Thread(target=self.update_loop, daemon=True).start()
#
#     def update_loop(self):
#         while self.running:
#             # Update sensor values
#             self.temp_var.set(self.sensor_panel.temp_value.get())
#             self.humid_var.set(self.sensor_panel.humid_value.get())
#             self.light_var.set(self.sensor_panel.light_value.get())
#             self.motion_var.set("Yes" if self.sensor_panel.motion_value.get() else "No")
#
#             # Update GPIO values
#             for pin, var in self.gpio_vars.items():
#                 state = "HIGH" if self.gpio.input(pin) else "LOW"
#                 var.set(state)
#
#             # Optional: publish values to MQTT automatically
#             if self.wifi.mqtt_connected:
#                 self.wifi.publish("virtualPi3/temp", str(self.temp_var.get()))
#                 self.wifi.publish("virtualPi3/humidity", str(self.humid_var.get()))
#                 self.wifi.publish("virtualPi3/light", str(self.light_var.get()))
#                 self.wifi.publish("virtualPi3/motion", str(int(self.sensor_panel.motion_value.get())))
#
#                 for pin in self.gpio_vars:
#                     self.wifi.publish(f"virtualPi3/gpio/{pin}", str(self.gpio.input(pin)))
#
#             time.sleep(2)
#
#     def stop(self):
#         self.running = False
import tkinter as tk
from tkinter import ttk
import threading
import time

class MonitorPanel:
    """
    Live sensor monitor for VirtualPi3.
    Publishes to MQTT and logs to console.
    """
    def __init__(self, parent, sensor_panel, wifi):
        self.sensor_panel = sensor_panel
        self.wifi = wifi
        self.frame = ttk.Frame(parent)

        # Sensors UI
        sensor_frame = ttk.LabelFrame(self.frame, text="Sensor Monitor")
        sensor_frame.pack(fill=tk.X, padx=10, pady=5)

        self.temp_var = tk.DoubleVar(value=0)
        self.humid_var = tk.IntVar(value=0)
        self.light_var = tk.IntVar(value=0)
        self.motion_var = tk.StringVar(value="No")

        ttk.Label(sensor_frame, text="Temperature:").grid(row=0, column=0, padx=5, pady=5)
        ttk.Label(sensor_frame, textvariable=self.temp_var).grid(row=0, column=1, padx=5, pady=5)
        ttk.Label(sensor_frame, text="°C").grid(row=0, column=2, padx=5, pady=5)

        ttk.Label(sensor_frame, text="Humidity:").grid(row=1, column=0, padx=5, pady=5)
        ttk.Label(sensor_frame, textvariable=self.humid_var).grid(row=1, column=1, padx=5, pady=5)
        ttk.Label(sensor_frame, text="%").grid(row=1, column=2, padx=5, pady=5)

        ttk.Label(sensor_frame, text="Light:").grid(row=2, column=0, padx=5, pady=5)
        ttk.Label(sensor_frame, textvariable=self.light_var).grid(row=2, column=1, padx=5, pady=5)
        ttk.Label(sensor_frame, text="lux").grid(row=2, column=2, padx=5, pady=5)

        ttk.Label(sensor_frame, text="Motion:").grid(row=3, column=0, padx=5, pady=5)
        ttk.Label(sensor_frame, textvariable=self.motion_var).grid(row=3, column=1, padx=5, pady=5)

        # Start update thread
        self.running = True
        threading.Thread(target=self.update_loop, daemon=True).start()

    def update_loop(self):
        while self.running:
            # Update sensor values
            temp = self.sensor_panel.temp_value.get()
            humid = self.sensor_panel.humid_value.get()
            light = self.sensor_panel.light_value.get()
            motion = self.sensor_panel.motion_value.get()

            self.temp_var.set(temp)
            self.humid_var.set(humid)
            self.light_var.set(light)
            self.motion_var.set("Yes" if motion else "No")

            # Console log
            print(f"[Monitor] Temp: {temp:.1f}°C | Humidity: {humid}% | Light: {light} lux | Motion: {motion}")

            # Publish to MQTT
            if hasattr(self.wifi, "mqtt_connected") and self.wifi.mqtt_connected:
                self.wifi.publish("virtualPi3/temp", f"{temp:.1f}")
                self.wifi.publish("virtualPi3/humidity", str(humid))
                self.wifi.publish("virtualPi3/light", str(light))
                self.wifi.publish("virtualPi3/motion", str(int(motion)))

            time.sleep(2)

    def stop(self):
        self.running = False

