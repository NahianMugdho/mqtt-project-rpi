import time


class VirtualPWM:
    def __init__(self, gpio):
        self.gpio = gpio

    def start(self, pin, duty_cycle, frequency=1000):
        self.gpio.pwm_start(pin, duty_cycle, frequency)

    def change_duty_cycle(self, pin, duty_cycle):
        self.gpio.pwm_change_duty_cycle(pin, duty_cycle)

    def change_frequency(self, pin, frequency):
        self.gpio.pwm_change_frequency(pin, frequency)

    def stop(self, pin):
        self.gpio.pwm_stop(pin)