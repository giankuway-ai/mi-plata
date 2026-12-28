"""Lee en Gmail los avisos de los bancos que tienen lector (ver lectores/) y los convierte en movimientos por confirmar.

Solo lectura: no marca, mueve ni borra correos.

  python3 app/correo.py conectar          pide la contraseña de aplicación de Google y la prueba
  python3 app/correo.py bancos [--json]   qué bancos y billeteras te escriben
  python3 app/correo.py muestra BANCO     tres avisos de ese banco con los números tapados, para escribirle un lector
  python3 app/correo.py desconectar       borra la contraseña de este equipo"""
import email
import email.policy
import getpass
import hashlib
import imaplib
import json
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bancos  # noqa: E402
import lectores  # noqa: E402
from lectores.base import plano  # noqa: E402
from perfil import CASA  # noqa: E402

LLAVE = CASA / "correo.json"


def legitimo(m, de):
    """Lo que dice Gmail de la firma del correo: así nadie mete gastos falsos haciéndose pasar por el banco."""
    sello = " ".join(str(next(iter(m.get_all("Authentication-Results") or []), "")).split())
    casa = ".".join(de.split("@")[1].split(".")[-3 if re.search(r"\.(com|org|net|gob)\.\w\w$", de) else -2:])
    dominios = re.findall(r"dmarc=pass.*?header\.from=([\w.-]+)", sello) + re.findall(r"dkim=pass header\.[id]=@?([\w.-]+)", sello)
    return sello.startswith("mx.google.com") and any(d == casa or d.endswith("." + casa) for d in dominios)


def abre(crudo, desde=""):
    """El gasto que avisa, o por qué no lo es: "no", "raro" o "sin firma"."""
    m = email.message_from_bytes(crudo, policy=email.policy.default)
    de = email.utils.parseaddr(str(m["From"]))[1].lower()
    parte = m.get_body(preferencelist=("html", "plain"))
    if de not in lectores.DE or parte is None:
        return "no"
    if not legitimo(m, de):
        return "sin firma"
    r = lectores.DE[de].lee(" ".join(str(m["Subject"]).split()), plano(parte.get_content()))
    return "no" if isinstance(r, dict) and r["fecha"] < desde else r


class Buzon:
    def __init__(self, cuenta, clave):
        self.i = imaplib.IMAP4_SSL("imap.gmail.com", timeout=25)
        self.i.login(cuenta, clave)

    def __enter__(self):
        caja = next((re.search(r'"([^"]+)"$', x.decode())[1] for x in self.i.list()[1] if b"\\All" in x), "INBOX")
        if self.i.select(f'"{caja}"', readonly=True)[0] != "OK":
            raise imaplib.IMAP4.error("no abre")
        return self

    def __exit__(self, *a):
        try:
            self.i.logout()
        except (OSError, imaplib.IMAP4.error):
            pass

    def nuevos(self, vistos, desde):
        """(id, contenido) de los correos que faltan, del más viejo al más nuevo."""
        pide = f"from:({' OR '.join(lectores.DE)}) after:{desde.replace('-', '/')}"
        uids = self.i.uid("SEARCH", "X-GM-RAW", f'"{pide}"')[1][0].split()
        if not uids:
            return
        faltan = {}
        for x in self.i.uid("FETCH", b",".join(uids), "(X-GM-MSGID)")[1]:
            m = re.search(rb"X-GM-MSGID (\d+).*?UID (\d+)", x) or None
            if m and m[1].decode() not in vistos:
                faltan[m[2]] = m[1].decode()
        todos = list(faltan)
        for k in range(0, len(todos), 25):  # de a varios: uno por uno, cientos de avisos tardan minutos
            for x in self.i.uid("FETCH", b",".join(todos[k:k + 25]), "(BODY.PEEK[])")[1]:
                m = isinstance(x, tuple) and re.search(rb"UID (\d+)", x[0])
                if m and m[1] in faltan:
                    yield faltan.pop(m[1]), x[1]

    def busca(self, que, tope):
        """Los últimos `tope` correos que cumplen la búsqueda."""
        que = que.replace("\\", "").replace('"', '\\"')
        return self.i.uid("SEARCH", "X-GM-RAW", f'"{que}"')[1][0].split()[-tope:]

    def trozos(self, uids, parte):
        for k in range(0, len(uids), 200):
            for x in self.i.uid("FETCH", b",".join(uids[k:k + 200]), parte)[1]:
                if isinstance(x, tuple):
                    yield x[1]


def lee_llave():
    return json.loads(LLAVE.read_text(encoding="utf8")) if LLAVE.is_file() else None


def trae(datos, llave, buzon=Buzon, hoy=None):
    """Una pasada. Devuelve cuántos gastos nuevos entraron."""
    vistos, perdidos = datos.correos_leidos()
    inicio = datos.desde()
    # la primera vez (o si algo quedó sin leer) va desde el inicio; después bastan los últimos días
    faltan = datos.sin_hora()
    desde = inicio if perdidos or faltan or not vistos else max(inicio, ((hoy or date.today()) - timedelta(days=15)).isoformat())
    with buzon(llave["cuenta"], llave["clave"]) as b:
        llegan = [(i, abre(c, inicio)) for i, c in b.nuevos(vistos.keys() - faltan, desde)]
    return datos.suma_correos(llegan)


def descubre(llave, buzon=Buzon, dias=365):
    """(bancos hallados, otros remitentes que parecen de dinero)"""
    P = "(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT AUTHENTICATION-RESULTS)])"
    lee = lambda c: email.message_from_bytes(c, policy=email.policy.default)
    with buzon(llave["cuenta"], llave["clave"]) as b:
        hay, _ = bancos.cuenta((lee(c) for c in b.trozos(b.busca(f"{bancos.BUSCA} newer_than:{dias}d", 1500), P)), legitimo)
        _, otros = bancos.cuenta((lee(c) for c in b.trozos(b.busca(f"{bancos.OTROS} newer_than:{dias}d", 600), P)), legitimo)
        tarjetas = {}
        for m in lectores.TODOS:
            if m.NOMBRE in hay:
                r = [abre(c) for c in b.trozos(b.busca(f"from:({' OR '.join(m.REMITENTES)}) newer_than:{dias}d", 60), "(BODY.PEEK[])")]
                tarjetas[m.NOMBRE] = sorted({(x["ult4"], "crédito" if x["credito"] else "cuenta o débito") for x in r if isinstance(x, dict) and x["ult4"]})
    return bancos.resumen(hay, tarjetas), otros


def tapa(t):
    """Sin números: 'S/ 45.90' -> 'S/ 99.99'. Los nombres de personas y tiendas sí se ven."""
    return re.sub(r"\d", "9", re.sub(r"[\w.+-]+@[\w.-]+", "correo@tapado", t))


def muestra(llave, banco, buzon=Buzon):
    p = next((re.findall(r"[a-z]{3,}(?:\.[a-z]+)*", x)[0] for n, x in bancos.CATALOGO.items() if n.lower() == banco.lower()), banco)
    with buzon(llave["cuenta"], llave["clave"]) as b:
        for c in b.trozos(b.busca(f"from:({p}) subject:(consumo OR constancia OR transferencia OR pago OR compra) newer_than:180d", 3), "(BODY.PEEK[])"):
            m = email.message_from_bytes(c, policy=email.policy.default)
            parte = m.get_body(preferencelist=("html", "plain"))
            yield email.utils.parseaddr(str(m["From"]))[1], tapa(str(m["Subject"])), tapa(plano(parte.get_content()))[:1800] if parte else ""


def identidad(msgid):
    return "correo-" + hashlib.sha256(msgid.encode()).hexdigest()[:12]


def conecta():
    print("Necesitas una contraseña de aplicación de Google (16 letras): https://myaccount.google.com/apppasswords\n"
          "Se guarda solo en este equipo y solo tu usuario puede leerla. Puedes revocarla ahí mismo cuando quieras.\n")
    cuenta = re.sub(r"[^\w.@+-]", "", input("Tu Gmail: "))
    if not re.fullmatch(r"[^@]+@[^@]+\.\w+", cuenta):
        sys.exit("Ese correo no está completo: tiene que llevar @gmail.com.")
    clave = re.sub(r"[^A-Za-z0-9]", "", getpass.getpass("Contraseña de aplicación (no se ve al escribir): "))  # al pegar pueden colarse signos invisibles
    if len(clave) != 16:
        sys.exit(f"Llegaron {len(clave)} letras y deben ser 16. Pégala con {"clic derecho" if os.name == "nt" else "Ctrl+Shift+V"}.")
    try:
        with Buzon(cuenta, clave) as b:
            n = len(b.busca(f"from:({' OR '.join(lectores.DE)}) newer_than:30d", 9999))
    except imaplib.IMAP4.error as e:
        sys.exit(f"Las 16 letras llegaron, pero Gmail respondió: {str(e.args[0] if e.args else e)[:200]}")
    except OSError as e:
        sys.exit(f"No pude llegar a Gmail ({type(e).__name__}). Revisa tu internet.")
    LLAVE.parent.mkdir(parents=True, exist_ok=True)
    LLAVE.unlink(missing_ok=True)
    with os.fdopen(os.open(LLAVE, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
        json.dump({"cuenta": cuenta, "clave": clave}, f)
    print(f"Listo: veo {n} avisos de bancos del último mes.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")  # Windows usa otra y cambia las tildes
    sys.stderr.reconfigure(encoding="utf8")
    que, llave = sys.argv[1:2], lee_llave()
    if que == ["conectar"]:
        conecta()
    elif que == ["desconectar"]:
        LLAVE.unlink(missing_ok=True)
        print("Borrada de este equipo. Revócala también en https://myaccount.google.com/apppasswords")
    elif que in (["bancos"], ["muestra"]) and not llave:
        sys.exit("Primero conecta tu Gmail: python3 app/correo.py conectar")
    elif que == ["bancos"]:
        L, otros = descubre(llave)
        if "--json" in sys.argv:
            print(json.dumps({"bancos": L, "otros": otros}, ensure_ascii=False, indent=1))
        else:
            for x in L:
                print(f"{x['banco']:20} {x['avisos']:4} avisos de uso  {'se lee solo' if x['lee'] else 'falta lector' if x['usa'] else 'solo publicidad'}  {', '.join(f'·{a} ({b})' for a, b in x['termina'])}")
            print("Otros remitentes que parecen de dinero:", ", ".join(otros) or "ninguno")
    elif que == ["muestra"] and len(sys.argv) > 2:
        for de, asunto, t in muestra(llave, sys.argv[2]):
            print(f"De: {de}\nAsunto: {asunto}\n{t}\n{'-' * 40}")
    else:
        print(__doc__)
