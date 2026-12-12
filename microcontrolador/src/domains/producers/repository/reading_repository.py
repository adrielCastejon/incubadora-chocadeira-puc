"""Guarda a última leitura válida. O service ainda não grava aqui."""


class ReadingRepository:
    def save(self, reading):
        """Substitui a leitura anterior deste sensor_id."""
        raise NotImplementedError

    def latest(self, sensor_id):
        """Última leitura válida, ou None."""
        raise NotImplementedError
