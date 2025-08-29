import tkinter as tk
from tkinter import ttk
import random
import threading
import time


class SensorPanel:
    def __init__(self, parent, gpio):
        self.gpio = gpio
        self.frame = ttk.Frame(parent)

        # Temperature sensor
        temp_frame = ttk.LabelFrame(self.frame, text="Temperature Sensor")
        temp_frame.pack(fill=tk.X, padx=10, pady=5)

        self.temp_value = tk.DoubleVar(value=22.5)
        ttk.Label(temp_frame, text="Temperature:").pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Label(temp_frame, textvariable=self.temp_value).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Label(temp_frame, text="°C").pack(side=tk.LEFT, padx=5, pady=5)

        temp_scale = ttk.Scale(temp_frame, from_=0, to=50, variable=self.temp_value,
                               command=lambda v: self.temp_value.set(round(float(v), 1)))
        temp_scale.pack(fill=tk.X, padx=5, pady=5)

        # Humidity sensor
        humid_frame = ttk.LabelFrame(self.frame, text="Humidity Sensor")
        humid_frame.pack(fill=tk.X, padx=10, pady=5)

        self.humid_value = tk.IntVar(value=45)
        ttk.Label(humid_frame, text="Humidity:").pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Label(humid_frame, textvariable=self.humid_value).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Label(humid_frame, text="%").pack(side=tk.LEFT, padx=5, pady=5)

        humid_scale = ttk.Scale(humid_frame, from_=0, to=100, variable=self.humid_value)
        humid_scale.pack(fill=tk.X, padx=5, pady=5)

        # Motion sensor
        motion_frame = ttk.LabelFrame(self.frame, text="Motion Sensor")
        motion_frame.pack(fill=tk.X, padx=10, pady=5)

        self.motion_value = tk.BooleanVar(value=False)
        ttk.Checkbutton(motion_frame, text="Motion Detected", variable=self.motion_value).pack(padx=5, pady=5)

        # Light sensor
        light_frame = ttk.LabelFrame(self.frame, text="Light Sensor")
        light_frame.pack(fill=tk.X, padx=10, pady=5)

        self.light_value = tk.IntVar(value=500)
        ttk.Label(light_frame, text="Light Level:").pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Label(light_frame, textvariable=self.light_value).pack(side=tk.LEFT, padx=5, pady=5)
        ttk.Label(light_frame, text="lux").pack(side=tk.LEFT, padx=5, pady=5)

        light_scale = ttk.Scale(light_frame, from_=0, to=1000, variable=self.light_value)
        light_scale.pack(fill=tk.X, padx=5, pady=5)

        # Simulate sensor reading changes
        self.simulate_sensors()

    def simulate_sensors(self):
        def update_sensors():
            while True:
                # Randomly adjust temperature
                temp_change = random.uniform(-0.5, 0.5)
                new_temp = max(0, min(50, self.temp_value.get() + temp_change))
                self.temp_value.set(round(new_temp, 1))

                # Randomly adjust humidity
                humid_change = random.randint(-2, 2)
                new_humid = max(0, min(100, self.humid_value.get() + humid_change))
                self.humid_value.set(new_humid)

                # Randomly toggle motion
                if random.random() < 0.1:  # 10% chance to change
                    self.motion_value.set(not self.motion_value.get())

                # Randomly adjust light level
                light_change = random.randint(-20, 20)
                new_light = max(0, min(1000, self.light_value.get() + light_change))
                self.light_value.set(new_light)

                time.sleep(2)

        thread = threading.Thread(target=update_sensors, daemon=True)
        thread.start()