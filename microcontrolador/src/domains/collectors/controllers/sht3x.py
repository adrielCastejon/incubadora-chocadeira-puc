"""SHT3x no I2C, colado em cima do ovo, entre o ovo e a lâmpada."""


def crc8(data):
    """CRC-8 do SHT3x, polinômio 0x31."""
    crc = 0xFF
    for byte in data:
        crc ^= byte
        for _ in range(8):
            if crc & 0x80:
                crc = ((crc << 1) ^ 0x31) & 0xFF
            else:
                crc = (crc << 1) & 0xFF
    return crc


def parse_sht(data):
    """Temperatura em °C e umidade em %. CRC ruim devolve valid False."""
    if not data or len(data) != 6:
        return {"valid": False}
    if crc8(data[0:2]) != data[2] or crc8(data[3:5]) != data[5]:
        return {"valid": False}
    raw_t = (data[0] << 8) | data[1]
    raw_h = (data[3] << 8) | data[4]
    return {
        "valid": True,
        "temperature": -45 + 175 * (raw_t / 65535),
        "humidity": 100 * (raw_h / 65535),
    }


def make_bus():
    """SoftI2C aceita qualquer par de GPIO."""
    import machine
    import config
    return machine.SoftI2C(
        scl=machine.Pin(config.GPIO_I2C_SCL),
        sda=machine.Pin(config.GPIO_I2C_SDA),
        freq=100000,
    )


class Sht3x:
    """Disparo único de alta repetibilidade, comando 0x2C06."""

    def __init__(self, i2c, addr):
        self._i2c = i2c
        self._addr = addr

    def read(self):
        import time
        self._i2c.writeto(self._addr, b"\x2c\x06")
        time.sleep_ms(20)
        return parse_sht(self._i2c.readfrom(self._addr, 6))
