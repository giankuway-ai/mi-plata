"""BCP: consumos con tarjeta, yapeos desde la cuenta, pagos con QR y transferencias."""
import re

from .base import MONTO, como_yape, gasto, tras

NOMBRE, REMITENTES = "BCP", ["notificaciones@notificacionesbcp.com.pe"]


def lee(asunto, t):
    if asunto.startswith("Realizaste un consumo"):
        credito = "Consumo Tarjeta de Crédito" in t
        d = tras(r"Empresa (.+?) Número de operación", t)
        return gasto(t, NOMBRE, d[:22] if credito else d, rf"Total del consumo {MONTO}", credito, tras(r"\*+ ?(\d{4})\b", t))
    if re.match(r"Constancia de (Yapeo|Pago con QR|Transferencia a )", asunto):
        c = tras(r"Desde [^*]{2,40}\*{4} ?(\d{4})", t)
        if not c:
            return "raro"
        quien = tras(r"Enviado a (.+?) (?:\*{3}|Destino|Banco|Moneda)", t)
        desc = f"{quien.rstrip('.')} (transferencia)" if "Transferencia" in asunto and quien else como_yape(quien)
        return gasto(t, NOMBRE, desc, rf"Monto (?:enviado|transferido) {MONTO}", ult4=c)
    return "no"
