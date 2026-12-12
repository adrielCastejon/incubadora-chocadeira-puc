"""Abre ou fecha ao cruzar um limite fixo."""

from domains.gates.strategies.base import GateStrategy


class ThresholdStrategy(GateStrategy):
    name = "threshold"

    def decide(self, reading, current):
        raise NotImplementedError
