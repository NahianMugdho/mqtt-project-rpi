#!/usr/bin/env python3
"""
Virtual Raspberry Pi 3 Simulator
A complete software simulation of Raspberry Pi 3 GPIO, PWM, I2C, SPI, and Wi-Fi
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.gui.main_window import MainWindow

def main():
    print("Starting Virtual Raspberry Pi 3 Simulator...")
    app = MainWindow()
    app.run()

if __name__ == "__main__":
    main()