import time


class VirtualSPI:
    def __init__(self, bus=0, device=0):
        self.bus = bus
        self.device = device
        print(f"SPI initialized on bus {bus}, device {device}")

    def write(self, data):
        print(f"SPI: Writing {data}")

    def read(self, num_bytes):
        print(f"SPI: Reading {num_bytes} bytes")
        return [0] * num_bytes

    def xfer(self, data):
        print(f"SPI: Transfer {data}")
        return [0] * len(data)