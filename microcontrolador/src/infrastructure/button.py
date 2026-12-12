"""Botão entre o GPIO e o GND, com pull-up interno. Sem resistor externo."""

import time


class Button:
    """pressed() é True uma vez por toque. Precisa ser chamado a cada poucos ms."""

    def __init__(self, gp, debounce_ms=50):
        import machine
        self._pin = machine.Pin(gp, machine.Pin.IN, machine.Pin.PULL_UP)
        self._debounce = debounce_ms
        self._stable = self._pin.value()
        self._raw = self._stable
        self._since = time.ticks_ms()

    def pressed(self):
        raw = self._pin.value()
        now = time.ticks_ms()
        if raw != self._raw:
            self._raw = raw
            self._since = now
            return False
        if raw != self._stable and time.ticks_diff(now, self._since) >= self._debounce:
            self._stable = raw
            return raw == 0
        return False


def wait(ms, button):
    """Dorme até ms, olhando o botão a cada 10 ms. True se houve um toque."""
    start = time.ticks_ms()
    while time.ticks_diff(time.ticks_ms(), start) < ms:
        if button and button.pressed():
            return True
        time.sleep_ms(10)
    return False
