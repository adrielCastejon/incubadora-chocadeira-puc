"""Mapa nome -> estratégia. O service não instancia política à mão."""

from domains.gates.strategies.hysteresis import HysteresisStrategy
from domains.gates.strategies.threshold import ThresholdStrategy

STRATEGIES = {
    "threshold": ThresholdStrategy(),
    "hysteresis": HysteresisStrategy(),
}
