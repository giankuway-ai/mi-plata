"""Sip: consumos con la tarjeta de crédito."""
from .base import MONTO, gasto, tras

NOMBRE, REMITENTES = "Sip", ["no-reply@servicioalcliente.sip.pe"]


def lee(asunto, t):
    if "realizaste un consumo" not in asunto:
        return "no"
    return gasto(t, NOMBRE, tras(r"Establecimiento: (.+?) Monto:", t), rf"Monto: {MONTO}", credito=True)
