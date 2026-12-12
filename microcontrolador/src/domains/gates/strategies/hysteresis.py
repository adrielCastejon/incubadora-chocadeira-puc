"""Usa duas faixas para não oscilar a comporta em torno do limite."""

from domains.gates.strategies.base import GateStrategy


class HysteresisStrategy(GateStrategy):
    name = "hysteresis"

    def decide(self, reading, current):
        raise NotImplementedError
