"""Um SHT3x. Erro de barramento vira leitura inválida; o aviso sai só na troca de estado."""


class SensorService:
    def __init__(self, driver):
        self._driver = driver
        self._ok = True

    def read(self):
        try:
            reading = self._driver.read()
        except Exception as err:
            reading = {"valid": False, "error": str(err)}
        ok = bool(reading.get("valid"))
        if ok != self._ok:
            print("sht", "voltou" if ok else reading.get("error", "leitura invalida"))
            self._ok = ok
        return reading
