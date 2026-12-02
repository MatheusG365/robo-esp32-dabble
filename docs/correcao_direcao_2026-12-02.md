# Correção de frente e ré — 02/12/2026

O usuário relatou que o comando de frente movia o robô para trás e o de ré movia para
frente. O eixo de avanço foi invertido em `firmware/robot.py`, antes da mistura com o
giro. Os comandos isolados de esquerda e direita foram preservados. O ajuste inclui
o avanço do joystick e do acelerômetro. Não foram alteradas pinagem, velocidade ou
proteções de parada e reversão.

## Verificações

- CPython: 32/32 testes passaram.
- MicroPython 1.27.0 WebAssembly: 32/32 testes passaram.
- Nova ESP32, COM5, MicroPython 1.29.0: apenas `robot.py` foi atualizado por troca atômica,
  após conferir a versão anterior e compilar a nova fonte. Uma cópia anterior foi
  preservada localmente em `artifacts/`, fora do Git.
- A leitura de `robot.py` na placa confirmou o SHA256
  `81b657ca75235ac39872a56c2d5f6244789152943068066dec5773a24e610746`.
- O controlador foi executado na ESP32 sem enviar comandos de movimento ao hardware.
  Frente gerou `(-60, -60)`, ré `(60, 60)`, esquerda `(-60, 60)` e direita `(60, -60)`.
  Os dois últimos resultados são iguais aos anteriores.
- Após reiniciar, o programa mostrou a identificação `RoboESP32` e permaneceu dez segundos
  sem exceção de inicialização.

Os sinais acima descrevem a polaridade lógica entregue à ponte H. A confirmação de
frente e ré físicos depende do teste do usuário na montagem. Os motores não foram
acionados durante esta atualização. No Dabble, reconectar, abrir Gamepad e soltar os
controles antes de testar os comandos.
