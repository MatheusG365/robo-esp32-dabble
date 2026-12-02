# Manter o movimento enquanto o botão fica pressionado

O usuário relatou que precisava pressionar novamente a seta após um curto movimento.
O código encerrava o comando depois de 750 ms sem outro pacote, mesmo com a conexão
ativa. O valor padrão de `COMMAND_TIMEOUT_MS` passou a ser 0 e `RobotController.expire`
agora só aplica a expiração quando esse valor é positivo.

O estado recebido permanece ativo até um novo comando, liberação, centralização ou uma
condição de parada. Select, desconexão, overflow, neutro para rearmar e watchdog foram
mantidos. A correção anterior de frente/ré e os giros laterais foram preservados.

A [biblioteca oficial DabbleESP32](https://github.com/STEMpedia/DabbleESP32/blob/master/src/GamePadModule.cpp)
também consulta o estado de botão armazenado pelo processamento dos pacotes. O relato
do usuário é compatível com não haver novos pacotes durante uma pressão estável; não
foi feita captura dos pacotes do celular nesta revisão.

## Validação e instalação

- CPython: 35/35 testes passaram.
- MicroPython 1.27.0 WebAssembly: 35/35 testes passaram.
- Foram exercitados 30 segundos de tempo simulado sem pacotes repetidos, liberação,
  joystick, acelerômetro, Select, perda de conexão e necessidade de neutro para rearmar.
- Os testes do timeout opcional de 750 ms continuam passando quando ele é habilitado.
- `robot.py` e `config.py` foram gravados na ESP32 da COM5 e relidos com SHA256 idêntico
  aos arquivos locais. As versões anteriores foram preservadas localmente em `artifacts/`.
- Na ESP32 com MicroPython 1.29.0, `RobotApp.step` e os módulos de produção passaram no
  teste nativo com relógio e hardware substituídos: seis combinações de direção/modo
  mantiveram o estado por 30.000 ms simulados e pararam ao receber liberação. Select,
  desconexão e rearme também passaram.
- A placa reiniciou e iniciou o programa sem exceção. Os motores não foram acionados
  nos testes desta atualização. A conferência física pelo usuário ainda é necessária.

## Limite do controle por estado

Sem heartbeat periódico do aplicativo, silêncio não permite distinguir um botão mantido
de um aplicativo travado com a conexão ainda ativa. Se a liberação não chegar, o último
comando pode permanecer ativo. A perda de rádio só para os motores quando o stack BLE
detecta e informa a desconexão. O watchdog de 2 s cobre travamento do loop, não perda
de um evento do celular. Manter uma forma física de cortar a alimentação do robô.
