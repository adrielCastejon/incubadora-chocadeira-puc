"""2 ventoinhas do canal 2. Só reiniciam o ar, quando temperatura e umidade passam do máximo juntas.

O ar de fora é sempre mais frio e menos úmido que o da caixa.
"""


class FreeAirStrategy:
    name = "free_air"

    def needs_reset(self, box, band):
        return box["temperature"] > band["t_hi"] and box["humidity"] > band["h_hi"]
