"""Contrato da política. Não trata erro: GateService faz isso."""


class GateStrategy:
    """Devolve a próxima posição a partir da leitura e da posição atual."""

    name = ""

    def decide(self, reading, current):
        """Retorna a posição desejada, ou None para não opinar."""
        raise NotImplementedError
