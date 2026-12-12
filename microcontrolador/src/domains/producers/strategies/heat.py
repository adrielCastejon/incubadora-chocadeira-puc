"""Lâmpada. Liga para subir a temperatura do nascedouro."""

from domains.producers.strategies.base import hyster


class HeatStrategy:
    name = "heat"

    def on_off(self, currently, box, band):
        if not box or not box.get("valid"):
            return currently
        return hyster(currently, box["temperature"], band["t_lo"], band["t_hi"])
