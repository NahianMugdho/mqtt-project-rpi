import time
from enum import Enum


class PinMode(Enum):
    INPUT = "in"
    OUTPUT = "out"
    PWM = "pwm"
    I2C = "i2c"
    SPI = "spi"
    UNKNOWN = "unknown"


class VirtualPin:
    def __init__(self, number):
        self.number = number
        self.mode = PinMode.UNKNOWN
        self.value = 0
        self.pwm_value = 0
        self.pwm_frequency = 1000
        self.callback = None
        self.pull = None

    def set_callback(self, callback):
        self.callback = callback

    def trigger_callback(self):
        if self.callback:
            self.callback(self.number, self.value)


class VirtualGPIOPi3:
    BOARD = "board"
    BCM = "bcm"
    IN = PinMode.INPUT
    OUT = PinMode.OUTPUT
    PUD_UP = "up"
    PUD_DOWN = "down"

    def __init__(self, mode=BCM):
        self.mode = mode
        self.pins = {}
        self._setup_pins()
        print(f"Virtual Raspberry Pi 3 GPIO initialized in {mode} mode")

    def _setup_pins(self):
        # BCM numbering - pins 2-27
        for pin in range(2, 28):
            self.pins[pin] = VirtualPin(pin)

    def setmode(self, mode):
        self.mode = mode
        print(f"GPIO mode set to {mode}")

    def setup(self, pin, mode, pull_up_down=None):
        if pin not in self.pins:
            print(f"Pin {pin} does not exist")
            return

        self.pins[pin].mode = mode
        self.pins[pin].pull = pull_up_down

        mode_str = mode.value if isinstance(mode, PinMode) else mode
        print(f"Pin {pin} set as {mode_str}")
        if pull_up_down:
            print(f"  with pull {pull_up_down}")

    def output(self, pin, value):
        if pin not in self.pins:
            return

        old_value = self.pins[pin].value
        self.pins[pin].value = value

        if old_value != value and self.pins[pin].callback:
            self.pins[pin].trigger_callback()

        state = "HIGH" if value else "LOW"
        print(f"Pin {pin} -> {state}")

    def input(self, pin):
        if pin not in self.pins:
            return 0
        return self.pins[pin].value

    def add_event_detect(self, pin, edge, callback=None, bouncetime=None):
        if pin not in self.pins:
            return

        self.pins[pin].set_callback(callback)
        print(f"Event detection added to pin {pin} for {edge} edge")

    def pwm_start(self, pin, duty_cycle, frequency=1000):
        if pin not in self.pins:
            return

        self.pins[pin].mode = PinMode.PWM
        self.pins[pin].pwm_value = duty_cycle
        self.pins[pin].pwm_frequency = frequency
        print(f"Pin {pin} PWM started at {duty_cycle}% ({frequency}Hz)")

    def pwm_change_duty_cycle(self, pin, duty_cycle):
        if pin not in self.pins:
            return

        self.pins[pin].pwm_value = duty_cycle
        print(f"Pin {pin} PWM changed to {duty_cycle}%")

    def pwm_change_frequency(self, pin, frequency):
        if pin not in self.pins:
            return

        self.pins[pin].pwm_frequency = frequency
        print(f"Pin {pin} PWM frequency changed to {frequency}Hz")

    def pwm_stop(self, pin):
        if pin not in self.pins:
            return

        self.pins[pin].pwm_value = 0
        print(f"Pin {pin} PWM stopped")

    def cleanup(self, pin=None):
        if pin:
            if pin in self.pins:
                self.pins[pin].mode = PinMode.UNKNOWN
                self.pins[pin].value = 0
                self.pins[pin].pwm_value = 0
                print(f"Pin {pin} cleaned up")
        else:
            for pin_obj in self.pins.values():
                pin_obj.mode = PinMode.UNKNOWN
                pin_obj.value = 0
                pin_obj.pwm_value = 0
            print("All pins cleaned up")