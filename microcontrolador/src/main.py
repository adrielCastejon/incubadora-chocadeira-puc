"""Sobe o ciclo do nascedouro. gates fica de fora neste v1.

Na placa, o conteúdo de src/ fica na raiz. Pinos e a rede vêm do .env.
"""

import sys

import config
from domains.collectors.controllers.collector_controller import CollectorController
from domains.producers.controllers.producer_controller import ActuatorController
from domains.producers.services.producer_service import ProducerService
from infrastructure.button import Button, wait
from infrastructure.clock import make_clock
from infrastructure.storage.jsonl_store import JsonlStore
from infrastructure.wifi import Wifi


def led_on():
    """LED da placa aceso enquanto o firmware roda. No Pico W ele fica no chip Wi-Fi."""
    import machine
    try:
        led = machine.Pin("LED", machine.Pin.OUT)
        led.value(1)
        return led
    except Exception as err:
        print("led", err)
        return None


def main():
    """Relés desligados antes do resto e de novo na saída, inclusive no Stop do Thonny."""
    led = led_on()
    actuators = ActuatorController()
    try:
        print("inicializando: teste dos reles e do servo")
        actuators.startup_sweep(config.STARTUP_STEP_MS)
        sensor = CollectorController()
        store = JsonlStore(config.BUFFER_PATH, config.BUFFER_MAX_BYTES)
        climate = ProducerService(
            actuators,
            make_clock(),
            store,
            say=print,
        )
        wifi = Wifi(store, say=print)
        try:
            wifi.connect()
        except Exception as err:
            print("wifi", err)
        button = Button(config.GPIO_BUTTON) if config.GPIO_BUTTON >= 0 else None
        print("pronto: leitura a cada %d ms" % config.LOOP_MS)
        # FEAT-PAUSA desativada em teste: o botão gira o servo. Para voltar, troque
        # o loop abaixo pelo bloco comentado.
        while True:
            try:
                climate.tick(sensor.read)
            except Exception as err:
                print("ciclo", repr(err))
                sys.print_exception(err)
            try:
                wifi.flush()
            except Exception as err:
                print("wifi", err)
            if wait(config.LOOP_MS, button):
                climate.test_servo()
        # FEAT-PAUSA:
        # paused = False
        # while True:
        #     if not paused:
        #         try:
        #             climate.tick(sensor.read)
        #         except Exception as err:
        #             print("ciclo", repr(err))
        #             sys.print_exception(err)
        #     if wait(500 if paused else config.LOOP_MS, button):
        #         paused = not paused
        #         if paused:
        #             climate.pause()
        #         else:
        #             climate.resume()
        #             if led:
        #                 led.value(1)
        #     elif paused:
        #         climate.keep_time()
        #         if led:
        #             led.toggle()
    finally:
        shutdown(actuators, led)


def shutdown(actuators, led):
    """Relés e servo saem primeiro. O LED apaga mesmo se o passo anterior falhar."""
    actuators.all_off()
    print("parado: reles desligados, servo sem pulso")
    if led:
        led.value(0)


main()
