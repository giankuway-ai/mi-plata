"""Yape: pagos de servicios, cobros automáticos y, si la persona los activó, los avisos de cada yapeo."""
from .base import MONTO, como_yape, gasto, tras

NOMBRE, REMITENTES = "Yape", ["notificaciones@yape.pe"]


def lee(asunto, t):
    if "yapeo de servicio" in asunto:
        return gasto(t, NOMBRE, tras(r"Empresa (.+?) Servicio ", t) or "Servicio por Yape", rf"Monto (?:pagado|total) {MONTO}")
    if asunto.startswith("Envío Automático"):
        return gasto(t, NOMBRE, (tras(r"Tu pago en (Yape \w+)", t) or "Yape Promos").upper().replace("YAPE", "PAGO YAPE", 1), rf"Monto total {MONTO}")
    if "te notificaremos por cada yapeo" in asunto:
        return gasto(t, NOMBRE, como_yape(tras(r"Nombre del Beneficiario (.+?) N[º°]", t)), rf"Monto de yapeo\*? {MONTO}")
    return "no"
