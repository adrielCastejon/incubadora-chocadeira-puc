"""Lê configuração. No Pico o arquivo .env é o ambiente. No host, os.getenv ganha."""

_FILE = {}


def load(path=".env"):
    """Preenche o mapa com KEY=VALUE. Linha vazia e # são ignoradas."""
    try:
        fh = open(path)
    except OSError:
        return
    try:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            _FILE[key.strip()] = value.strip()
    finally:
        fh.close()


def get(key, default=None):
    """OS se existir e não for vazio; senão o .env; senão default."""
    try:
        import os
        getenv = getattr(os, "getenv", None)
        if getenv:
            value = getenv(key)
            if value not in (None, ""):
                return value
    except Exception:
        pass
    value = _FILE.get(key)
    if value not in (None, ""):
        return value
    return default


def getint(key, default):
    """Inteiro decimal ou 0x. Vazio usa default."""
    raw = get(key, None)
    if raw is None:
        return default
    return int(raw, 0)


load()
