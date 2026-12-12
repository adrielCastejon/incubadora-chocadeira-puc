"""Roda o ProducerService contra um modelo térmico grosseiro de 2 nós (ar e ovo).

O SHT3x fica colado em cima do ovo, então a simulação lê a temperatura do nó do ovo.
Parâmetros estimados: lâmpada de 21 W, perda calibrada pelos ~55 °C que a lâmpada
sozinha atingiu numa caixa pequena, 2 ventoinhas trocando o ar de uma caixa de ~25 L.
Serve para ver o comportamento do controle, não para prever números exatos.

Rodar com: python3 tests/sim_clima.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from domains.producers.services.period import DAY_S, describe
from domains.producers.services.producer_service import ProducerService


def sat(t):
    return 5.018 + 0.32321 * t + 0.0081847 * t * t + 0.00031243 * t ** 3


class Box:
    C_AIR, C_EGG = 30.0, 600.0
    G_AE, G_LEAK, G_FAN = 1.5, 0.6, 36.0
    P_LAMP = 21.0
    TAU_W_LEAK, TAU_W_FAN = 1200.0, 0.9
    HUMIDIFIER = 0.1

    def __init__(self, t_out, rh_out):
        self.t_out = t_out
        self.w_out = rh_out / 100 * sat(t_out)
        self.ta = self.te = t_out
        self.w = self.w_out
        self.lamp = self.hum = self.air = False

    def tick(self):
        p = self.P_LAMP if self.lamp else 0.0
        g_out = self.G_LEAK + (self.G_FAN if self.air else 0.0)
        self.ta += (p - (self.ta - self.te) * self.G_AE - (self.ta - self.t_out) * g_out) / self.C_AIR
        self.te += (self.ta - self.te) * self.G_AE / self.C_EGG
        rate = 1 / self.TAU_W_LEAK + (1 / self.TAU_W_FAN if self.air else 0.0)
        self.w += (self.w_out - self.w) * rate + (self.HUMIDIFIER if self.hum else 0.0)
        self.w = min(self.w, sat(self.ta))

    def reading(self):
        """O sensor está no ovo: temperatura do ovo, umidade do ar perto dele."""
        return {"valid": True, "temperature": round(self.te, 2),
                "humidity": round(min(100.0, 100 * self.w / sat(self.te)), 2)}


class Out:
    def __init__(self, box):
        self.box = box
        self.switches = 0
        self.resets = 0

    def apply(self, lamp, hum, air):
        if lamp != self.box.lamp:
            self.switches += 1
        if air and not self.box.air:
            self.resets += 1
        self.box.lamp, self.box.hum, self.box.air = lamp, hum, air

    def flip_egg(self):
        pass


class Clock:
    def __init__(self, start):
        self.elapsed_s = start

    def poll(self):
        return int(self.elapsed_s)


def run(name, t_out, rh_out, day=1, hours=12, warm_h=3):
    box = Box(t_out, rh_out)
    out = Out(box)
    start = (day - 1) * DAY_S
    clock = Clock(start)
    svc = ProducerService(out, clock)
    band = describe(day)
    eggs, rhs = [], []
    base = None
    while clock.elapsed_s - start < (warm_h + hours) * 3600:
        svc.tick(box.reading)
        for _ in range(5):
            box.tick()
            clock.elapsed_s += 1
            if clock.elapsed_s - start >= warm_h * 3600:
                if base is None:
                    base = (out.switches, out.resets)
                r = box.reading()
                eggs.append(r["temperature"])
                rhs.append(r["humidity"])
    in_t = sum(1 for v in eggs if band["t_lo"] - 0.05 <= v <= band["t_hi"] + 0.05) / len(eggs)
    in_h = sum(1 for v in rhs if band["h_lo"] - 1 <= v <= band["h_hi"] + 1) / len(rhs)
    print(
        "%-28s ovo %.2f..%.2f (%3.0f%% na faixa) | UR %2.0f..%2.0f%% (%3.0f%% na faixa) | "
        "lâmpada %4d trocas | reinicializações %d em %d h"
        % (name, min(eggs), max(eggs), in_t * 100, min(rhs), max(rhs), in_h * 100,
           out.switches - base[0], out.resets - base[1], hours)
    )


if __name__ == "__main__":
    print("12 h depois de 3 h de aquecimento. Faixa de temperatura ±0,05 °C, umidade ±1%.\n")
    run("dia 1, sala 25 °C 60%", 25, 60)
    run("dia 1, sala 30 °C 45%", 30, 45)
    run("dia 19, sala 25 °C 60%", 25, 60, day=19)
