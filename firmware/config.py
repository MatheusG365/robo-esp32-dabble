"""Configuração para ESP32 clássico. Use números GPIO, não posição dos pinos."""
DEVICE_NAME = "RoboESP32"
ENA = 14
IN1 = 27
IN2 = 26
IN3 = 25
IN4 = 33
ENB = 32

DRIVE_SPEED = 60             # Joystick e acelerômetro: porcentagem do PWM máximo.
ARROW_DRIVE_SPEED = 30       # Setas do modo Digital, para manobras mais lentas.
FAST_DRIVE_SPEED = 100       # Triângulo, X, quadrado e círculo no modo Digital.
INVERT_LEFT = False          # Trocar para True se esta roda andar ao contrário.
INVERT_RIGHT = False
PWM_HZ = 1000
REVERSE_DELAY_MS = 30
COMMAND_TIMEOUT_MS = 0       # 0 mantém o comando até soltar ou desconectar; >0 exige repetição.
FRAME_TIMEOUT_MS = 250
JOYSTICK_DEADZONE = 1        # Raio 0..7; 0 e 1 representam neutro.
LOOP_MS = 10
RX_CAPACITY = 256
WATCHDOG_MS = 2000
ENABLE_WATCHDOG = True      # Para manutenção no REPL, alterar para False e reiniciar.
