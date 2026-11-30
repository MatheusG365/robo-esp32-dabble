"""Comunicação Bluetooth BLE do robô com o aplicativo Dabble.

Salve este módulo completo como ble_dabble.py na raiz da ESP32.
O módulo app.py usa a classe DabbleBLE definida neste arquivo.
Os UUIDs seguem o DabbleESP32 oficial.
"""
import bluetooth
from machine import disable_irq, enable_irq
import config

SERVICE_UUID = bluetooth.UUID("6E400001-B5A3-F393-E0A9-E50E24DCCA9E")
TX_UUID = bluetooth.UUID("6E400003-B5A3-F393-E0A9-E50E24DCCA9E")
RX_UUID = bluetooth.UUID("6E400002-B5A3-F393-E0A9-E50E24DCCA9E")


class DabbleBLE:
    def __init__(self, ble=None):
        self.ble = ble if ble is not None else bluetooth.BLE()
        self.connection = None
        self.changed = False
        self.overflow = False
        self.advertise_pending = False
        self.closed = False
        self.buffer = bytearray(config.RX_CAPACITY)
        self.length = 0
        self.ble.active(True)
        # Backend nativo ESP32 NimBLE não aceita config(rxbuf=...).
        self.ble.config(gap_name=config.DEVICE_NAME)
        ((self.tx_handle, self.rx_handle),) = self.ble.gatts_register_services(((
            SERVICE_UUID, (
                (TX_UUID, bluetooth.FLAG_NOTIFY),
                (RX_UUID, bluetooth.FLAG_WRITE | bluetooth.FLAG_WRITE_NO_RESPONSE),
            )),))
        self.ble.gatts_set_buffer(self.rx_handle, config.RX_CAPACITY, True)
        self.ble.irq(self._irq)
        self.advertise()

    def advertise(self):
        # Flags + UUID128 + nome curto: até 31 bytes por pacote de advertising.
        name = config.DEVICE_NAME.encode()
        if len(name) > 29:
            raise ValueError("DEVICE_NAME deve ter no máximo 29 bytes UTF-8")
        data = b'\x02\x01\x06' + bytes((17, 7)) + bytes(SERVICE_UUID)
        response = bytes((len(name) + 1, 9)) + name
        self.ble.gap_advertise(100000, adv_data=data, resp_data=response)

    def _irq(self, event, data):
        if self.closed:
            return
        if event == 1:                       # _IRQ_CENTRAL_CONNECT
            handle = data[0]
            if self.connection is not None:
                self.ble.gap_disconnect(handle)
                return
            self.connection = handle
            self.length = 0
            self.changed = True
        elif event == 2:                     # _IRQ_CENTRAL_DISCONNECT
            if data[0] == self.connection:
                self.connection = None
                self.length = 0
                self.changed = True
                self.advertise_pending = True
        elif event == 3:                     # _IRQ_GATTS_WRITE
            handle, value_handle = data
            if value_handle != self.rx_handle:
                return
            chunk = self.ble.gatts_read(self.rx_handle)  # Copiar; dados IRQ podem ser transitórios.
            if handle != self.connection or self.overflow:
                return
            end = self.length + len(chunk)
            # Um buffer GATT cheio também pode indicar truncamento pelo stack.
            if len(chunk) >= config.RX_CAPACITY or end > config.RX_CAPACITY:
                self.length = 0
                self.overflow = True
                return
            self.buffer[self.length:end] = chunk
            self.length = end

    def poll(self):
        irq_state = disable_irq()
        try:
            connected = self.connection is not None
            changed, overflow = self.changed, self.overflow
            chunk = bytes(memoryview(self.buffer)[:self.length])
            self.length = 0
            self.changed = self.overflow = False
        finally:
            enable_irq(irq_state)
        if self.advertise_pending:
            self.advertise_pending = False
            if not connected:
                self.advertise()
        return connected, changed, overflow, chunk

    def notify(self, payload):
        if self.connection is not None:
            try:
                self.ble.gatts_notify(self.connection, self.tx_handle, payload)
            except OSError:
                pass                        # Cliente pode ter desconectado antes do notify.

    def close(self):
        self.closed = True
        if self.connection is not None:
            self.ble.gap_disconnect(self.connection)
        self.connection = None
        self.length = 0
        self.ble.active(False)
