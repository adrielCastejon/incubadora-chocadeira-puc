"""Monta o SHT3x colado no ovo. Não chama producers nem gates."""

import config
from domains.collectors.controllers.sht3x import Sht3x, make_bus
from domains.collectors.services.collector_service import SensorService


class CollectorController:
    def __init__(self, driver=None):
        self.sensor = SensorService(driver or Sht3x(make_bus(), config.SHT_ADDR))

    def read(self):
        return self.sensor.read()
