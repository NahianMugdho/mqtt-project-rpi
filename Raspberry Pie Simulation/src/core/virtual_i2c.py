import time


class VirtualI2C:
    def __init__(self):
        self.devices = {}

    def register_device(self, address, device):
        self.devices[address] = device
        print(f"I2C device registered at address 0x{address:02X}")

    def write(self, address, data):
        if address in self.devices:
            self.devices[address].write(data)
        else:
            print(f"I2C: Writing {data} to device 0x{address:02X} (no device registered)")

    def read(self, address, num_bytes):
        if address in self.devices:
            return self.devices[address].read(num_bytes)
        else:
            print(f"I2C: Reading {num_bytes} bytes from device 0x{address:02X} (no device registered)")
            return [0] * num_bytes

    def read_byte(self, address):
        return self.read(address, 1)[0]

    def write_byte(self, address, value):
        self.write(address, [value])