"""Interbank: los Plin que envías. Las transferencias se avisan como "raro" hasta tener un ejemplo."""
from .base import MONTO, gasto, tras

NOMBRE, REMITENTES = "Interbank", ["servicioalcliente@netinterbank.com.pe"]


def lee(asunto, t):
    if asunto.startswith("Constancia de Pago Plin"):
        quien = tras(r"Destinatario:? (.+?) Destino\b", t)
        return gasto(t, NOMBRE, quien and f"PLIN-{quien}", rf"Monto y moneda:? {MONTO}")
    return "raro" if asunto.startswith("Constancia de Transferencia") else "no"
