import unittest
from src.core.virtual_gpio import VirtualGPIOPi3, PinMode


class TestVirtualGPIO(unittest.TestCase):
    def setUp(self):
        self.gpio = VirtualGPIOPi3()

    def test_pin_setup(self):
        self.gpio.setup(17, self.gpio.OUT)
        self.assertEqual(self.gpio.pins[17].mode, PinMode.OUTPUT)

    def test_output_high(self):
        self.gpio.setup(17, self.gpio.OUT)
        self.gpio.output(17, 1)
        self.assertEqual(self.gpio.pins[17].value, 1)

    def test_output_low(self):
        self.gpio.setup(17, self.gpio.OUT)
        self.gpio.output(17, 0)
        self.assertEqual(self.gpio.pins[17].value, 0)

    def test_input_read(self):
        self.gpio.setup(27, self.gpio.IN)
        self.gpio.pins[27].value = 1
        self.assertEqual(self.gpio.input(27), 1)

    def test_pwm(self):
        self.gpio.setup(18, self.gpio.OUT)
        self.gpio.pwm_start(18, 50)
        self.assertEqual(self.gpio.pins[18].pwm_value, 50)
        self.assertEqual(self.gpio.pins[18].mode, PinMode.PWM)

    def test_cleanup(self):
        self.gpio.setup(17, self.gpio.OUT)
        self.gpio.output(17, 1)
        self.gpio.cleanup(17)
        self.assertEqual(self.gpio.pins[17].mode, PinMode.UNKNOWN)
        self.assertEqual(self.gpio.pins[17].value, 0)


if __name__ == "__main__":
    unittest.main()