"""Escolhe lâmpada, umidade ou reinicialização do ar. Leitura inválida não muda o estado."""

from domains.producers.strategies.base import hyster
from domains.producers.strategies.registry import STRATEGIES

PROD = "prod"
DRY_LAMP = "dry_lamp"
RESET = "reset"


def initial_state():
    return {"heat_on": False, "hum_on": False, "mode": PROD}


def step(state, box, band):
    """RESET só pede a reinicialização; o service decide se já pode ligar as ventoinhas."""
    if not box or not box.get("valid") or not band:
        return dict(state)
    t = box["temperature"]
    h = box["humidity"]

    if STRATEGIES["free_air"].needs_reset(box, band):
        return _out(False, False, RESET)

    if h > band["h_hi"]:
        # A lâmpada seca enquanto não passa do máximo e só religa no meio da faixa.
        t_mid = (band["t_lo"] + band["t_hi"]) / 2
        return _out(hyster(state["heat_on"], t, t_mid, band["t_hi"]), False, DRY_LAMP)

    return _out(
        STRATEGIES["heat"].on_off(state["heat_on"], box, band),
        STRATEGIES["humidity"].on_off(state["hum_on"], box, band),
        PROD,
    )


def _out(heat_on, hum_on, mode):
    return {"heat_on": bool(heat_on), "hum_on": bool(hum_on), "mode": mode}
