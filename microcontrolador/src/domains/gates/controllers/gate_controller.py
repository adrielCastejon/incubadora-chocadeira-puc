"""Acionamento físico da comporta."""


class GateController:
    """Recebe a posição já decidida e move o hardware."""

    def move(self, gate_id, position):
        """Leva a comporta gate_id até position."""
        raise NotImplementedError
