"""Copiar com os demais arquivos para a raiz do ESP32; executa ao iniciar."""
from hardware import safe_pins
safe_pins()

from app import run

if __name__ == "__main__":
    run()
