from src.core.virtual_gpio import VirtualGPIOPi3
import time


def blink_led():
    """Example: Blink an LED connected to pin 17"""
    gpio = VirtualGPIOPi3()

    # Set up pin 17 as output
    gpio.setup(17, gpio.OUT)

    print("Blinking LED on pin 17...")

    try:
        while True:
            # Turn LED on
            gpio.output(17, 1)
            time.sleep(1)

            # Turn LED off
            gpio.output(17, 0)
            time.sleep(1)

    except KeyboardInterrupt:
        print("Stopping...")
        gpio.cleanup()


if __name__ == "__main__":
    blink_led()