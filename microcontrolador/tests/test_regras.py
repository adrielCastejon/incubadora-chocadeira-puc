"""Regras do clima no computador. Rodar com: python3 -m unittest discover -s tests"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from domains.producers.services.decision import DRY_LAMP, PROD, RESET, initial_state, step
from domains.producers.services.period import DAY_S, day_number, describe
from domains.producers.services.producer_service import ProducerService
from infrastructure.storage.jsonl_store import JsonlStore

CHOC = describe(5)
ECLO = describe(20)


def egg(t, h):
    return {"valid": True, "temperature": t, "humidity": h}


BAD = {"valid": False}


def run(box, band=CHOC, state=None):
    return step(state or initial_state(), box, band)


def outputs(state):
    return state["heat_on"], state["hum_on"]


class Periodos(unittest.TestCase):
    def test_dias(self):
        self.assertEqual(day_number(0), 1)
        self.assertEqual(day_number(18 * DAY_S - 1), 18)
        self.assertEqual(day_number(18 * DAY_S), 19)
        self.assertEqual(day_number(21 * DAY_S), 22)

    def test_faixas(self):
        self.assertEqual((CHOC["t_lo"], CHOC["t_hi"], CHOC["h_lo"], CHOC["h_hi"]), (37.5, 37.7, 45.0, 65.0))
        self.assertEqual((ECLO["t_lo"], ECLO["t_hi"], ECLO["h_lo"], ECLO["h_hi"]), (37.0, 37.5, 65.0, 75.0))
        self.assertFalse(describe(22)["control"])

    def test_giro(self):
        self.assertEqual(describe(18)["turn_s"], 3600)
        self.assertEqual(describe(19)["turn_s"], 10800)
        self.assertIsNone(describe(22)["turn_s"])


class Decisao(unittest.TestCase):
    def test_frio_e_seco_liga_lampada_e_umidade(self):
        self.assertEqual(outputs(run(egg(36.0, 40))), (True, True))

    def test_histerese(self):
        state = run(egg(37.0, 40))
        state = run(egg(37.6, 50), state=state)
        self.assertEqual(outputs(state), (True, True))
        state = run(egg(37.75, 64), state=state)
        self.assertEqual(outputs(state), (False, True))
        state = run(egg(37.6, 66), state=state)
        self.assertEqual(state["mode"], DRY_LAMP)

    def test_umido_com_temperatura_abaixo_do_maximo_seca_com_lampada(self):
        state = run(egg(37.55, 70))
        self.assertEqual(state["mode"], DRY_LAMP)
        self.assertEqual(outputs(state), (True, False))

    def test_secagem_so_religa_a_lampada_no_meio_da_faixa(self):
        state = run(egg(37.55, 70))
        state = run(egg(37.69, 70), state=state)
        self.assertTrue(state["heat_on"])
        state = run(egg(37.72, 70), state=state)
        self.assertEqual(state["mode"], RESET)
        seen = []
        for t in (37.68, 37.65, 37.61, 37.59):
            state = run(egg(t, 70), state=state)
            seen.append(state["heat_on"])
        self.assertEqual(seen, [False, False, False, True])

    def test_quente_e_umido_pede_reinicializacao(self):
        state = run(egg(37.8, 70))
        self.assertEqual(state["mode"], RESET)
        self.assertEqual(outputs(state), (False, False))

    def test_so_quente_nao_reinicia(self):
        state = run(egg(38.5, 50))
        self.assertEqual(state["mode"], PROD)
        self.assertEqual(outputs(state), (False, False))

    def test_leitura_invalida_mantem_estado(self):
        state = run(egg(36.0, 40))
        self.assertEqual(outputs(run(BAD, state=state)), (True, True))


class Arquivos(unittest.TestCase):
    def test_buffer_limita_tamanho(self):
        path = tempfile.mktemp()
        store = JsonlStore(path, max_bytes=2000)
        for i in range(200):
            store.add({"i": i, "pad": "x" * 20})
        self.assertLessEqual(os.path.getsize(path), 2100)
        self.assertEqual(store.read_batch(10_000)[-1]["i"], 199)
        os.remove(path)

    def test_delete_confirmed(self):
        path = tempfile.mktemp()
        store = JsonlStore(path)
        for i in range(5):
            store.add({"i": i})
        store.delete_confirmed(2)
        self.assertEqual([r["i"] for r in store.read_batch(10)], [2, 3, 4])
        os.remove(path)


class FakeClock:
    def __init__(self, start=0):
        self.elapsed_s = start

    def poll(self):
        return self.elapsed_s


class FakeOut:
    def __init__(self):
        self.flips = 0
        self.last = None

    def apply(self, lamp, hum, air):
        self.last = (lamp, hum, air)

    def flip_egg(self):
        self.flips += 1


class Servico(unittest.TestCase):
    def test_reinicializacao_dura_10s_e_espera_5min(self):
        clock = FakeClock()
        out = FakeOut()
        svc = ProducerService(out, clock)
        hot_wet = lambda: egg(37.8, 70)
        seen = []
        for now in (0, 5, 10, 15, 295, 300, 305, 310):
            clock.elapsed_s = now
            svc.tick(hot_wet)
            seen.append(out.last[2])
        self.assertEqual(seen, [True, True, False, False, False, True, True, False])

    def test_ventoinha_nunca_liga_junto(self):
        clock = FakeClock()
        out = FakeOut()
        svc = ProducerService(out, clock)
        svc.tick(lambda: egg(37.8, 70))
        self.assertEqual(out.last, (False, False, True))
        clock.elapsed_s = 5
        svc.tick(lambda: egg(36.0, 40))
        self.assertEqual(out.last, (False, False, True))
        clock.elapsed_s = 10
        svc.tick(lambda: egg(36.0, 40))
        self.assertEqual(out.last, (True, True, False))

    def test_giro_a_cada_hora_e_a_cada_3h(self):
        clock = FakeClock()
        out = FakeOut()
        svc = ProducerService(out, clock)
        for now in (0, 3599, 3600, 7200):
            clock.elapsed_s = now
            svc.tick(lambda: egg(37.6, 50))
        self.assertEqual(out.flips, 2)
        clock.elapsed_s = 18 * DAY_S
        svc.tick(lambda: egg(37.2, 70))
        clock.elapsed_s = 18 * DAY_S + 3600
        svc.tick(lambda: egg(37.2, 70))
        self.assertEqual(out.flips, 3)
        clock.elapsed_s = 18 * DAY_S + 10800
        svc.tick(lambda: egg(37.2, 70))
        self.assertEqual(out.flips, 4)

    def test_depois_do_21_tudo_desliga(self):
        clock = FakeClock(21 * DAY_S)
        out = FakeOut()
        svc = ProducerService(out, clock)
        svc.tick(lambda: egg(30.0, 30))
        self.assertEqual(out.last, (False, False, False))
        clock.elapsed_s += 3 * 3600
        svc.tick(lambda: egg(30.0, 30))
        self.assertEqual(out.flips, 0)


if __name__ == "__main__":
    unittest.main()
