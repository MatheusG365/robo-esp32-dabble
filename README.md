# Robô ESP32 com Dabble

Revisão de 28/11/2026 para o esquema de três alimentações: duas rodas na L298N e motor 3
direto em fonte própria. O firmware controla **somente as duas rodas** por BLE.

**Estado em 04/12/2026:** instalado na ESP32 com MicroPython 1.29.0. Setas a 30% e
símbolos a 100% do PWM no Gamepad Digital. Os arquivos atualizados foram gravados e
relidos na COM5; o teste nativo e a inicialização automática passaram. Os 41 testes
passaram no Python e no MicroPython virtual. Os motores não foram acionados durante
essa atualização; o comportamento físico deve ser conferido pelo usuário.
Consulte os registros de [direção](docs/correcao_direcao_2026-12-02.md),
[botão pressionado](docs/correcao_botao_segurado_2026-12-02.md) e
[duas velocidades](docs/duas_velocidades_2026-12-04.md) e [setas a 30%](docs/setas_30_2026-12-04.md).

![Portas do ESP32 e ligações à L298N](output/imagens/Portas_ESP32_L298N.png)

**O motor 3 não tem GPIO, não usa MOSFET no novo arranjo e não responde ao Dabble.** Ele liga
ao fechar seu circuito com a bateria. Select, timeout, desconexão e reinício do ESP32 não o
desligam. Use chave física apropriada à corrente para ligar e parar esse ramo independente.

## Portas necessárias

| ESP32 | L298N | Função |
| --- | --- | --- |
| GPIO 14 | ENA | PWM da roda esquerda |
| GPIO 27 | IN1 | Sentido da roda esquerda |
| GPIO 26 | IN2 | Sentido da roda esquerda |
| GPIO 25 | IN3 | Sentido da roda direita |
| GPIO 33 | IN4 | Sentido da roda direita |
| GPIO 32 | ENB | PWM da roda direita |
| GND | Borne GND | Referência comum |

Roda esquerda, ou roda 1: OUT1 e OUT2. Roda direita, ou roda 2: OUT3 e OUT4.
Remova jumpers ENA e ENB para usar PWM. O jumper do regulador 5V-EN é diferente.
Use nomes e números da tabela. **GND deve ir ao borne GND, nunca substituir ENB**.
O desenho acima é lógico: os blocos não indicam a posição física dos pinos na placa.
Alimentação não é conectada em GPIO de controle.

## Alimentação corrigida

- ESP32: USB de 5 V. Para a bateria nominal de 3,6 V, use módulo de alimentação adequado
  com saída USB regulada de 5 V. Não conecte a célula diretamente em 3V3, 5V ou VIN.
  Uma célula recarregável de 3,6/3,7 V pode chegar a 4,2 V carregada; o módulo ESP32 exige
  alimentação dentro dos limites do fabricante. Use bateria protegida e carregador apropriado.
- Rodas: fonte compatível com os motores no borne VS, frequentemente marcado 12V, da L298N;
  negativo no borne GND. O rótulo 12V do borne não define a tensão do motor. Não aplique 9 V
  no borne 5V da lógica. Confira regulador e jumper 5V-EN do módulo antes de alimentar.
- Motor 3: fonte independente, chave física e motor em seu circuito próprio. Nenhum fio no
  ESP32. O negativo desse ramo isolado não precisa ser unido ao GND do ESP32/L298N.
- Os negativos da alimentação do ESP32 e da L298N precisam compartilhar GND.
- Confirme a tensão nominal e corrente de partida dos motores. A aparência amarela não
  comprova que aceitam 9 V. PWM de 60% não garante proteção de um motor incompatível.

Faça as conexões com todas as fontes desligadas. Peça ajuda de um adulto com experiência
para conferir bateria, polaridade e alimentação antes de ligar.

## Controle Dabble

1. Ligue o ESP32, abra Dabble, conecte por BLE ao **RoboESP32** e abra **Gamepad**.
2. Comece em modo Digital e solte todos os controles para armar.
3. As setas da esquerda movem as rodas a **30%** do PWM; os símbolos da direita a **100%**.
4. Joystick e acelerômetro continuam proporcionais, limitados a 60%.
5. Solte todos os controles de movimento ou centralize o joystick para parar as rodas.
6. **Select para as rodas** e exige neutro para rearmar. Start não aciona motores.

| Movimento | Setas: 30% | Símbolos: 100% |
| --- | --- | --- |
| Frente | Cima | Triângulo |
| Ré | Baixo | X / Cruz |
| Giro à esquerda | Esquerda | Quadrado |
| Giro à direita | Direita | Círculo |

Duas direções adjacentes do mesmo grupo fazem curvas. Se os dois grupos forem
pressionados juntos, as setas de 30% têm prioridade. Direções opostas do grupo escolhido
se anulam. Os símbolos de movimento só atuam no modo Digital.
Os percentuais são do PWM, não uma medição da velocidade mecânica ou de RPM.

O último estado recebido é mantido enquanto a conexão continua ativa: não é necessário
receber pacotes repetidos ao segurar o botão. O comando de soltar ou centralizar para as
rodas imediatamente no próximo ciclo do programa.

Frente e ré foram invertidos no eixo de avanço para corrigir o sentido relatado na
montagem. Os giros de esquerda/direita foram preservados. O ajuste também se aplica ao
eixo de avanço do joystick e do acelerômetro.

ARROW_DRIVE_SPEED=30 limita somente as setas; DRIVE_SPEED=60 mantém o joystick e
o acelerômetro a 60%; FAST_DRIVE_SPEED=100 define os símbolos.
PWM de 1000 Hz e intervalo de reversão de 30 ms. Ajustes de velocidade e inversão de
cada roda ficam em firmware/config.py; reinicie após alterá-los.
Para o motor 3 girar anti-horário, confira pelo lado do eixo e ajuste a polaridade com a fonte
desligada. O ESP32 não determina nem altera esse sentido.

## Proteções e limites

Partida, desconexão BLE, overflow e Select desligam as rodas controladas. É necessário neutro
para rearmar. COMMAND_TIMEOUT_MS=0 desativa a parada por silêncio entre pacotes, permitindo
manter o botão pressionado. Um valor positivo, como 750, reativa essa parada para aplicativos
que transmitam estados periodicamente.

Se o aplicativo travar mantendo a conexão ou o comando de soltar não chegar, o último estado
pode permanecer ativo. A parada por perda de rádio depende do evento de desconexão BLE,
que não é necessariamente imediato. Mantenha uma chave de alimentação acessível.
O watchdog de 2 s reinicia a ESP32 se o loop travar; ele não verifica a idade do comando.
Nenhuma dessas proteções interrompe o motor 3 independente.

A placa ESP-32U fotografada tem conector de antena externa. Confira a antena de 2,4 GHz adequada
ao módulo para o Bluetooth. Alimentação, rádio e mecanismo reais precisam de teste de bancada.

## Instalar a atualização

Requer ESP32 clássico com MicroPython 1.27.0 ou versão compatível. Se necessário, instale
o firmware base adequado ao modelo da placa antes de copiar os arquivos.

A nova ESP32 foi verificada pela COM5 com MicroPython 1.29.0: arquivos, sintaxe,
inicialização, saídas inicialmente zeradas e inicialização do serviço BLE passaram.
Para as duas velocidades, foram atualizados firmware/config.py e firmware/robot.py.
As falhas da placa anterior permanecem no [registro histórico](docs/gravacao_2026-11-28.md).

Com todas as fontes dos motores desligadas, conecte somente o USB do ESP32 ao computador.
No Thonny, selecione MicroPython ESP32 e a porta correspondente. Copie todos os sete arquivos
de firmware/ para a raiz da placa; main.py por último. Se a versão anterior reiniciar durante
manutenção, primeiro desative ENABLE_WATCHDOG em config.py e reinicie. Restaure True ao terminar.
Após salvar, reinicie o ESP32 para iniciar o novo main.py.

Se o programa anterior ainda estiver na placa, ele pode manter o recurso antigo do GPIO 23.
A atualização completa remove essa função. O motor 3 do novo arranjo não deve ter ligação com esse GPIO.

## Testes reproduzíveis

```powershell
python tools/test.py
node tools/test_micropython.mjs
```

Não exigem pip/npm. O runner WASM e o interpretador oficial MicroPython 1.27.0 estão incluídos
em tools/vendor. Ambas as execuções passaram em 32/32 cenários, com somente GPIO, PWM, BLE e
relógio virtuais. Consulte docs/validacao.md. O desenho de portas está em output/imagens/.

## Fontes

- Protocolo Dabble: https://github.com/STEMpedia/DabbleESP32/tree/5b630a89b7e44d30da36c93984f7d735020fc040/src
- MicroPython: https://docs.micropython.org/en/v1.27.0/library/bluetooth.html
- Alimentação DevKitC, como referência: https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html
- Limites do módulo: https://documentation.espressif.com/esp32-wroom-32d_esp32-wroom-32u_datasheet_en.html
- L298: https://www.st.com/resource/en/datasheet/l298.pdf
