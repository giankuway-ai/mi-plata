"""Descubre qué bancos y billeteras usa la persona mirando quién le escribe. Solo lee remitente, asunto y firma; el contenido,
únicamente de los bancos que ya tienen lector, para ver en qué terminan sus tarjetas."""
import email.utils
import re
from collections import Counter

import lectores
from perfil import plano

# nombre -> cómo aparece en el dominio del remitente
CATALOGO = {"BCP": r"bcp", "Yape": r"yape", "Interbank": r"interbank|intercorp", "BBVA": r"bbva", "Scotiabank": r"scotiabank", "BanBif": r"banbif", "Pichincha": r"pichincha",
            "Banco de la Nación": r"\bbn\.com\.pe|bancodelanacion", "Falabella": r"falabella|cmr", "Ripley": r"ripley", "Mibanco": r"mibanco", "Caja Arequipa": r"cajaarequipa", "Caja Huancayo": r"cajahuancayo",
            "Oh!": r"tarjetaoh|financieraoh", "Diners": r"diners", "Sip": r"\bsip\.pe", "iO": r"\bio\.pe", "Ligo": r"ligo", "Prex": r"prex", "Tenpo": r"tenpo", "Lemon": r"lemon\.me", "Binance": r"binance", "PayPal": r"paypal", "Wise": r"\bwise\.com"}
BUSCA = "from:(bcp OR yape OR interbank OR bbva OR scotiabank OR banbif OR pichincha OR bn.com.pe OR falabella OR cmr OR ripley OR mibanco OR cajaarequipa OR cajahuancayo OR tarjetaoh OR financieraoh OR diners OR sip.pe OR io.pe OR ligo OR prex OR tenpo OR lemon.me OR binance OR paypal OR wise.com)"
OTROS = 'subject:("constancia de" OR "realizaste un consumo" OR "estado de cuenta" OR "transferencia exitosa" OR "compra aprobada" OR "pago exitoso")'
USO = re.compile(r"consumo|constancia|transfer|yapeo|estado de cuenta|operaci|compra|pago|tarjeta|abono|dep[oó]sito", re.I)


def de(texto):
    """'Visa Oro BCP' -> 'BCP'. Para lo que la persona escribe a mano."""
    t = plano(texto)
    return next((n for n in CATALOGO if re.search(rf"\b{re.escape(plano(n))}(?!\w)", t)), "")


def banco_de(dominio):
    return next((n for n, p in CATALOGO.items() if re.search(p, dominio)), "")


def cuenta(cabeceras, legitimo):
    """[(cabeceras)] -> ({banco: (avisos de uso, total)}, {dominio desconocido: cuántos})"""
    usa, total, otros = Counter(), Counter(), Counter()
    for m in cabeceras:
        quien = email.utils.parseaddr(str(m["From"]))[1].lower()
        if "@" not in quien or not legitimo(m, quien):
            continue
        dominio, asunto = quien.split("@")[1], str(m["Subject"] or "")
        b = banco_de(dominio)
        if b:
            total[b] += 1
            usa[b] += bool(USO.search(asunto))
        else:
            otros[dominio] += 1
    return {b: (usa[b], n) for b, n in total.most_common()}, dict(otros.most_common(8))


def resumen(hallado, tarjetas):
    """Lo que se le muestra a la persona. Un banco que solo manda publicidad no cuenta como usado."""
    con = {m.NOMBRE for m in lectores.TODOS}
    return [{"banco": b, "avisos": u, "correos": n, "usa": u > 0, "lee": b in con, "termina": tarjetas.get(b, [])} for b, (u, n) in sorted(hallado.items(), key=lambda x: (-x[1][0], x[0]))]
