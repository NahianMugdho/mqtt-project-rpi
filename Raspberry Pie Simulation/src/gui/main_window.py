import tkinter as tk
from tkinter import ttk, messagebox
import threading
import time
from src.core.virtual_gpio import VirtualGPIOPi3, PinMode
from .pin_view import PinView
from .sensor_panel import SensorPanel
from .wifi_panel import WiFiPanel
from .monitor_panel import MonitorPanel



class MainWindow:
    def __init__(self,gpio_instance=None):
        self.root = tk.Tk()
        self.root.title("Virtual Raspberry Pi 3 Simulator")
        self.root.geometry("900x700")

        # Initialize GPIO
        # Initialize GPIO
        self.gpio = gpio_instance if gpio_instance else VirtualGPIOPi3()

        # Setup UI
        self.setup_ui()

        # Start update thread
        self.running = True
        self.update_thread = threading.Thread(target=self.update_dashboard, daemon=True)
        self.update_thread.start()

    def setup_ui(self):
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # GPIO Tab
        self.gpio_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.gpio_frame, text="GPIO")

        # Pin grid
        pin_frame = ttk.LabelFrame(self.gpio_frame, text="GPIO Pins")
        pin_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.pin_views = {}
        for i, pin in enumerate(range(2, 28)):
            row = i // 7
            col = i % 7

            pin_view = PinView(pin_frame, pin, self.gpio)
            pin_view.grid(row=row, column=col, padx=5, pady=5)
            self.pin_views[pin] = pin_view

        # Control buttons
        button_frame = ttk.Frame(self.gpio_frame)
        button_frame.pack(fill=tk.X, padx=10, pady=5)

        ttk.Button(button_frame, text="Cleanup All", command=self.cleanup_all).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=5)

        # Sensors Tab
        self.sensor_panel = SensorPanel(self.notebook, self.gpio)
        self.notebook.add(self.sensor_panel.frame, text="Sensors")

        # Wi-Fi Tab
        self.wifi_panel = WiFiPanel(self.notebook)
        self.notebook.add(self.wifi_panel.frame, text="Wi-Fi")
        # After initializing sensor_panel and wifi_panel
        self.monitor_panel = MonitorPanel(self.notebook,  self.sensor_panel, self.wifi_panel.wifi)
        self.notebook.add(self.monitor_panel.frame, text="Monitor")

        # Examples Tab
        self.setup_examples_tab()

    def setup_examples_tab(self):
        examples_frame = ttk.Frame(self.notebook)
        self.notebook.add(examples_frame, text="Examples")

        ttk.Label(examples_frame, text="Example Programs", font=("Arial", 14, "bold")).pack(pady=10)

        example_frame = ttk.Frame(examples_frame)
        example_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        examples = [
            ("Blinking LED", self.run_blink_example),
            ("Button Controlled LED", self.run_button_led_example),
            ("PWM Fade", self.run_pwm_example)

        ]

        for i, (name, command) in enumerate(examples):
            ttk.Button(example_frame, text=name, command=command).grid(
                row=i, column=0, sticky="ew", padx=10, pady=5
            )

    def run_blink_example(self):
        def blink():
            import time
            led_pin = 17
            self.gpio.setup(led_pin, self.gpio.OUT)

            for _ in range(10):
                self.gpio.output(led_pin, 1)
                time.sleep(0.5)
                self.gpio.output(led_pin, 0)
                time.sleep(0.5)

            messagebox.showinfo("Example", "Blinking example completed!")

        threading.Thread(target=blink, daemon=True).start()

    def run_button_led_example(self):
        def button_led():
            import time
            button_pin = 27
            led_pin = 17

            self.gpio.setup(button_pin, self.gpio.IN, self.gpio.PUD_UP)
            self.gpio.setup(led_pin, self.gpio.OUT)

            # Simulate button presses
            for _ in range(5):
                self.gpio.output(button_pin, 0)  # Press
                self.gpio.output(led_pin, 1)
                time.sleep(0.5)

                self.gpio.output(button_pin, 1)  # Release
                self.gpio.output(led_pin, 0)
                time.sleep(0.5)

            messagebox.showinfo("Example", "Button LED example completed!")

        threading.Thread(target=button_led, daemon=True).start()

    def run_pwm_example(self):
        def pwm_fade():
            import time
            pwm_pin = 18

            self.gpio.setup(pwm_pin, self.gpio.OUT)
            self.gpio.pwm_start(pwm_pin, 0)

            # Fade in
            for duty in range(0, 101, 5):
                self.gpio.pwm_change_duty_cycle(pwm_pin, duty)
                time.sleep(0.1)

            # Fade out
            for duty in range(100, -1, -5):
                self.gpio.pwm_change_duty_cycle(pwm_pin, duty)
                time.sleep(0.1)

            self.gpio.pwm_stop(pwm_pin)
            messagebox.showinfo("Example", "PWM fade example completed!")

        threading.Thread(target=pwm_fade, daemon=True).start()

    def cleanup_all(self):
        self.gpio.cleanup()
        for pin_view in self.pin_views.values():
            pin_view.update_display()

    def reset(self):
        self.gpio.cleanup()
        # Reinitialize pins
        for pin in range(2, 28):
            self.gpio.pins[pin].mode = PinMode.UNKNOWN
            self.gpio.pins[pin].value = 0
            self.gpio.pins[pin].pwm_value = 0

        for pin_view in self.pin_views.values():
            pin_view.update_display()

    def update_dashboard(self):
        while self.running:
            for pin_view in self.pin_views.values():
                pin_view.update_display()
            time.sleep(0.1)

    def run(self):
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.on_close)
            self.root.mainloop()
        except KeyboardInterrupt:
            self.on_close()

    def on_close(self):
        self.running = False
        self.root.quit()
        self.root.destroy()