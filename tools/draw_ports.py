"""Desenho logico das ligacoes, conferido com firmware/config.py."""
from pathlib import Path
import ast
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "imagens"
OUT.mkdir(parents=True, exist_ok=True)
SCALE = 2
W, H = 1800, 1670
im = Image.new("RGB", (W*SCALE, H*SCALE), "#f1f5f9")
d = ImageDraw.Draw(im)
NAVY, MUTED, RED = "#142b43", "#4b6075", "#ce3434"

def font(size, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf", size*SCALE)

def text(x, y, value, size=32, fill=NAVY, bold=False, anchor=None):
    d.text((x*SCALE, y*SCALE), value, font=font(size, bold), fill=fill, anchor=anchor)

def rect(box, fill, outline=None, radius=18, width=2):
    d.rounded_rectangle(tuple(int(v*SCALE) for v in box), radius=radius*SCALE, fill=fill, outline=outline, width=width*SCALE)

def line(points, fill, width=5):
    d.line([(int(x*SCALE), int(y*SCALE)) for x,y in points], fill=fill, width=width*SCALE, joint="curve")

def dot(x,y,color,r=7):
    d.ellipse(((x-r)*SCALE,(y-r)*SCALE,(x+r)*SCALE,(y+r)*SCALE),fill=color)

def motor(x, y, label):
    rect((x,y,x+210,y+100), "#f7c83e", "#c5941b", 18)
    rect((x+163,y+12,x+227,y+88), "#64748b", radius=9)
    line([(x+227,y+50),(x+250,y+50)], "#334155", 12)
    text(x+105,y+119,label,29,bold=True,anchor="mt")

config = {}
for node in ast.parse((ROOT / "firmware/config.py").read_text(encoding="utf-8")).body:
    if isinstance(node,ast.Assign) and isinstance(node.value,ast.Constant):
        for target in node.targets:
            if isinstance(target,ast.Name): config[target.id] = node.value.value

rect((0,0,W,164),NAVY,radius=0)
rect((0,156,W,165),"#f59e0b",radius=0)
text(65,28,"Portas do robô · ESP32 + L298N",55,"white",True)
text(67,98,"Dabble via Bluetooth BLE  •  dispositivo: RoboESP32",31,"#dbeafe")
text(65,187,"Ligue pelos nomes impressos na placa. Os blocos abaixo não indicam a posição física dos pinos.",28)

# Logical control connectors: no invented physical pin ordering.
rect((65,258,500,975),"white","#a7b8c8")
rect((65,258,500,338),NAVY,radius=16)
text(282,275,"ESP32",44,"white",True,anchor="mt")
rect((1040,258,1405,975),"white","#d8a7a7")
rect((1040,258,1405,338),RED,radius=16)
text(1222,275,"L298N",44,"white",True,anchor="mt")

rows = [("ENA",385,"#a16b00"),("IN1",463,"#15803d"),("IN2",541,"#2563eb"),
        ("IN3",619,"#7c3aed"),("IN4",697,"#ea580c"),("ENB",775,"#0891b2")]
for name,y,color in rows:
    text(465,y,"GPIO "+str(config[name]),39,bold=True,anchor="rm")
    line([(500,y),(1040,y)],color,7)
    dot(500,y,color); dot(1040,y,color)
    text(1066,y,name,37,bold=True,anchor="lm")
    if name in ("ENA","ENB"):
        text(775,y-18,"velocidade / PWM",26,color,anchor="mb")

y=883
text(465,y,"GND",39,bold=True,anchor="rm")
line([(500,y),(1040,y)],"#17212b",7)
dot(500,y,"#17212b"); dot(1040,y,"#17212b")
text(1066,y,"GND",37,bold=True,anchor="lm")
text(770,y+20,"terra comum",28,MUTED,anchor="mt")
text(282,938,"Alimentação pela USB",28,MUTED,anchor="mt")

# Motor output pairs remain distinct from the logic inputs.
for out,y in [("OUT1",410),("OUT2",470),("OUT3",650),("OUT4",710)]:
    text(1380,y,out,29,bold=True,anchor="rm")
    line([(1405,y),(1465,y),(1465,y+(15 if out in ('OUT1','OUT3') else -15)),(1510,y+(15 if out in ('OUT1','OUT3') else -15))],"#2563eb",5)
motor(1510,396,"Roda esquerda")
motor(1510,636,"Roda direita")
text(1580,846,"OUT1 + OUT2",27,bold=True,anchor="mt")
text(1580,885,"OUT3 + OUT4",27,bold=True,anchor="mt")
text(1580,929,"Fios dos motores",25,MUTED,anchor="mt")

# Power instructions shown separately so a nominal cell is never drawn on GPIO/VIN.
rect((65,1010,860,1238),"#e9f2ff","#91b5e8")
text(92,1030,"ALIMENTAÇÃO DO ESP32",32,bold=True)
text(92,1080,"USB com 5 V regulados.",33,bold=True)
text(92,1126,"Bateria de 3,6 V exige módulo conversor",28)
text(92,1165,"adequado; não ligue a célula direto à placa.",28)
rect((895,1010,1735,1238),"#fff2e3","#deb781")
text(923,1030,"ALIMENTAÇÃO DA PONTE H",32,bold=True)
text(923,1080,"Positivo → VS / +12V   |   negativo → GND",29,bold=True)
text(923,1126,"9 V só se os motores forem compatíveis.",28)
text(923,1165,"Nunca aplique 9 V no borne 5V da L298N.",28)

# Isolated third motor circuit; open physical switch, two supply wires.
rect((65,1272,1735,1540),"white","#bac7d2")
text(93,1291,"MOTOR 3 · circuito independente",34,bold=True)
rect((110,1362,450,1476),"#e2e8f0",radius=12)
text(280,1380,"Fonte compatível",28,bold=True,anchor="mt")
text(280,1424,"com o motor",28,anchor="mt")
text(461,1379,"+",32,RED,True,anchor="lm")
text(461,1451,"−",32,bold=True,anchor="lm")
line([(500,1378),(680,1378)],RED,5)
dot(680,1378,RED,6); dot(790,1378,RED,6)
line([(680,1378),(770,1342)],RED,6)
line([(790,1378),(1015,1378)],RED,5)
text(735,1403,"Chave física",27,bold=True,anchor="mt")
motor(1015,1352,"Motor 3")
line([(1015,1428),(960,1428),(960,1488),(500,1488),(500,1450)],"#17212b",5)
text(1310,1380,"Sem GPIO",31,bold=True)
text(1310,1425,"Sem controle pelo app",27)
text(1310,1465,"Select não para este motor.",25,RED)

text(65,1570,"Retire os jumpers ENA e ENB para usar PWM. O jumper 5V-EN é diferente.",29,bold=True)
text(65,1613,"Confira o regulador 5V-EN da sua ponte. GND comum vai ao borne GND, nunca ao ENB.",27,MUTED)

im.resize((W,H),Image.Resampling.LANCZOS).save(OUT / "Portas_ESP32_L298N.png")
print(OUT / "Portas_ESP32_L298N.png")
