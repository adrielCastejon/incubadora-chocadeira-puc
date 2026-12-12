#!/usr/bin/env python3
"""Esquemático da incubadora v1. Rodar com: python3 tools/gerar_esquema.py"""

import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "esquematico_rele4_sg90.svg")

W, H = 2040, 1160
Y12, Y5, YRAIL, YCOR, YGND = 82, 118, 178, 352, 1016
X_FGND = 206
X_5 = 792
X_PL, X_PR = 840, 1216
X_SIG, X_5S = 1264, 1316
X_RL, X_RR = 1364, 1728
X_LL, X_LR = 1784, 1996
X_GRAIL = 2018

Y_VCC, Y_RG = 262, 324
Y_IN = (400, 478, 556, 634)
Y_SIGP = 736
Y_3V3, Y_SDA, Y_SCL = 448, 500, 552
Y_LCDW = 668
Y_VDD, Y_A, Y_VO = 712, 772, 832
X_TRUNK, X_LCDL, X_LCDR = 18, 124, 552


def gnd(x, y):
    return (
        f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y+11}" class="wire-gnd"/>'
        f'<line x1="{x-15}" y1="{y+11}" x2="{x+15}" y2="{y+11}" class="wire-gnd"/>'
        f'<line x1="{x-9}" y1="{y+17}" x2="{x+9}" y2="{y+17}" class="wire-gnd"/>'
        f'<line x1="{x-4}" y1="{y+23}" x2="{x+4}" y2="{y+23}" class="wire-gnd"/>'
    )


def cap(x, y, label, label_dy=0):
    y1 = y + 22
    return f'''
  <line x1="{x}" y1="{y}" x2="{x}" y2="{y1}" class="wire"/>
  <line x1="{x-13}" y1="{y1}" x2="{x+13}" y2="{y1}" stroke="#111827" stroke-width="2.6"/>
  <line x1="{x-13}" y1="{y1+7}" x2="{x+13}" y2="{y1+7}" stroke="#111827" stroke-width="2.6"/>
  <line x1="{x}" y1="{y1+7}" x2="{x}" y2="{y1+26}" class="wire"/>
  {gnd(x, y1 + 26)}
  <text x="{x}" y="{y1 + 64 + label_dy}" class="sub" text-anchor="middle">{label}</text>'''


def hop_down(x, y0, y1, obstacles, r=12):
    cmds = [f"M {x} {y0}"]
    for oy in obstacles:
        if y0 < oy < y1:
            cmds.append(f"V {oy - r}")
            cmds.append(f"A {r} {r} 0 0 1 {x} {oy + r}")
    cmds.append(f"V {y1}")
    return " ".join(cmds)


P = []
a = P.append
a(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<rect width="{W}" height="{H}" fill="#ffffff"/>
<style>
  text {{ font-family: "DejaVu Sans Mono", monospace; }}
  .wire {{ fill:none; stroke:#1f2937; stroke-width:2.2; stroke-linecap:round; stroke-linejoin:round; }}
  .wire-12v {{ fill:none; stroke:#dc2626; stroke-width:2.8; stroke-linecap:round; stroke-linejoin:round; }}
  .wire-5v {{ fill:none; stroke:#d97706; stroke-width:2.5; stroke-linecap:round; stroke-linejoin:round; }}
  .wire-3v3 {{ fill:none; stroke:#0284c7; stroke-width:2.3; stroke-linecap:round; stroke-linejoin:round; }}
  .wire-gnd {{ fill:none; stroke:#111827; stroke-width:2.8; stroke-linecap:round; stroke-linejoin:round; }}
  .comp {{ fill:#f8fafc; stroke:#111827; stroke-width:2.2; }}
  .label {{ font-size:13px; fill:#111827; font-weight:700; }}
  .sub {{ font-size:11px; fill:#374151; }}
  .pin {{ font-size:12px; fill:#111827; }}
  .title {{ font-size:16px; fill:#111827; font-weight:700; }}
  .node {{ fill:#111827; }} .node-12v {{ fill:#dc2626; }} .node-5v {{ fill:#d97706; }} .node-3v3 {{ fill:#0284c7; }}
</style>
<text x="24" y="28" class="title">Esquemático: Fonte 12V (5A) + L7805CV + Raspberry Pi Pico + Relé 4 canais + SG90 + SHT3x + LCD 1602</text>
<text x="24" y="48" class="sub">SHT3x colado em cima do ovo. Canal 2 com 2 ventoinhas no mesmo relé. Bobinas do relé no +5V, optoacopladores no 3V3. Contraste do LCD por 1K5 do VO ao GND.</text>
''')

# Fonte, barramento 12V (antes do diodo) e terra da fonte
a(f'''
<rect x="28" y="136" width="162" height="112" class="comp"/>
<text x="42" y="160" class="label">FONTE 12V</text>
<text x="42" y="180" class="sub">ROMAZ-1250</text>
<text x="42" y="198" class="sub">12V DC / 5A</text>
<text x="118" y="{YRAIL+4}" class="pin">+12V</text>
<text x="130" y="234" class="pin">GND</text>
<line x1="190" y1="{YRAIL}" x2="250" y2="{YRAIL}" class="wire-12v"/>
<circle cx="250" cy="{YRAIL}" r="4.5" class="node-12v"/>
<path d="M 250 {YRAIL} V {Y12} H {X_RR} V {Y_VCC}" class="wire-12v"/>
<text x="430" y="74" class="label" fill="#dc2626">Barramento +12V da fonte → COM dos 4 canais (não passa pelo diodo)</text>
<line x1="{X_FGND}" y1="238" x2="{X_FGND}" y2="{YGND}" class="wire-gnd"/>
<circle cx="{X_FGND}" cy="{YGND}" r="4" class="node"/>
''')

# Diodo só na entrada do 7805, capacitores e regulador
a(f'''
<line x1="250" y1="{YRAIL}" x2="292" y2="{YRAIL}" class="wire-12v"/>
<polygon points="292,{YRAIL-12} 292,{YRAIL+12} 320,{YRAIL}" fill="#111827"/>
<line x1="320" y1="{YRAIL-15}" x2="320" y2="{YRAIL+15}" stroke="#111827" stroke-width="2.6"/>
<text x="270" y="{YRAIL-18}" class="label">1N4007</text>
<text x="264" y="{YRAIL+30}" class="sub">opcional</text>
<line x1="320" y1="{YRAIL}" x2="468" y2="{YRAIL}" class="wire-12v"/>
<circle cx="368" cy="{YRAIL}" r="4" class="node"/>
<circle cx="428" cy="{YRAIL}" r="4" class="node"/>
{cap(368, YRAIL, "1000µF/35V")}
{cap(428, YRAIL, "47nF (473)", 14)}
<rect x="468" y="144" width="132" height="70" class="comp"/>
<text x="490" y="166" class="label">L7805CV</text>
<text x="476" y="{YRAIL+4}" class="pin">1:IN</text>
<text x="546" y="{YRAIL+4}" class="pin">3:OUT</text>
<text x="506" y="204" class="pin">2:GND</text>
<line x1="536" y1="214" x2="536" y2="234" class="wire"/>
{gnd(536, 234)}
<text x="468" y="286" class="sub" fill="#b45309">com dissipador</text>
''')

# +5V: Pico, barramento do relé, descida do servo (com salto) e corredor do LCD
a(f'''
<line x1="600" y1="{YRAIL}" x2="{X_5}" y2="{YRAIL}" class="wire-5v"/>
<circle cx="678" cy="{YRAIL}" r="4" class="node-5v"/>
<circle cx="746" cy="{YRAIL}" r="4" class="node-5v"/>
<circle cx="{X_5}" cy="{YRAIL}" r="5" class="node-5v"/>
<text x="628" y="164" class="label" fill="#d97706">+5V regulado</text>
{cap(678, YRAIL, "100µF/25V")}
{cap(746, YRAIL, "47nF (473)", 14)}
<path d="M {X_5} {YRAIL} V {Y5} H {X_RL} V {Y_VCC}" class="wire-5v"/>
<circle cx="{X_5S}" cy="{Y5}" r="4.5" class="node-5v"/>
<path d="{hop_down(X_5S, Y5, 848, Y_IN)} H 1180 V 866" class="wire-5v"/>
<path d="M {X_5} {YRAIL} V {YCOR} H 230 Q {X_FGND} {YCOR-70} 182 {YCOR} H {X_TRUNK} V {Y_VDD}" class="wire-5v"/>
<text x="36" y="{YCOR-8}" class="sub" fill="#d97706">+5V do L7805 para o LCD</text>
''')

# Pico
a(f'''
<line x1="{X_5}" y1="{YRAIL}" x2="{X_PL}" y2="{YRAIL}" class="wire-5v"/>
<rect x="{X_PL}" y="140" width="{X_PR - X_PL}" height="652" class="comp"/>
<text x="{X_PL + 78}" y="162" class="label">Raspberry Pi Pico</text>
<text x="{X_PL + 12}" y="{YRAIL + 4}" class="pin">VSYS (pino 39)</text>
<text x="{X_PL + 12}" y="{Y_3V3 + 4}" class="pin">3V3 (pino 36)</text>
<text x="{X_PL + 12}" y="{Y_SDA + 4}" class="pin">GP6 · I2C1 SDA</text>
<text x="{X_PL + 12}" y="{Y_SCL + 4}" class="pin">GP7 · I2C1 SCL</text>
<text x="{X_PL + 12}" y="{Y_LCDW + 4}" class="pin">GP16..GP21 · LCD</text>
<text x="{X_PL + 12}" y="730" class="pin">GND</text>
<text x="{X_PR - 10}" y="{Y_IN[0] + 4}" class="pin" text-anchor="end">IN1 · GP2 · pino 4</text>
<text x="{X_PR - 10}" y="{Y_IN[1] + 4}" class="pin" text-anchor="end">IN2 · GP3 · pino 5</text>
<text x="{X_PR - 10}" y="{Y_IN[2] + 4}" class="pin" text-anchor="end">IN3 · GP4 · pino 6</text>
<text x="{X_PR - 10}" y="{Y_IN[3] + 4}" class="pin" text-anchor="end">IN4 · GP5 · pino 7</text>
<text x="{X_PR - 10}" y="{Y_SIGP + 4}" class="pin" text-anchor="end">SG90 · GP28 · pino 34</text>
<text x="{X_PR - 10}" y="774" class="sub" text-anchor="end">GP15 sem uso</text>
<path d="M {X_PL + 22} 734 H {X_PL - 34} V {YGND}" class="wire-gnd"/>
<circle cx="{X_PL - 34}" cy="{YGND}" r="4" class="node"/>
''')

# SHT3x
a(f'''
<rect x="246" y="416" width="292" height="164" class="comp"/>
<text x="318" y="440" class="label">Sensor SHT3x</text>
<text x="290" y="458" class="sub">I2C 0x44 · colado em cima do ovo</text>
<text x="526" y="{Y_3V3 + 4}" class="pin" text-anchor="end">VIN</text>
<text x="526" y="{Y_SDA + 4}" class="pin" text-anchor="end">SDA</text>
<text x="526" y="{Y_SCL + 4}" class="pin" text-anchor="end">SCL</text>
<text x="258" y="560" class="pin">GND</text>
<line x1="296" y1="554" x2="296" y2="572" class="wire"/>
{gnd(296, 572)}
<line x1="{X_PL}" y1="{Y_3V3}" x2="538" y2="{Y_3V3}" class="wire-3v3"/>
<line x1="{X_PL}" y1="{Y_SDA}" x2="538" y2="{Y_SDA}" class="wire"/>
<line x1="{X_PL}" y1="{Y_SCL}" x2="538" y2="{Y_SCL}" class="wire"/>
<text x="560" y="{Y_3V3 - 8}" class="sub" fill="#0284c7">3,3V</text>
<circle cx="538" cy="{Y_3V3}" r="3.5" class="node-3v3"/>
''')

# LCD: +5V em VDD e A; 1K5 do VO ao GND
a(f'''
<circle cx="{X_TRUNK}" cy="{Y_VDD}" r="4.5" class="node-5v"/>
<line x1="{X_TRUNK}" y1="{Y_VDD}" x2="{X_TRUNK}" y2="{Y_A}" class="wire-5v"/>
<circle cx="{X_TRUNK}" cy="{Y_A}" r="4" class="node-5v"/>
<line x1="{X_TRUNK}" y1="{Y_VDD}" x2="{X_LCDL}" y2="{Y_VDD}" class="wire-5v"/>
<line x1="{X_TRUNK}" y1="{Y_A}" x2="{X_LCDL}" y2="{Y_A}" class="wire-5v"/>
<path d="M 42 {Y_VO} H 26 V {Y_VO + 14}" class="wire"/>
{gnd(26, Y_VO + 14)}
<rect x="42" y="{Y_VO - 11}" width="70" height="22" class="comp"/>
<text x="77" y="{Y_VO + 5}" class="label" text-anchor="middle">1K5</text>
<line x1="112" y1="{Y_VO}" x2="{X_LCDL}" y2="{Y_VO}" class="wire"/>
<text x="42" y="{Y_VO - 16}" class="sub">VO → GND</text>
<text x="42" y="{Y_A - 8}" class="sub" fill="#d97706">+5V no A*</text>
<rect x="{X_LCDL}" y="668" width="{X_LCDR - X_LCDL}" height="252" class="comp"/>
<text x="{X_LCDL + 14}" y="692" class="label">Display LCD 1602 (modo 4 bits)</text>
<text x="{X_LCDL + 12}" y="{Y_VDD + 4}" class="pin">VDD (5V)</text>
<text x="{X_LCDL + 12}" y="{Y_A + 4}" class="pin">A (backlight +)</text>
<text x="{X_LCDL + 12}" y="{Y_VO + 4}" class="pin">VO (contraste)</text>
<text x="{X_LCDL + 12}" y="900" class="pin">VSS, RW, K → GND</text>
<text x="{X_LCDR - 150}" y="776" class="pin">RS, E, D4..D7</text>
<path d="M {X_PL} {Y_LCDW} H 772 V 772 H {X_LCDR}" class="wire"/>
<text x="600" y="762" class="sub">6 fios · 3,3V</text>
<line x1="310" y1="920" x2="310" y2="{YGND}" class="wire-gnd"/>
<circle cx="310" cy="{YGND}" r="4" class="node"/>
''')

# Relé
a(f'''
<rect x="{X_RL}" y="184" width="{X_RR - X_RL}" height="492" class="comp"/>
<text x="{X_RL + 12}" y="208" class="label">Módulo relé 4 canais · 5V</text>
<text x="{X_RL + 12}" y="226" class="sub">Jumper VCC–JD-VCC removido · IN em nível baixo</text>
<text x="{X_RL + 12}" y="244" class="sub">Carga no NO · NC sem uso · 12V só no COM</text>
<text x="{X_RL + 12}" y="{Y_VCC + 4}" class="pin">JD-VCC +5V (bobinas)</text>
<path d="M {X_RL - 26} {Y_VCC + 32} l -8 -6 v 12 z" fill="#0284c7"/>
<line x1="{X_RL - 26}" y1="{Y_VCC + 32}" x2="{X_RL}" y2="{Y_VCC + 32}" class="wire-3v3"/>
<circle cx="{X_RL}" cy="{Y_VCC + 32}" r="3.5" class="node-3v3"/>
<text x="{X_RL + 12}" y="{Y_VCC + 36}" class="pin">VCC 3V3 (pino 36)</text>
<text x="{X_RL + 12}" y="{Y_RG + 4}" class="pin">GND</text>
<text x="{X_RL + 12}" y="{Y_IN[0] + 4}" class="pin">IN1 lâmpada</text>
<text x="{X_RL + 12}" y="{Y_IN[1] + 4}" class="pin">IN2 ar livre</text>
<text x="{X_RL + 12}" y="{Y_IN[2] + 4}" class="pin">IN3 vent. umidade</text>
<text x="{X_RL + 12}" y="{Y_IN[3] + 4}" class="pin">IN4 pastilha</text>
<text x="{X_RR - 8}" y="{Y_VCC + 4}" class="pin" text-anchor="end">COM +12V</text>
<text x="{X_RR - 8}" y="{Y_IN[0] + 4}" class="pin" text-anchor="end">NO1</text>
<text x="{X_RR - 8}" y="{Y_IN[1] + 4}" class="pin" text-anchor="end">NO2</text>
<text x="{X_RR - 8}" y="{Y_IN[2] + 4}" class="pin" text-anchor="end">NO3</text>
<text x="{X_RR - 8}" y="{Y_IN[3] + 4}" class="pin" text-anchor="end">NO4</text>
<circle cx="{X_RL}" cy="{Y_VCC}" r="4.5" class="node-5v"/>
<circle cx="{X_RR}" cy="{Y_VCC}" r="4.5" class="node-12v"/>
<line x1="{X_RL + 78}" y1="{Y_RG}" x2="1568" y2="{Y_RG}" class="wire"/>
<line x1="1568" y1="{Y_RG}" x2="1568" y2="{YGND}" class="wire-gnd"/>
<circle cx="1568" cy="{YGND}" r="4" class="node"/>
''')
for y in Y_IN:
    a(f'<line x1="{X_PR}" y1="{y}" x2="{X_RL}" y2="{y}" class="wire"/>')

loads = [
    (Y_IN[0], "CH1 · Lâmpada", "12V / 21W · 1,75 A"),
    (Y_IN[1], "CH2 · 2 ventoinhas", "ar livre · 12V"),
    (Y_IN[2], "CH3 · Vent. umidade", "12V"),
    (Y_IN[3], "CH4 · Pastilha", "de umidade · 12V"),
]
for y, title, sub in loads:
    top = y - 22
    a(f'''
<line x1="{X_RR}" y1="{y}" x2="{X_LL}" y2="{y}" class="wire"/>
<rect x="{X_LL}" y="{top}" width="{X_LR - X_LL}" height="44" class="comp"/>
<text x="{X_LL + 8}" y="{top + 18}" class="label">{title}</text>
<text x="{X_LL + 8}" y="{top + 34}" class="sub">{sub}</text>
<line x1="{X_LR}" y1="{y}" x2="{X_GRAIL}" y2="{y}" class="wire-gnd"/>
<circle cx="{X_GRAIL}" cy="{y}" r="3.5" class="node"/>''')

a(f'''
<line x1="{X_GRAIL}" y1="{Y_IN[0]}" x2="{X_GRAIL}" y2="{YGND}" class="wire-gnd"/>
<circle cx="{X_GRAIL}" cy="{YGND}" r="4" class="node"/>
<text x="{X_LL}" y="360" class="sub">polo + no NO · outro polo no GND</text>
''')

# Servo. Sinal desce à esquerda do +5V; +5V entra pela direita.
a(f'''
<path d="M {X_PR} {Y_SIGP} H {X_SIG} V 812 H 1036 V 866" class="wire"/>
<circle cx="1036" cy="866" r="4" class="node"/>
<circle cx="1180" cy="866" r="4.5" class="node-5v"/>
<text x="1148" y="858" class="sub" fill="#d97706">+5V</text>
<rect x="900" y="866" width="328" height="122" class="comp"/>
<text x="978" y="890" class="label">Micro servo SG90</text>
<text x="916" y="916" class="pin">+5V · fio vermelho (L7805)</text>
<text x="916" y="938" class="pin">GND · fio marrom</text>
<text x="916" y="960" class="pin">sinal · fio laranja · pino 34 (GP28)</text>
<text x="916" y="978" class="sub">PWM 50 Hz · nível 3,3V do Pico</text>
<line x1="1064" y1="988" x2="1064" y2="{YGND}" class="wire-gnd"/>
<circle cx="1064" cy="{YGND}" r="4" class="node"/>
''')

a(f'''
<path d="M {X_FGND} {YGND} H {X_GRAIL}" class="wire-gnd"/>
{gnd(1160, YGND)}
<rect x="20" y="1064" width="2000" height="82" fill="#f8fafc" stroke="#e5e7eb"/>
<text x="32" y="1084" class="sub">Laranja = +5V do L7805 (VSYS, VDD, pino A, JD-VCC do relé e SG90). Vermelho = +12V. Azul = 3V3 do Pico (SHT3x e VCC dos optoacopladores do relé). Preto = sinal e terra comum. As 2 ventoinhas do CH2 ficam em paralelo no NO2.</text>
<text x="32" y="1102" class="sub">LCD: 1K5 (1,3 a 1,9 kΩ) do VO ao GND. Blocos cheios = escuro demais: suba para 2K2 ou 3K3. *A direto no 5V só se o LCD tiver resistor "101" atrás, perto de A e K; senão 100 Ω em série com A.</text>
<text x="32" y="1120" class="sub">Relé: sem o jumper, o nível alto de 3,3V do Pico desliga o optoacoplador de vez e o pino nunca vê 5V. O L7805 esquenta com 4 bobinas e o servo: precisa do dissipador.</text>
<text x="32" y="1138" class="sub">Pinos padrão do firmware (mudam no .env): lâmpada GP2, 2 ventoinhas GP3, ventoinha de umidade GP4, pastilha GP5, servo GP28, I2C GP6/GP7, LCD GP16–GP21.</text>
</svg>
''')

svg = "\n".join(P)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(svg)
print(OUT)
