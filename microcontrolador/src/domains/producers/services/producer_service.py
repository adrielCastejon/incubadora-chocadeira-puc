"""Ciclo do clima do protótipo. gates não é chamado."""

import config
from domains.producers.services.decision import DRY_LAMP, PROD, RESET, initial_state, step
from domains.producers.services.period import day_number, describe

_MODES = {PROD: "producao", DRY_LAMP: "secagem com lampada", RESET: "reinicializacao do ar"}


def _valid(reading):
    return bool(reading and reading.get("valid"))


def _stamp(now):
    s = int(now)
    return "%02d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60)


class ProducerService:
    def __init__(self, actuators, clock, store=None, say=None):
        """say recebe as linhas de log do console. None deixa o ciclo calado."""
        self._out = actuators
        self._clock = clock
        self._store = store
        self._say = say
        self._state = initial_state()
        self._box = None
        self._reset_until = None
        self._reset_at = None
        self._last_turn = 0
        self._last_log = None
        self._prev_out = (False, False, False)
        self._prev_mode = PROD
        self._prev_label = None

    def tick(self, read):
        now = self._clock.poll()
        day = day_number(now)
        band = describe(day)
        self._turn(now, band)
        box = read()
        if _valid(box):
            self._box = box
        if band["control"]:
            if _valid(box):
                self._state = step(self._state, box, band)
            lamp, hum, air = self._outputs(now)
        else:
            self._state = initial_state()
            lamp, hum, air = False, False, False
        self._out.apply(lamp, hum, air)
        self._log(now, day, lamp, hum, air)
        self._report(now, day, band, box, (lamp, hum, air))

    def test_servo(self):
        if self._say:
            self._say("[%s] botao: teste do servo 0 -> 180 -> 0" % _stamp(self._clock.poll()))
        self._out.servo_test()

    # FEAT-PAUSA desativada em teste.
    # def pause(self):
    #     """Tudo desligado e nada gravado na flash: ponto seguro para tirar da tomada."""
    #     self._out.all_off()
    #     self._prev_out = (False, False, False)
    #     if self._say:
    #         self._say("[%s] PAUSADO: reles desligados, pode tirar da tomada" % _stamp(self._clock.poll()))
    #
    # def resume(self):
    #     if self._say:
    #         self._say("[%s] retomado" % _stamp(self._clock.poll()))
    #
    # def keep_time(self):
    #     """Na pausa o dia continua contando; o poll frequente evita o estouro do ticks_ms."""
    #     self._clock.poll()

    def _report(self, now, day, band, box, outs):
        """Uma linha por mudança de período, modo ou relé; depois a leitura do ciclo."""
        say = self._say
        if not say:
            return
        stamp = _stamp(now)
        if band["label"] != self._prev_label:
            say("[%s] periodo: %s (dia %d)" % (stamp, band["label"], day))
            self._prev_label = band["label"]
        mode = self._state["mode"]
        if mode != self._prev_mode:
            say("[%s] modo: %s -> %s" % (stamp, _MODES[self._prev_mode], _MODES[mode]))
            self._prev_mode = mode
        names = ("lampada", "umidade (pastilha + ventoinha)", "ar livre (ventoinhas)")
        for name, before, after in zip(names, self._prev_out, outs):
            if before != after:
                say("[%s] %s %s" % (stamp, name, "LIGA" if after else "DESLIGA"))
        self._prev_out = outs
        if _valid(box):
            reading = "T=%.2fC U=%.1f%%" % (box["temperature"], box["humidity"])
        else:
            reading = "T=-- U=-- leitura invalida"
        say(
            "[%s] D%02d %s | lampada=%d umidade=%d ar=%d"
            % ((stamp, day, reading) + tuple(int(x) for x in outs))
        )

    def _outputs(self, now):
        """As ventoinhas só ligam na reinicialização: AIR_RESET_S, e de novo só depois de AIR_RESET_GAP_S."""
        if self._reset_until is not None and now < self._reset_until:
            return False, False, True
        self._reset_until = None
        if self._state["mode"] == RESET:
            if self._reset_at is None or now - self._reset_at >= config.AIR_RESET_GAP_S:
                self._reset_at = now
                self._reset_until = now + config.AIR_RESET_S
                return False, False, True
            return False, False, False
        return self._state["heat_on"], self._state["hum_on"], False

    def _turn(self, now, band):
        interval = band["turn_s"]
        if not interval or now - self._last_turn < interval:
            return
        self._out.flip_egg()
        self._last_turn = now
        if self._say:
            angle = getattr(self._out, "angle", None)
            self._say("[%s] ovo girado, servo em %s graus" % (_stamp(now), angle))

    def _log(self, now, day, lamp, hum, air):
        if not self._store:
            return
        if self._last_log is not None and now - self._last_log < config.LOG_EVERY_S:
            return
        self._last_log = now
        record = {
            "s": int(now),
            "day": day,
            "t": None,
            "u": None,
            "lamp": int(lamp),
            "hum": int(hum),
            "air": int(air),
            "mode": self._state["mode"],
        }
        if _valid(self._box):
            record["t"] = round(self._box["temperature"], 2)
            record["u"] = round(self._box["humidity"], 2)
        try:
            self._store.add(record)
        except OSError as err:
            print("log", err)
