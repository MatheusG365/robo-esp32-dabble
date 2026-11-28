"""Executar no ESP32 com mpremote run; verifica arquivos, BLE e saidas paradas."""
import os
import sys
import json
import hashlib
import binascii
from machine import Pin
from time import ticks_ms
import config
from hardware import MotorHardware
from ble_dabble import DabbleBLE

files = ("config.py", "dabble_protocol.py", "robot.py", "hardware.py", "ble_dabble.py", "app.py", "main.py")
hashes = {}
for name in files:
    with open(name, "rb") as source:
        hashes[name] = binascii.hexlify(hashlib.sha256(source.read()).digest()).decode()
print("BOARD_HASHES=" + json.dumps(hashes))
print("BOARD_INFO=" + repr(os.uname()))
print("MICROPYTHON=" + repr(sys.implementation))
hardware = MotorHardware()
link = None
try:
    hardware.stop(ticks_ms())
    assert hardware.left.pwm.duty_u16() == 0
    assert hardware.right.pwm.duty_u16() == 0
    assert all(Pin(n).value() == 0 for n in (config.IN1, config.IN2, config.IN3, config.IN4))
    print("NATIVE_PWM_AND_DIRECTION_ZERO=PASS")
    link = DabbleBLE()
    assert link.ble.active()
    assert link.ble.config("gap_name") == config.DEVICE_NAME
    print("NATIVE_BLE_SERVICE_AND_ADVERTISING=PASS " + config.DEVICE_NAME)
finally:
    hardware.close(ticks_ms())
    if link is not None:
        link.close()
print("BOARD_CHECK=PASS")
