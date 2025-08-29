from setuptools import setup, find_packages

setup(
    name="VirtualRaspberryPi3",
    version="1.0.0",
    description="A virtual Raspberry Pi 3 simulator with GPIO, PWM, I2C, SPI, and Wi-Fi simulation",
    author="Your Name",
    author_email="your.email@example.com",
    packages=find_packages(where="src"),
    package_dir={"": "src"},
    install_requires=[
        "paho-mqtt",  # For MQTT support
    ],
    entry_points={
        "console_scripts": [
            "virtual-rpi3=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
    ],
    python_requires=">=3.6",
)