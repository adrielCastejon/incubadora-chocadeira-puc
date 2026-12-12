"""Pastilha e ventoinha da janela, como um único atuador."""

from domains.producers.strategies.base import hyster


class HumidityStrategy:
    name = "humidity"

    def on_off(self, currently, box, band):
        if not box or not box.get("valid"):
            return currently
        return hyster(currently, box["humidity"], band["h_lo"], band["h_hi"])
