import tkinter as tk
from tkinter import ttk
from ..core.virtual_gpio import PinMode


class PinView:
    def __init__(self, parent, pin_number, gpio):
        self.pin_number = pin_number
        self.gpio = gpio

        self.frame = ttk.Frame(parent)

        # Pin label
        self.pin_label = ttk.Label(self.frame, text=f"Pin {pin_number}")
        self.pin_label.pack(pady=5)

        # Status indicator
        self.canvas = tk.Canvas(self.frame, width=30, height=30, bg="white")
        self.canvas.pack(pady=5)
        self.indicator = self.canvas.create_oval(5, 5, 25, 25, fill="gray")

        # Mode label
        self.mode_label = ttk.Label(self.frame, text="Mode: Unknown")
        self.mode_label.pack(pady=2)

        # Value label
        self.value_label = ttk.Label(self.frame, text="Value: 0")
        self.value_label.pack(pady=2)

        # Control buttons for output pins
        self.control_frame = ttk.Frame(self.frame)
        self.control_frame.pack(pady=5)

        self.high_button = ttk.Button(
            self.control_frame, text="High",
            command=lambda: self.set_pin_value(1)
        )
        self.high_button.pack(side=tk.LEFT, padx=2)

        self.low_button = ttk.Button(
            self.control_frame, text="Low",
            command=lambda: self.set_pin_value(0)
        )
        self.low_button.pack(side=tk.LEFT, padx=2)

        # PWM control
        self.pwm_frame = ttk.Frame(self.frame)
        self.pwm_label = ttk.Label(self.pwm_frame, text="PWM: 0%")
        self.pwm_label.pack(pady=2)

        self.pwm_var = tk.IntVar()
        self.pwm_scale = ttk.Scale(
            self.pwm_frame, from_=0, to=100,
            variable=self.pwm_var,
            command=self.update_pwm
        )
        self.pwm_scale.pack(pady=2)

        # Initial update
        self.update_display()

        # Forward geometry manager methods
    def grid(self, *args, **kwargs):
            self.frame.grid(*args, **kwargs)

    def pack(self, *args, **kwargs):
            self.frame.pack(*args, **kwargs)

    def place(self, *args, **kwargs):
            self.frame.place(*args, **kwargs)
    def set_pin_value(self, value):
        """Set pin HIGH/LOW if it’s an output pin"""
        if self.gpio.pins[self.pin_number].mode == PinMode.OUTPUT:
            self.gpio.output(self.pin_number, value)
            self.update_display()

    def update_pwm(self, value):
        """Update PWM duty cycle from slider"""
        duty_cycle = int(float(value))
        if self.gpio.pins[self.pin_number].mode == PinMode.PWM:
            self.gpio.pwm_change_duty_cycle(self.pin_number, duty_cycle)
            # ⚠️ Do NOT call update_display() here — it causes recursion
            self.pwm_label.config(text=f"PWM: {duty_cycle}%")

    def update_display(self):
        """Refresh the UI to reflect current pin state"""
        pin = self.gpio.pins[self.pin_number]

        # Update mode label
        self.mode_label.config(text=f"Mode: {pin.mode.value}")

        # Update value label
        if pin.mode == PinMode.PWM:
            self.value_label.config(text=f"PWM: {pin.pwm_value}%")
        else:
            self.value_label.config(text=f"Value: {pin.value}")

        # Update indicator color
        if pin.mode == PinMode.INPUT:
            color = "blue" if pin.value else "lightblue"
        elif pin.mode == PinMode.OUTPUT:
            color = "red" if pin.value else "darkred"
        elif pin.mode == PinMode.PWM:
            brightness = int(255 * (pin.pwm_value / 100))
            color = f"#{brightness:02x}0000"
        else:
            color = "gray"

        self.canvas.itemconfig(self.indicator, fill=color)

        # Show/hide controls based on mode
        if pin.mode == PinMode.OUTPUT:
            self.control_frame.pack(pady=5)
            self.pwm_frame.pack_forget()
        elif pin.mode == PinMode.PWM:
            self.control_frame.pack_forget()
            self.pwm_frame.pack(pady=5)
            self.pwm_var.set(pin.pwm_value)  # ✅ safe, no recursion
            self.pwm_label.config(text=f"PWM: {pin.pwm_value}%")
        else:
            self.control_frame.pack_forget()
            self.pwm_frame.pack_forget()
