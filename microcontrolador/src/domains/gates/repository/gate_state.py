"""Estado em memória. É a posição que se mantém quando a decisão falha."""


class GateStateRepository:
    """Uma posição por gate_id. None significa que ainda não houve comando."""

    def __init__(self):
        self._positions = {}

    def get(self, gate_id):
        """Posição atual, ou None se a comporta nunca foi acionada."""
        return self._positions.get(gate_id)

    def set(self, gate_id, position):
        """Grava a posição depois que o atuador aceitou o movimento."""
        self._positions[gate_id] = position
