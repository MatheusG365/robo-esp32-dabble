"""Somente duas rodas na L298N. O motor 3 é elétrico e independente do ESP32."""
from machine import Pin, PWM
from time import ticks_diff
import config


def safe_pins():
    # Os enables ficam baixos antes de configurar PWM ou iniciar Bluetooth.
    for number in (config.ENA, config.ENB, config.IN1, config.IN2, config.IN3, config.IN4):
        Pin(number, Pin.OUT, value=0)


class Wheel:
    def __init__(self, enable, a, b, inverted):
        self.a, self.b = Pin(a, Pin.OUT, value=0), Pin(b, Pin.OUT, value=0)
        self.pwm = PWM(Pin(enable, Pin.OUT, value=0), freq=config.PWM_HZ, duty_u16=0)
        self.inverted = inverted
        self.target = self.speed = self.last_sign = 0
        self.off_since = 0

    def _off(self, now):
        self.pwm.duty_u16(0)
        self.a.value(0)
        self.b.value(0)
        if self.speed:
            self.off_since = now
        self.speed = 0

    def update(self, target, now):
        target = max(-100, min(100, int(target)))
        if self.inverted:
            target = -target
        self.target = target
        sign = (target > 0) - (target < 0)
        if not sign:
            self._off(now)
            return
        if self.last_sign and sign != self.last_sign:
            self._off(now)
            if ticks_diff(now, self.off_since) < config.REVERSE_DELAY_MS:
                return
        if sign != self.last_sign or not self.speed:
            self.pwm.duty_u16(0)
            self.a.value(int(sign > 0))
            self.b.value(int(sign < 0))
        self.pwm.duty_u16(abs(target) * 65535 // 100)
        self.speed, self.last_sign = target, sign

    def close(self, now):
        self._off(now)
        self.pwm.deinit()


class MotorHardware:
    def __init__(self):
        safe_pins()
        self.left = Wheel(config.ENA, config.IN1, config.IN2, config.INVERT_LEFT)
        self.right = Wheel(config.ENB, config.IN3, config.IN4, config.INVERT_RIGHT)

    def apply(self, left, right, now):
        self.left.update(left, now)
        self.right.update(right, now)

    def stop(self, now):
        self.apply(0, 0, now)

    def close(self, now):
        try:
            self.stop(now)
            self.left.close(now)
            self.right.close(now)
        finally:
            safe_pins()
