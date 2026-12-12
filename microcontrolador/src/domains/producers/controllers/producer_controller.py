"""Relés e servo. Relé desligado no boot. Ar livre não fica junto dos outros."""

import time

import config


class _Relay:
    def __init__(self, pin, active_low):
        import machine
        self._on = 0 if active_low else 1
        self._off = 1 if active_low else 0
        self._pin = machine.Pin(pin, machine.Pin.OUT, value=self._off)
        self.is_on = False

    def set(self, on):
        self.is_on = bool(on)
        self._pin.value(self._on if on else self._off)


class _Servo:
    """SG90 entre 0° e 180°. Sem pulso fora do giro: não zumbe nem puxa corrente parado."""

    def __init__(self, pin, angle):
        import machine
        self._pwm = machine.PWM(machine.Pin(pin))
        self._pwm.freq(50)
        self._pwm.duty_u16(0)
        self.angle = angle

    def goto(self, angle):
        span = config.SERVO_MAX_US - config.SERVO_MIN_US
        pulse = config.SERVO_MIN_US + span * angle // 180
        self._pwm.duty_u16(pulse * 65535 // 20000)
        time.sleep_ms(config.SERVO_MOVE_MS)
        self._pwm.duty_u16(0)
        self.angle = angle

    def flip(self):
        self.goto(0 if self.angle >= 90 else 180)

    def release(self):
        self._pwm.duty_u16(0)


class ActuatorController:
    def __init__(self, servo_angle=0):
        low = bool(config.RELAY_ACTIVE_LOW)
        self.lamp = _Relay(config.GPIO_LAMP, low)
        self.air = _Relay(config.GPIO_FAN_AIR, low)
        self.fan_hum = _Relay(config.GPIO_FAN_HUM, low)
        self.pad = _Relay(config.GPIO_PAD, low)
        self.servo = _Servo(config.GPIO_SERVO, servo_angle)
        self._stagger = config.GPIO_STAGGER_MS

    @property
    def angle(self):
        return self.servo.angle

    def apply(self, lamp, humidity, air):
        """Desliga o que sai antes de ligar o que entra. Ordem de ligar: lâmpada, pastilha, ventoinha."""
        lamp, humidity, air = bool(lamp), bool(humidity), bool(air)
        if air and (lamp or humidity):
            air = False
        if not air:
            self.air.set(False)
        if not lamp:
            self.lamp.set(False)
        if not humidity:
            self.pad.set(False)
            self.fan_hum.set(False)
        if air:
            self.air.set(True)
            return
        if lamp and not self.lamp.is_on:
            self.lamp.set(True)
            if humidity and not self.pad.is_on:
                time.sleep_ms(self._stagger)
        if humidity and not self.pad.is_on:
            self.pad.set(True)
            time.sleep_ms(self._stagger)
        if humidity:
            self.fan_hum.set(True)

    def flip_egg(self):
        self.servo.flip()

    def servo_test(self):
        """Vai e volta. Termina em 0°, e o próximo giro do ovo segue dali."""
        self.servo.goto(0)
        self.servo.goto(180)
        self.servo.goto(0)

    def all_off(self):
        """Relés desligados e servo sem pulso, mesmo se a parada caiu no meio de um giro."""
        for relay in (self.lamp, self.air, self.fan_hum, self.pad):
            relay.set(False)
        self.servo.release()

    def startup_sweep(self, step_ms):
        """Testa os 4 canais e o servo. Nunca mais de dois relés ligados juntos."""
        ins = (self.lamp, self.air, self.fan_hum, self.pad)
        for index, on in (
            (0, True),
            (1, True),
            (0, False),
            (2, True),
            (1, False),
            (3, True),
            (2, False),
        ):
            ins[index].set(on)
            time.sleep_ms(step_ms)
        # A posição real do servo não sobrevive ao boot: as duas pontas garantem movimento e estado conhecido.
        self.servo.goto(0)
        self.servo.goto(180)
        self.pad.set(False)
