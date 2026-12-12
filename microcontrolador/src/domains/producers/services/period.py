"""Dias do ovo a partir da ligação do aparelho. Dia 1 é o primeiro bloco de 24 h."""

DAY_S = 86400


def day_number(elapsed_s):
    if elapsed_s < 0:
        elapsed_s = 0
    return int(elapsed_s // DAY_S) + 1


def describe(day):
    """Faixa, nome do período e intervalo do giro. control False depois do dia 21."""
    if day <= 18:
        return {
            "t_lo": 37.5,
            "t_hi": 37.7,
            "h_lo": 45.0,
            "h_hi": 65.0,
            "label": "chocagem",
            "turn_s": 3600,
            "control": True,
        }
    if day <= 21:
        return {
            "t_lo": 37.0,
            "t_hi": 37.5,
            "h_lo": 65.0,
            "h_hi": 75.0,
            "label": "eclosao",
            "turn_s": 10800,
            "control": True,
        }
    return {"label": "pos dia 21", "turn_s": None, "control": False}
