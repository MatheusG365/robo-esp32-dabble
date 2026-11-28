"""Substitui somente periféricos e relógio; não representa eletrônica ou rádio real."""
import sys


class Clock:
    MOD = 1 << 30

    def __init__(self):
        self.now = 0

    def ticks_ms(self):
        return self.now % self.MOD

    def advance(self, milliseconds):
        self.now += milliseconds

    def ticks_diff(self, a, b):
        return (a - b + self.MOD // 2) % self.MOD - self.MOD // 2


class Pin:
    OUT = 1
    pins = {}
    events = []

    def __init__(self, number, mode=None, value=None):
        self.number = number
        if value is not None:
            self.value(value)
        elif number not in self.pins:
            self.pins[number] = 0

    def value(self, value=None):
        if value is not None:
            self.pins[self.number] = value
            self.events.append(("pin", self.number, value))
        return self.pins[self.number]


class PWM:
    instances = {}

    def __init__(self, pin, freq, duty_u16=0):
        self.pin, self.freq, self.duty = pin, freq, duty_u16
        self.instances[pin.number] = self
        Pin.events.append(("pwm", pin.number, duty_u16))

    def duty_u16(self, value=None):
        if value is not None:
            assert 0 <= value <= 65535
            self.duty = value
            Pin.events.append(("pwm", self.pin.number, value))
        return self.duty

    def deinit(self):
        self.duty = 0


class WDT:
    def __init__(self, timeout):
        self.timeout, self.feeds = timeout, 0

    def feed(self):
        self.feeds += 1


class UUID:
    def __init__(self, value):
        self.value = value

    def __bytes__(self):
        data = bytes.fromhex(self.value.replace("-", ""))
        return bytes(data[i] for i in range(15, -1, -1))

    def __iter__(self):
        return iter(self.__bytes__())


class BLE:
    def __init__(self):
        self.buffers = {}
        self.notifications = []
        self.advertisements = []
        self.disconnections = []
        self.on = False

    def active(self, value=None):
        if value is not None:
            self.on = value
        return self.on

    def config(self, **kwargs):
        self.options = kwargs

    def irq(self, handler):
        self.handler = handler

    def gatts_register_services(self, services):
        self.services = services
        return ((10, 11),)

    def gatts_set_buffer(self, handle, size, append=False):
        self.buffers[handle] = bytearray()
        self.buffer_size = size
        self.append = append

    def gatts_read(self, handle):
        result = bytes(self.buffers[handle])
        if self.append:
            self.buffers[handle] = bytearray()
        return result

    def gatts_notify(self, connection, handle, data):
        self.notifications.append((connection, handle, bytes(data)))

    def gap_advertise(self, interval, **kwargs):
        self.advertisements.append((interval, kwargs))

    def gap_disconnect(self, handle):
        self.disconnections.append(handle)

    def connect(self, handle=1):
        self.handler(1, (handle, 0, bytes(6)))

    def disconnect(self, handle=1):
        self.handler(2, (handle, 0, bytes(6)))

    def write(self, data, connection=1, handle=11):
        self.buffers[handle] = bytearray(data)
        self.handler(3, (connection, handle))


clock = Clock()


def install():
    # MicroPython não permite instanciar type(sys); objetos simples servem em sys.modules.
    class module_type:
        def __init__(self, name):
            self.__name__ = name
    machine = module_type("machine")
    machine.Pin, machine.PWM, machine.WDT = Pin, PWM, WDT
    machine.disable_irq = lambda: 0
    machine.enable_irq = lambda state: None
    sys.modules["machine"] = machine
    bluetooth = module_type("bluetooth")
    bluetooth.BLE, bluetooth.UUID = BLE, UUID
    bluetooth.FLAG_READ = 2
    bluetooth.FLAG_WRITE_NO_RESPONSE = 4
    bluetooth.FLAG_WRITE = 8
    bluetooth.FLAG_NOTIFY = 16
    sys.modules["bluetooth"] = bluetooth
    time = module_type("time")
    time.ticks_ms, time.ticks_diff = clock.ticks_ms, clock.ticks_diff
    time.sleep_ms = clock.advance
    sys.modules["time"] = time


def reset():
    clock.now = 0
    Pin.pins.clear()
    Pin.events[:] = []
    PWM.instances.clear()
