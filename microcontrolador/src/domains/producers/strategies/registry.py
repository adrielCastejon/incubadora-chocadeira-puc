"""Mapa do producer para a política. gates não entra aqui."""

from domains.producers.strategies.free_air import FreeAirStrategy
from domains.producers.strategies.heat import HeatStrategy
from domains.producers.strategies.humidity import HumidityStrategy

STRATEGIES = {
    "heat": HeatStrategy(),
    "humidity": HumidityStrategy(),
    "free_air": FreeAirStrategy(),
}
