"""Guia de portas e operação para o esquema de 28/11/2026."""
from pathlib import Path
import ast
from html import escape
from reportlab.platypus import SimpleDocTemplate,Paragraph,Table,TableStyle,Spacer,PageBreak
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

root=Path(__file__).resolve().parent.parent
cfg={}
for n in ast.parse((root/'firmware/config.py').read_text(encoding='utf-8')).body:
    if isinstance(n,ast.Assign):
        for target in n.targets:
            if isinstance(target,ast.Name):cfg[target.id]=ast.literal_eval(n.value)
pdfmetrics.registerFont(TTFont('GuideArial','C:/Windows/Fonts/arial.ttf'))
pdfmetrics.registerFont(TTFont('GuideBold','C:/Windows/Fonts/arialbd.ttf'))
pdfmetrics.registerFontFamily('GuideArial',normal='GuideArial',bold='GuideBold')
styles={
 'title':ParagraphStyle('title',fontName='GuideBold',fontSize=23,leading=28,spaceAfter=12),
 'h':ParagraphStyle('h',fontName='GuideBold',fontSize=13,leading=17,spaceBefore=10,spaceAfter=7),
 'p':ParagraphStyle('p',fontName='GuideArial',fontSize=10,leading=13.7,spaceAfter=8),
 'small':ParagraphStyle('small',fontName='GuideArial',fontSize=8.5,leading=11.5,spaceAfter=7),
 'cell':ParagraphStyle('cell',fontName='GuideArial',fontSize=9.5,leading=12.5),
 'head':ParagraphStyle('head',fontName='GuideBold',fontSize=9.5,leading=12.5,textColor=colors.white),
}
story=[]
def p(text,style='p'):story.append(Paragraph(text,styles[style]))
def table(headers,rows,widths):
    data=[[Paragraph(escape(str(x)),styles['head']) for x in headers]]
    data += [[Paragraph(escape(str(x)),styles['cell']) for x in row] for row in rows]
    t=Table(data,colWidths=widths,repeatRows=1,hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#27364A')),
      ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white,colors.HexColor('#F1F4F7')]),
      ('GRID',(0,0),(-1,-1),.5,colors.HexColor('#D9D9D9')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),
      ('LEFTPADDING',(0,0),(-1,-1),9),('RIGHTPADDING',(0,0),(-1,-1),9),
      ('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    story.extend([t,Spacer(1,8)])

p('Portas do robô ESP32','title')
p('Revisão de 28 de novembro de 2026 para controle pelo Dabble','small')
p('Esta versão controla <b>duas rodas na L298N</b>. O motor 3 fica ligado diretamente à sua '
  'fonte independente, sem porta no ESP32 e sem comando pelo aplicativo.')
p('<b>Select e perda de Bluetooth não param o motor 3.</b> Use uma chave física apropriada '
  'para interromper esse circuito. Triângulo não tem mais função de acionamento.')
p('Ligações de controle','h')
table(['ESP32','L298N','Função'],[
 (f'GPIO {cfg["ENA"]}','ENA','PWM da roda esquerda'),
 (f'GPIO {cfg["IN1"]}','IN1','Sentido da roda esquerda'),
 (f'GPIO {cfg["IN2"]}','IN2','Sentido da roda esquerda'),
 (f'GPIO {cfg["IN3"]}','IN3','Sentido da roda direita'),
 (f'GPIO {cfg["IN4"]}','IN4','Sentido da roda direita'),
 (f'GPIO {cfg["ENB"]}','ENB','PWM da roda direita'),
 ('GND','Borne GND','Referência comum do ESP32 e da ponte'),
],[96,95,316])
p('Use a numeração GPIO impressa na placa. A imagem não define os bornes com confiabilidade: '
  'a linha preta termina junto a ENB. <b>GND vai ao borne GND, nunca ao ENB.</b> '
  'Retire os jumpers ENA e ENB para usar PWM; o jumper 5V-EN do regulador é diferente.')
p('Ligações dos motores','h')
table(['Motor','Conexão'],[
 ('Roda esquerda ou roda 1','OUT1 e OUT2 da L298N'),
 ('Roda direita ou roda 2','OUT3 e OUT4 da L298N'),
 ('Motor 3','Fonte própria e chave física. Nenhum GPIO do ESP32.'),
],[178,329])
p('Controles no aplicativo','h')
p('Conecte por BLE ao <b>RoboESP32</b>, abra Gamepad Digital e solte os controles para armar. '
  'Setas a 60%: cima avança, baixo dá ré, esquerda e direita giram no eixo. '
  'Símbolos a 100%: Triângulo avança, X dá ré, Quadrado gira à esquerda e Círculo à direita. '
  'Combinações adjacentes fazem curvas. Joystick e acelerômetro permanecem limitados a 60%.')
p('Soltar os controles de movimento para as rodas. Select para as rodas e exige neutro '
  'para rearmar; Start não aciona motores. Se ambos os grupos forem pressionados, '
  'as setas de 60% têm prioridade. Percentuais do PWM; frequência de 1.000 Hz e '
  'intervalo de reversão de 30 ms.','small')

story.append(PageBreak())
p('Alimentação e instalação','title')
p('Correções necessárias no esquema','h')
p('<b>ESP32:</b> use USB de 5 V. Para a bateria nominal de 3,6 V, use módulo de alimentação '
  'adequado com saída USB regulada de 5 V. Não ligue a célula diretamente em 3V3, 5V ou VIN. '
  'Uma célula recarregável de 3,6/3,7 V pode atingir 4,2 V carregada; o módulo ESP32 trabalha '
  'normalmente em 3,3 V e seu limite depende da especificação do fabricante.')
p('<b>L298N e rodas:</b> positivo da fonte compatível com os motores no borne VS, muitas vezes '
  'marcado 12V; negativo no borne GND. Não aplique 9 V no borne 5V da lógica. Confira o regulador '
  'e o jumper 5V-EN do módulo. Una o negativo dessa fonte ao GND do ESP32.')
p('<b>Motor 3:</b> fonte independente, chave física e motor no próprio circuito. Não conecte '
  'ao ESP32; o negativo desse ramo isolado também não precisa compartilhar o GND do controle. '
  'O motor gira enquanto esse circuito estiver fechado. Para sentido anti-horário, confira '
  'pelo lado do eixo e ajuste a polaridade com a alimentação desligada.')
p('Confirme tensão nominal e corrente de partida dos três motores. A aparência amarela não '
  'comprova que aceitam 9 V; baterias retangulares podem não fornecer a corrente necessária. '
  'O PWM de 60% não garante proteção de um motor incompatível. Use bateria protegida e '
  'carregador apropriado. Faça a montagem desligada e peça ajuda de um adulto com experiência '
  'para conferir polaridade e alimentação.','small')
p('Como salvar esta versão','h')
p('1. Desligue todas as fontes dos motores e conecte somente o USB do ESP32 ao PC.<br/>'
  '2. No Thonny, selecione MicroPython ESP32 e a porta da placa.<br/>'
  '3. Copie os sete arquivos de firmware/ para a raiz do ESP32, com main.py por último.<br/>'
  '4. Reinicie. No Dabble, conecte RoboESP32 e abra Gamepad.')
p('Se a versão antiga reiniciar durante manutenção, desative temporariamente ENABLE_WATCHDOG '
  'em config.py e reinicie; restaure True ao terminar. Para inverter uma roda que anda ao '
  'contrário, ajuste INVERT_LEFT ou INVERT_RIGHT e reinicie.','small')
p('Proteções e resultado dos testes','h')
p('O comando permanece ativo até chegar a liberação do botão ou uma condição de parada. '
  'Desconexão, overflow e Select param as rodas; é necessário neutro para rearmar. '
  'COMMAND_TIMEOUT_MS=0 permite segurar sem pacotes repetidos. Se o aplicativo travar '
  'mantendo a conexão, o último estado pode persistir; mantenha uma chave física acessível. '
  'O watchdog cobre travamento do loop, não eventos perdidos do celular.')
p('<b>41 de 41 cenários passaram no Python e no MicroPython 1.27.0 WebAssembly.</b> '
  'A correção foi instalada na nova ESP32 com MicroPython 1.29.0 e passou no teste nativo '
  'com relógio e hardware substituídos. Rádio, aplicativo e motores reais ainda precisam '
  'de conferência física.','small')
p('Referências oficiais','h')
p('<link href="https://docs.espressif.com/projects/esp-dev-kits/en/latest/esp32/esp32-devkitc/user_guide.html">Alimentação DevKitC da Espressif</link> · '
  '<link href="https://documentation.espressif.com/esp32-wroom-32d_esp32-wroom-32u_datasheet_en.html">Limites do módulo ESP32</link> · '
  '<link href="https://www.st.com/resource/en/datasheet/l298.pdf">L298 da ST</link> · '
  '<link href="https://github.com/STEMpedia/DabbleESP32">DabbleESP32</link>','small')

def footer(c,doc):
    c.saveState();c.setFillColor(colors.HexColor('#444444'));c.setFont('GuideArial',8)
    c.drawString(44,26,'Robô ESP32 com Dabble - duas rodas controladas')
    c.drawRightString(A4[0]-44,26,str(doc.page));c.restoreState()
out=root/'output/pdf/Portas_e_ligacoes_ESP32_Dabble.pdf'
out.parent.mkdir(parents=True,exist_ok=True)
SimpleDocTemplate(str(out),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=40,bottomMargin=44,
 title='Portas e ligações do robô ESP32 com Dabble',author='Projeto Robo').build(story,onFirstPage=footer,onLaterPages=footer)
print(out)
