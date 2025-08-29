from ..core.virtual_gpio import VirtualGPIOPi3
import time


def pwm_control():
    """Example: Control LED brightness with PWM"""
    gpio = VirtualGPIOPi3()

    # Set up pin 18 as PWM output
    gpio.setup(18, gpio.OUT)
    gpio.pwm_start(18, 0)  # Start with 0% duty cycle

    print("Controlling LED brightness with PWM...")

    try:
        while True:
            # Fade in
            for duty in range(0, 101, 5):
                gpio.pwm_change_duty_cycle(18, duty)
                time.sleep(0.1)

            # Fade out
            for duty in range(100, -1, -5):
                gpio.pwm_change_duty_cycle(18, duty)
                time.sleep(0.1)

    except KeyboardInterrupt:
        print("Stopping...")
        gpio.pwm_stop(18)
        gpio.cleanup()


if __name__ == "__main__":
    pwm_control()