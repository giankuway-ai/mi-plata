"""Entiende lo que dices de un movimiento raro: con palabras clave, dentro de este equipo y sin IA. Solo propone; tú confirmas."""
import re
import unicodedata
from decimal import Decimal

NO = [("Solo pasó por tu cuenta", r"\b(me|nos) (lo |la |los |las )?(habian? |han? )?deposit|deposit\w* (\w+ ){0,3}(en|a) mi cuenta|(solo|nada mas) paso|paso por mi cuenta|me (lo |la |los |las )?(pas|transfir|envi|mand|yape)\w+ (primero|antes)|(primero|antes) me (lo |la |los |las )?(pas|transfir|envi|mand|yape)|\bno (es|era|son|eran) (mi (plata|dinero)|mi[oa]s?\b)|\b(es|era) (su (plata|dinero)|de ell[oa]s?\b|suy[oa]\b)"),
      ("Te lo devuelven", r"\bprest(e|ado|amo|amos)\b|\bme (lo |la |los |las )?(va |van )?(a )?(devuelv|devolver|pagar)|devolverme|por cobrar"),
      ("Lo pasaste entre tus cuentas", r"entre mis cuentas|mi otra cuenta|mi propia cuenta|a mi mismo|a mi cuenta de"),
      ("Devolviste plata ajena", r"\b(le|les|se lo|se la) (devolvi|devuelv|regres)|devolucion")]
CAT = {"Fa": r"\bmama\b|mi madre|mi viejita|\bmi papa\b|hermano|hermana|familia|\bti[oa]s?\b|abuel|sobrin|\bprim[oa]s?\b",
       "Pa": r"enamorad|\bnovi[oa]\b|pareja|aniversario", "Sa": r"\bcine|salida|salimos|\bbar\b|fiesta|discoteca|concierto|trago|cerveza",
       "Co": r"comida|comer|almuerz|almorz|\bcen(a|e|amos)\b|desayun|\bmenu\b|restauran|mercado|pollo|chifa|pizza|hamburgues|\bcafe|\bpan\b|snack|bodega",
       "Tr": r"\btaxi|\buber\b|pasaje|\bbus\b|metropolitano|\btren\b|gasolina|combi|cabify|indrive", "Ca": r"\bluz\b|\bagua\b|internet|alquiler|\bcasa\b|cocina|mueble|limpieza|\bgas\b|mantenimiento",
       "Es": r"\bcurso|libro|universidad|matricula|estudio|clases?\b|copias|certificado", "Pe": r"\bropa|zapat|camis|pantalon|corte de pelo|peluquer|gimnasio|\bgym\b|farmacia|medicina|pastilla|doctor|dentista|lentes|suscripcion|celular|para mi$|para mi[,.]"}
N = r"(\d[\d,]*(?:\.\d+)?)"
MIO = rf"{N}(?: soles)? (?:eran|son|fueron|es|era) (?:mi[oa]s?\b|para mi\b)|mi parte (?:es|era|fue|fueron|son)(?: de)? {N}|\b(?:yo puse|me toca|me tocaba|me toco|a mi me toca) {N}"


def plano(t):
    t = unicodedata.normalize("NFD", t.lower())
    return " ".join("".join(c for c in t if unicodedata.category(c) != "Mn").split())


def dicho(patron, t):
    """Dónde lo dice, salvo que lo niegue: «no me lo van a devolver»."""
    return next((m.start() for m in re.finditer(patron, t) if not re.search(r"\bno (?:(?:me|se|le|lo|la|es|era|fue|un|una) )*$", t[:m.start()])), None)


def entiende(texto, monto):
    """{'cat', 'por', 'mio', 'unica'}: lo que propone; cat None si no lo sabe."""
    t, monto = plano(texto), Decimal(str(monto))
    m, mio = re.search(MIO, t), None
    if m:
        mio = Decimal(next(x for x in m.groups() if x).replace(",", ""))
    elif re.search(r"\bmitad\b|a medias", t):
        mio = (monto / 2).quantize(Decimal("0.01"))
    if mio is not None and not 0 < mio < monto:
        mio = None
    van = {c: (-len(re.findall(p, t)), dicho(p, t)) for c, p in CAT.items() if dicho(p, t) is not None}
    cat = min(van, key=van.get) if van else None
    por = ""
    if mio is None:
        # devolverle a alguien tu parte del almuerzo sí es gasto: ahí gana la comida
        por = next((q for q, p in NO if dicho(p, t) is not None and not (cat and q.startswith("Devolviste"))), "")
        cat = "NO" if por else cat
    return {"cat": cat, "por": por, "mio": float(mio) if mio is not None else None, "unica": bool(cat != "NO" and re.search(r"\bregal|cumplean|solo (por )?esta vez|una sola vez|unica vez", t))}
