"""Lo que comparten los lectores."""
import html
import re
from datetime import date
from decimal import Decimal

import bitacora

MESES = {m: i for i, m in enumerate("ene feb mar abr may jun jul ago sep oct nov dic".split(), 1)} | {"set": 9}
MONTO = r"(S/\.?|US\$|\$) ?([\d,]+\.\d\d)"


def plano(cuerpo):
    s = re.sub(r"(?is)<!--.*?-->|<(style|script|title)\b.*?</\1>", " ", cuerpo)
    s = html.unescape(re.sub(r"<[^>]+>", " ", s))
    return " ".join(re.sub("[\u200b\u200c\ufeff]", "", s).split())


FECHA = re.compile(r"(?i)Fecha (?:y hora|de operación)(?: de la operación)?:? (\d{1,2})(?: de |/| )([a-zA-Z]+|\d\d)[.,]*(?: de |/| )(\d{4})")


def fecha(t):
    m = FECHA.search(t)
    if not m:
        return None
    mes = int(m[2]) if m[2].isdigit() else MESES.get(m[2][:3].lower())
    try:
        return date(int(m[3]), mes, int(m[1])).isoformat() if mes else None
    except ValueError:
        return None


def hora(t):
    m = FECHA.search(t)
    return bitacora.hora(t[m.end():m.end() + 25]) if m else ""


def tras(patron, t):
    m = re.search(patron, t)
    return m[1] if m else ""


def como_yape(nombre):
    """'Ana M Prueba P.' -> 'Yape Ana Pru', como lo escribe el banco: así valen las mismas reglas."""
    p = [x for x in nombre.replace(".", " ").split() if len(x) > 1]
    return " ".join(["Yape", *p[:1], *[x[:3] for x in p[1:2]]]) if p else ""


def gasto(t, banco, desc, patron, credito=False, ult4=""):
    """`patron` debe terminar en MONTO. Si falta la fecha, el nombre o el monto, es "raro"."""
    m, f = re.search(patron, t), fecha(t)
    if not (m and f and desc and Decimal(m[2].replace(",", ""))):
        return "raro"
    return {"banco": banco, "credito": credito, "ult4": ult4, "desc": " ".join(desc.split()), "monto": -Decimal(m[2].replace(",", "")), "moneda": "USD" if "$" in m[1] else "PEN", "fecha": f, "hora": hora(t)}
