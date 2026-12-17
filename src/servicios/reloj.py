"""Hora del sistema para registrar decisiones y cierres."""
from datetime import datetime


def ahora():
    """Fecha y hora actual en texto, para registrar cuándo se tomó una decisión."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
