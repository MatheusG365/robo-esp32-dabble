# Validação da revisão de 28 de novembro de 2026

Objetivo: duas rodas na L298N por Dabble BLE; motor 3 ligado diretamente à fonte independente.
GPIOs de controle: 14,27,26,25,33,32. Não há GPIO 23, saída de motor extra ou comando Triângulo.

## Origem e mudanças

A pasta anterior C:/Users/mathe/Documents/ChatGPT/Robo não existe mais. A busca por nomes
dos módulos em Documents não encontrou outra cópia. As fontes foram recuperadas da simulação
salva nesta conversa e comparadas com seus oito hashes SHA256. O registro está em artifacts/recovery.json.
O snapshot era anterior à correção do BLE nativo: foi reaplicada a remoção de config(rxbuf=...),
já verificada na placa em 22/11. O código atual configura gap_name e mantém buffers GATT/local de 256 bytes.

Alterações de produção: config.py não declara EXTRA; hardware.py cria somente seis GPIOs;
robot.py não produz estado de motor extra; app.py aplica apenas comandos das rodas.
Framing Dabble, UUIDs, mistura de direção, timeout e proteções foram preservados.

## Execuções desta revisão

| Comando | Interpretador | Resultado |
| --- | --- | --- |
| python tools/test.py | CPython 3.12.14 de 64 bits do runtime local | 32/32 PASS, exit 0 |
| node tools/test_micropython.mjs | MicroPython 1.27.0 WebAssembly oficial | 32/32 PASS, exit 0 |

Foram cobertos seis GPIOs sem saída extra, botões ignorados, direções e diagonais, joystick e
acelerômetro, liberação, Select, neutro, timeout de 749/750 ms, ticks com wrap, pacotes tardios,
atualização periódica, perda de conexão/reconexão, cliente adicional, overflow, ruído, pacotes
malformados, fragmentação/concatenação, payload estrangeiro, memória limitada do parser,
reversão com PWM zero/30 ms, inversão de roda, UUID/nome anunciado, identificação e cleanup.
Há regressão explícita para backend BLE que rejeita rxbuf.

## Nova placa e correção em dezembro

Em 01/12/2026, os sete arquivos foram conferidos diretamente na nova ESP32 com
MicroPython 1.29.0, pela COM5. Sintaxe, saídas paradas, inicialização BLE e execução
automática passaram. Em 02/12/2026, a correção de frente/ré foi testada nos dois ambientes
virtuais e instalada na placa, com leitura de hash e teste nativo do controlador.
Consulte [os resultados e limites da correção](correcao_direcao_2026-12-02.md).

Depois foi corrigida a interrupção ao manter um botão pressionado. A suíte atual passou
em 35/35 cenários nos dois ambientes. A atualização foi gravada e relida na COM5 e o
programa também passou no teste nativo com relógio e hardware substituídos.
Consulte [a validação e os limites desse comportamento](correcao_botao_segurado_2026-12-02.md).

Em 04/12/2026 foram adicionados os símbolos a 100% do PWM, mantendo as setas a 60%.
A suíte passou em 41/41 cenários nos dois ambientes. A atualização foi gravada na COM5,
conferida por hash e testada na ESP32 com relógio e hardware substituídos.
Veja [os controles, critérios e limites](duas_velocidades_2026-12-04.md).

Depois, somente as setas foram reduzidas para 30%, preservando símbolos a 100% e modos
analógicos a 60%. Os 41 testes passaram novamente nos dois ambientes; a atualização foi
gravada e relida na COM5, com inicialização normal. Veja [a verificação](setas_30_2026-12-04.md).

## Limites

Na placa anterior houve tentativas de limpeza e gravação pela COM4, sem instalação validada.
A memória apresentou falhas de comunicação; a escrita parou em 2%. Consulte
[o registro das tentativas](gravacao_2026-11-28.md). Não foram confirmados Dabble real,
rádio, fontes, motores ou corrente nesta revisão. Os 37 testes e a implantação relatados
em 22/11 pertenciam à versão anterior e não são evidência física da versão atual.

O motor 3 direto não é simulado como saída do programa: é um circuito externo independente.
O esquema ilustrado não foi aprovado como projeto elétrico. A bateria de 3,6 V precisa de
alimentação regulada adequada, limites dos motores de 9 V não foram identificados e os fios
desenhados não substituem os nomes reais dos bornes, especialmente GND e ENB.
