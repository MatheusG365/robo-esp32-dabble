"""Controle independente de periféricos; velocidades lógicas em -100..100."""
from math import sin, cos, pi
from time import ticks_diff
import config


class RobotController:
    def __init__(self):
        self.armed = False
        self.last_command = None
        self.left = 0
        self.right = 0

    def stop(self):
        self.left = self.right = 0
        self.armed = False
        self.last_command = None

    def expire(self, now):
        timeout = config.COMMAND_TIMEOUT_MS
        if timeout > 0 and self.last_command is not None and ticks_diff(now, self.last_command) >= timeout:
            self.stop()
            return True
        return False

    def accept(self, command, now):
        # Verificar antes de renovar para impedir que um pacote tardio esconda o timeout.
        self.expire(now)
        mode, buttons, direction = command
        if buttons & 2:                 # Select para somente as duas rodas controladas.
            self.stop()
            return
        neutral_direction = direction == 0 if mode == 1 else (direction & 7) <= config.JOYSTICK_DEADZONE
        neutral = buttons == 0 and neutral_direction
        self.last_command = now
        if not self.armed:
            if neutral:
                self.armed = True
            return
        speed = config.DRIVE_SPEED
        if mode == 1:
            speed = config.ARROW_DRIVE_SPEED
            # Setas têm prioridade, inclusive quando os dois grupos estão pressionados.
            selected = direction
            if not selected:
                selected = (int(bool(buttons & 4)) |
                            (int(bool(buttons & 16)) << 1) |
                            (int(bool(buttons & 32)) << 2) |
                            (int(bool(buttons & 8)) << 3))
                if selected:
                    speed = config.FAST_DRIVE_SPEED
            forward = int(bool(selected & 1)) - int(bool(selected & 2))
            turn = int(bool(selected & 8)) - int(bool(selected & 4))
        else:
            radius = direction & 7
            if radius <= config.JOYSTICK_DEADZONE:
                forward = turn = 0
            else:
                angle = (direction >> 3) * 15 * pi / 180
                forward = radius / 7 * sin(angle)
                turn = radius / 7 * cos(angle)
        # Corrige frente/ré na montagem, preservando o sentido dos giros laterais.
        forward = -forward
        left, right = forward + turn, forward - turn
        scale = max(1, abs(left), abs(right))
        self.left = int(round(left / scale * speed))
        self.right = int(round(right / scale * speed))
