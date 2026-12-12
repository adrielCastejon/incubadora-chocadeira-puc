"""Decide a posição. Dado inválido ou falha da estratégia não move nada."""

from domains.gates.controllers.gate_controller import GateController
from domains.gates.repository.gate_state import GateStateRepository
from domains.gates.strategies.registry import STRATEGIES


class GateService:
    """Aplica a política e grava a posição só depois de um alvo novo."""

    def __init__(self, states=None, actuator=None):
        self._states = states or GateStateRepository()
        self._actuator = actuator or GateController()

    def apply(self, gate_id, strategy_name, reading):
        """Aciona se o alvo diferir da posição atual. Senão, mantém."""
        current = self._states.get(gate_id)
        target = self._target(strategy_name, reading, current)
        if target == current:
            return current
        self._actuator.move(gate_id, target)
        self._states.set(gate_id, target)
        return target

    def _target(self, strategy_name, reading, current):
        if not reading or not reading.get("valid"):
            return current
        strategy = STRATEGIES.get(strategy_name)
        if strategy is None:
            return current
        try:
            target = strategy.decide(reading, current)
        except Exception:
            return current
        if target is None:
            return current
        return target
