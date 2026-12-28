"""La bitácora: lo que cuentas al hablar, con su hora y, si lo permites, el lugar. Aquí se cruza con los gastos que avisa el banco.

Se guarda en datos/bitacora.json, solo en esta PC.
El lugar es un punto suelto del momento en que hablaste; la app no te sigue. A Claude le llega la frase, nunca las coordenadas."""
import re
from datetime import date, datetime

CERCA = 40  # minutos entre lo que dijiste y lo que avisa el banco, si no dijiste el monto
HORA = re.compile(r"\b(\d{1,2}):(\d\d)(?::\d\d)?(?:\s*([ap])\.?\s?m\b)?", re.I)


def hora(t):
    """'06:52 p. m.' -> '18:52'; vacío si no hay hora."""
    m = HORA.search(t or "")
    if not m:
        return ""
    h, n, x = int(m[1]), int(m[2]), (m[3] or "").lower()
    if x:
        h = h % 12 + (12 if x == "p" else 0)
    return f"{h:02}:{n:02}" if h < 24 and n < 60 else ""


def minutos(h):
    return int(h[:2]) * 60 + int(h[3:])


def punto(p):
    """El lugar que mandó el celular, a unos 10 m de precisión; None si no sirve."""
    try:
        la, lo, r = float(p["lat"]), float(p["lon"]), float(p.get("radio") or 0)
    except (TypeError, KeyError, ValueError):
        return None
    if not (-90 <= la <= 90 and -180 <= lo <= 180 and 0 <= r <= 2000):  # más de 2 km no dice dónde estabas
        return None
    return {"lat": round(la, 4), "lon": round(lo, 4), "radio": round(r)}


def momento(m, ahora=None):
    """(cuándo empezaste a hablar, dónde). Si el reloj del celular no cuadra, vale el de la PC."""
    ahora, m = ahora or datetime.now(), m if isinstance(m, dict) else {}
    try:
        t = datetime.fromtimestamp(float(m["t"]) / 1000)
        bien = -120 <= (ahora - t).total_seconds() <= 3600
    except (KeyError, TypeError, ValueError, OverflowError, OSError):
        bien = False
    return (t if bien else ahora), punto(m.get("lugar"))


def cruza(notas, gastos):
    """{id de la nota: id del gasto}. Cada gasto se une a una sola nota y gana la pareja más cercana.

    gastos: {id, fecha, hora, monto}. Con monto dicho, basta que cuadre el monto y el día; sin él, solo vale la hora."""
    pares = []
    for n in notas:
        for g in gastos:
            dias = abs((date.fromisoformat(n["fecha"]) - date.fromisoformat(g["fecha"])).days)
            lejos = abs(minutos(n["hora"]) - minutos(g["hora"])) if n["hora"] and g["hora"] and not dias else None
            if n.get("monto"):
                if abs(n["monto"] - g["monto"]) < .005 and dias <= 1:
                    pares.append((dias, lejos if lejos is not None else 720, n["id"], g["id"]))
            elif lejos is not None and lejos <= CERCA:
                pares.append((2, lejos, n["id"], g["id"]))  # después de las que cuadran por monto
    van, usados = {}, set()
    for *_, n, g in sorted(pares):
        if n not in van and g not in usados:
            van[n] = g
            usados.add(g)
    return van
