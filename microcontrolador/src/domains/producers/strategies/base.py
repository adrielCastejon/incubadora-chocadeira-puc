"""Histerese compartilhada: liga abaixo do mínimo, desliga acima do máximo."""


def hyster(on, value, lo, hi):
    """No meio da faixa devolve o estado que já estava."""
    if value < lo:
        return True
    if value > hi:
        return False
    return bool(on)
