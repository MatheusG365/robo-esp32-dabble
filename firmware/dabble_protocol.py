"""Subconjunto do protocolo público Dabble: Gamepad e consulta de identidade.

Contrato documentado em specs/001-robo-dabble/contracts/dabble.md.
Não há checksum no protocolo original.
"""
from time import ticks_diff
import config


class FrameParser:
    MAX_FRAME = 64
    MAX_ARGS = 4
    MAX_ARG_SIZE = 32

    def __init__(self):
        self.buffer = bytearray()
        self.last_byte = None

    def reset(self):
        self.buffer = bytearray()
        self.last_byte = None

    def feed(self, data, now):
        if self.last_byte is not None and ticks_diff(now, self.last_byte) >= config.FRAME_TIMEOUT_MS:
            self.reset()
        frames = []
        for value in data:
            self.last_byte = now
            self.buffer.append(value)
            while self.buffer:
                if self.buffer[0] != 255:
                    self.buffer = self.buffer[1:]
                    continue
                if len(self.buffer) < 4:
                    break
                module, function, count = self.buffer[1:4]
                if module > 17 or count > self.MAX_ARGS:
                    self.buffer = self.buffer[1:]
                    continue
                position = 4
                args = []
                invalid = False
                incomplete = False
                for _ in range(count):
                    if len(self.buffer) <= position:
                        incomplete = True
                        break
                    size = self.buffer[position]
                    position += 1
                    if size > self.MAX_ARG_SIZE or position + size + 1 > self.MAX_FRAME:
                        invalid = True
                        break
                    if len(self.buffer) < position + size:
                        incomplete = True
                        break
                    args.append(bytes(self.buffer[position:position + size]))
                    position += size
                if invalid:
                    self.buffer = self.buffer[1:]
                    continue
                if incomplete or len(self.buffer) <= position:
                    break
                if self.buffer[position] != 0:
                    self.buffer = self.buffer[1:]
                    continue
                frames.append((module, function, args))
                self.buffer = self.buffer[position + 1:]
        return frames


def decode_gamepad(frame):
    module, mode, args = frame
    if module != 1 or mode not in (1, 2, 3) or len(args) != 1 or len(args[0]) != 2:
        return None
    buttons, direction = args[0]
    if buttons & 0xC0:
        return None
    if mode == 1 and direction & 0xF0:
        return None
    if mode != 1 and (direction >> 3) >= 24:
        return None
    return mode, buttons, direction
