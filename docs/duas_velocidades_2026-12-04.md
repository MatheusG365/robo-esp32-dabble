# Gamepad com dois grupos de velocidade — 04/12/2026

**Atualização posterior:** as setas foram reduzidas de 60% para 30%, preservando os símbolos
em 100% e os modos analógicos em 60%. Veja [a configuração atual](setas_30_2026-12-04.md).
Os percentuais e testes abaixo registram a implementação inicial de dois grupos.

No Gamepad Digital do Dabble, o grupo de setas da esquerda usa 60% do PWM e os quatro
símbolos da direita usam 100%. Ambos controlam as duas rodas; nenhum aciona o motor 3.

| Movimento | 60% | 100% |
| --- | --- | --- |
| Frente | Seta para cima | Triângulo |
| Ré | Seta para baixo | X / Cruz |
| Giro à esquerda | Seta esquerda | Quadrado |
| Giro à direita | Seta direita | Círculo |

Os bits foram conferidos no [cabeçalho oficial DabbleESP32](https://github.com/STEMpedia/DabbleESP32/blob/master/src/GamePadModule.h).
Combinações adjacentes de cada grupo fazem curvas. As setas têm prioridade quando os
dois grupos estão ativos, mantendo o limite de 60%. Comandos opostos se anulam no grupo
escolhido. Joystick e acelerômetro permanecem proporcionais e limitados a 60%; os símbolos
não substituem esses eixos nos modos analógicos. Start continua sem função de movimento.

A correção anterior de frente/ré, o estado mantido enquanto o botão fica pressionado,
a parada por liberação/Select/desconexão e o neutro para rearmar foram preservados.
Velocidades são configuradas em `DRIVE_SPEED=60` e `FAST_DRIVE_SPEED=100`. Uma mudança
de velocidade na mesma direção é imediata; reversões mantêm a pausa de 30 ms.
Os percentuais são de duty cycle PWM, não porcentagem de RPM medida.

## Verificação

- CPython: 41/41 testes passaram.
- MicroPython 1.27.0 WebAssembly: 41/41 testes passaram.
- Incluídos oito sentidos por grupo, valores do PWM, prioridade ao usar ambos, trocas
  de velocidade, comandos opostos, pressão mantida por 30 segundos simulados, liberação,
  Select, desconexão, rearme e limite dos modos analógicos.
- `config.py` e `robot.py` foram atualizados na COM5 e relidos com hashes iguais aos
  arquivos locais. A instalação usa arquivos temporários e troca por renomeação após
  conferir a sintaxe e a integridade; a configuração foi aplicada antes do controlador.
- Na ESP32 com MicroPython 1.29.0, o programa real passou em 16 combinações de direção,
  usando relógio e hardware substituídos. Prioridade, pressão mantida, liberação, Select,
  desconexão e saídas físicas zeradas também passaram. A placa reiniciou sem exceção.
- Os motores não foram acionados e os eventos do celular não foram capturados durante
  esses testes. O usuário deve conferir o movimento físico inicialmente com as rodas
  suspensas e com uma chave de alimentação acessível.

O controle mantém o último estado recebido enquanto a conexão está ativa. Um aplicativo
travado que preserve o vínculo, ou a perda do evento de soltar, pode manter o movimento.
A parada por perda de rádio depende da detecção de desconexão pelo stack BLE.
