"""Estado do ciclo. O service ainda não grava aqui."""


class CycleRepository:
    def save(self, cycle):
        """Guarda o resumo do último run_once."""
        raise NotImplementedError

    def latest(self):
        """Último ciclo, ou None."""
        raise NotImplementedError
