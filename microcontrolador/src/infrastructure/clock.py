"""Segundos desde a ligação. Soma pedaços curtos para o ticks_ms não estourar."""


class Clock:
    def __init__(self, ticks, diff):
        self._ticks = ticks
        self._diff = diff
        self._last = ticks()
        self._acc_ms = 0
        self.elapsed_s = 0

    def poll(self):
        """Avança elapsed_s e devolve o total em segundos."""
        now = self._ticks()
        self._acc_ms += self._diff(now, self._last)
        self._last = now
        while self._acc_ms >= 1000:
            self._acc_ms -= 1000
            self.elapsed_s += 1
        return self.elapsed_s


def make_clock():
    """Relógio do firmware. No host, um contador manual para teste."""
    import time
    if hasattr(time, "ticks_ms"):
        return Clock(time.ticks_ms, time.ticks_diff)
    box = [0]
    return Clock(lambda: box[0], lambda now, last: now - last)
