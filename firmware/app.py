"""Loop de integração: IRQ BLE não executa movimentos."""
from time import ticks_ms, sleep_ms
from machine import WDT
import config
from dabble_protocol import FrameParser, decode_gamepad
from robot import RobotController
from hardware import MotorHardware
from ble_dabble import DabbleBLE


class RobotApp:
    def __init__(self, hardware, link):
        self.hardware, self.link = hardware, link
        self.parser = FrameParser()
        self.robot = RobotController()
        self.hardware.stop(ticks_ms())

    def step(self):
        now = ticks_ms()
        connected, changed, overflow, data = self.link.poll()
        expired = self.robot.expire(now)
        if changed or overflow or expired or not connected:
            self.robot.stop()
            self.parser.reset()
            self.hardware.stop(now)
        if not connected or overflow:
            return
        # Após timeout, não reaproveitar bytes que chegaram antes do próximo ciclo.
        if expired:
            return
        for packet in self.parser.feed(data, now):
            command = decode_gamepad(packet)
            if command is not None:
                self.robot.accept(command, now)
            elif packet[0] == 0 and packet[1] == 3:
                self.link.notify(bytes.fromhex("ff000301040601050100"))
        self.hardware.apply(self.robot.left, self.robot.right, now)

    def close(self):
        self.robot.stop()
        try:
            self.hardware.close(ticks_ms())
        finally:
            self.link.close()


def run():
    hardware = MotorHardware()
    link = None
    app = None
    try:
        watchdog = WDT(timeout=config.WATCHDOG_MS) if config.ENABLE_WATCHDOG else None
        link = DabbleBLE()
        app = RobotApp(hardware, link)
        print("Dabble: conecte %s, abra Gamepad e solte controles para armar." % config.DEVICE_NAME)
        while True:
            app.step()
            if watchdog is not None:
                watchdog.feed()
            sleep_ms(config.LOOP_MS)
    finally:
        if app is not None:
            app.close()
        else:
            hardware.close(ticks_ms())
            if link is not None:
                link.close()
