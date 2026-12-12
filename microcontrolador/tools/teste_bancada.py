"""Teste de bancada. Abra no Thonny e rode com F5, sem gravar no Pico.

Usa o config.py e o .env que já estão no Pico. Cada etapa imprime o que achou.
Os relés ligam um de cada vez, por 1 s.
"""

import os
import time

import machine

import config


def etapa(nome, fn):
    print("--", nome)
    try:
        fn()
    except Exception as err:
        print("   ERRO:", repr(err))


def arquivos():
    print("   .env no Pico:", ".env" in os.listdir())
    print(
        "   SHT SDA GP%d, SCL GP%d, endereco 0x%02x"
        % (config.GPIO_I2C_SDA, config.GPIO_I2C_SCL, config.SHT_ADDR)
    )
    print(
        "   reles GP%d GP%d GP%d GP%d, servo GP%d"
        % (
            config.GPIO_LAMP,
            config.GPIO_FAN_AIR,
            config.GPIO_FAN_HUM,
            config.GPIO_PAD,
            config.GPIO_SERVO,
        )
    )


def sht():
    from domains.collectors.controllers.sht3x import Sht3x, make_bus

    bus = make_bus()
    achados = bus.scan()
    print("   I2C achou:", [hex(a) for a in achados])
    if config.SHT_ADDR not in achados:
        print("   SHT3x nao respondeu: confira VIN no 3V3, GND e SCL/SDA trocados.")
        return
    print("   leitura:", Sht3x(bus, config.SHT_ADDR).read())


def reles():
    liga = 0 if config.RELAY_ACTIVE_LOW else 1
    canais = (
        ("CH1 lampada", config.GPIO_LAMP),
        ("CH2 ar livre", config.GPIO_FAN_AIR),
        ("CH3 ventoinha umidade", config.GPIO_FAN_HUM),
        ("CH4 pastilha", config.GPIO_PAD),
    )
    for nome, gp in canais:
        pino = machine.Pin(gp, machine.Pin.OUT, value=1 - liga)
        print("   %s (GP%d) ligado por 1 s" % (nome, gp))
        pino.value(liga)
        time.sleep(1)
        pino.value(1 - liga)
        time.sleep_ms(400)


def servo():
    pwm = machine.PWM(machine.Pin(config.GPIO_SERVO))
    pwm.freq(50)
    span = config.SERVO_MAX_US - config.SERVO_MIN_US
    for angulo in (0, 180, 0):
        pulso = config.SERVO_MIN_US + span * angulo // 180
        print("   %d graus (%d us)" % (angulo, pulso))
        pwm.duty_u16(pulso * 65535 // 20000)
        time.sleep_ms(config.SERVO_MOVE_MS)
    pwm.duty_u16(0)


etapa("pinos", arquivos)
etapa("SHT3x", sht)
etapa("reles", reles)
etapa("servo", servo)
print("-- fim")
