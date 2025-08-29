from src.core.virtual_gpio import VirtualGPIOPi3
import time


def button_led():
    """Example: Control an LED with a button"""
    gpio = VirtualGPIOPi3()

    # Set up pin 17 as output (LED)
    gpio.setup(17, gpio.OUT)

    # Set up pin 27 as input with pull-up resistor (button)
    gpio.setup(27, gpio.IN, gpio.PUD_UP)

    print("Press the button to toggle the LED...")

    try:
        while True:
            # Read button state
            button_state = gpio.input(27)

            # If button is pressed (LOW because of pull-up)
            if button_state == 0:
                gpio.output(17, 1)  # Turn LED on
            else:
                gpio.output(17, 0)  # Turn LED off

            time.sleep(0.1)

    except KeyboardInterrupt:
        print("Stopping...")
        gpio.cleanup()


if __name__ == "__main__":
    button_led()