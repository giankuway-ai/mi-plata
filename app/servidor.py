"""Mi plata: tu dinero en una app. Solo escucha en este equipo; el celular entra por Tailscale. Sin dependencias.

Tus datos viven en tu carpeta (perfil.RAIZ), fuera del código, y no salen de este equipo: de internet solo trae los avisos del banco
desde tu Gmail (correo.py), y a tu Claude solo le manda la frase que dictas en «Hablar» (pide.py)."""
import base64
import csv
import gzip
import hashlib
import hmac
import io
import json
import mimetypes
import os
import re
import secrets
import shutil
import subprocess
import sys
import threading
import time
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import aclara  # noqa: E402
import cargar_excel  # noqa: E402
import construir  # noqa: E402
import bancos  # noqa: E402
import bitacora  # noqa: E402
import correo  # noqa: E402
import huella  # noqa: E402
import perfil  # noqa: E402
import pide  # noqa: E402
import plan  # noqa: E402
from plan import ajusta as reparte  # noqa: E402  (aplica_dicho ya usa el nombre `plan`)
import voz  # noqa: E402

WEB = AQUI / "web"
CSP = "default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
GASTOS = {"Co", "Tr", "Ca", "Pa", "Sa", "Fa", "Pe", "Es"}
ELEGIBLES = GASTOS | {"NO"}
MEDIOS = {"efectivo": "efectivo", "otra": "otro medio"}
SIN_NOMBRE = {"Yape sin nombre", "Transferencia a otro banco", "Transferencia a un tercero", "Transferencia sin nombre", "Sin nombre"}
DURA, INTENTOS, ESPERA = 30 * 60, 5, 60
CARPETA = "Por cargar"
REPITE = 3  # días entre un recordatorio y otro, mientras falte algo
CADA = 7  # días entre un Excel y otro: el del BCP trae solo 20 movimientos por cuenta
RITMO = 10 * 60
RARO = 150  # aunque haya regla, pregunta si es mucho más de lo que sueles pagarle
ACLARADO = "Aclarado en la app"


class Mal(ValueError):
    pass


def palabras(t):
    return {p[:3] for p in re.findall(r"[a-záéíóúñ]{3,}", t.lower())} - {"yap", "pli", "bim", "abo", "tda", "tra", "pag", "izi", "dlc"}


def texto_csv(filas, campos):
    s = io.StringIO()
    w = csv.DictWriter(s, fieldnames=campos, lineterminator="\n")
    w.writeheader()
    w.writerows(filas)
    return s.getvalue()


def escribe(ruta, texto):
    if texto is None:
        return ruta.unlink(missing_ok=True)
    tmp = ruta.with_name(ruta.name + ".tmp")
    with open(tmp, "w", newline="", encoding="utf8") as f:
        f.write(texto)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, ruta)


class Datos:
    def __init__(self, raiz, historial=True):
        self.raiz, self.csv, self.pantalla = Path(raiz), Path(raiz) / "datos", Path(raiz) / "pantalla"
        self.historial, self.candado, self.cambios, self.listo = historial, threading.RLock(), [], (None, None)
        self.correo, self.turno = {"activo": False, "hace": None, "mal": ""}, threading.Lock()

    def lee(self, nombre):
        with open(self.csv / nombre, newline="", encoding="utf8") as f:
            r = csv.DictReader(f)
            return list(r), r.fieldnames

    def crudo(self, nombre):
        f = self.csv / nombre
        return f.read_text(encoding="utf8") if f.is_file() else None

    def nota(self, nombre):
        return json.loads(self.crudo(nombre) or "{}")

    def perfil(self):
        return self.nota("perfil.json")

    def desde(self):
        """Desde qué día se leen los avisos del banco."""
        return self.perfil().get("desde") or date.today().replace(day=1).isoformat()

    def cuentas(self):
        return perfil.cuentas(self.csv)

    def fuentes(self):
        """Hasta cuándo llega el Excel de cada cuenta y si ya toca bajar otro (solo si dijiste que los usarás)."""
        c, L = self.nota("cargas.json"), [x for x in self.cuentas() if x.get("excel")] if self.perfil().get("excel") else []
        viejo = min((c.get(x["id"], {}).get("subido", "2000-01-01") for x in L), default="")
        v = self.correos_vistos().values()
        return {"excel": [{"n": x["nombre"], "hasta": c.get(x["id"], {}).get("hasta"), "subido": c.get(x["id"], {}).get("subido"), "empieza": x["excel"][0].capitalize()} for x in L], "dias": (date.today() - date.fromisoformat(viejo)).days if viejo else 0,
                "toca": bool(viejo) and viejo <= (date.today() - timedelta(days=CADA)).isoformat(), "carpeta": {k: len(v) for k, v in self.carpeta().items()},
                "leo": [m.NOMBRE for m in correo.lectores.TODOS], "ruta": str(self.raiz / CARPETA),
                "correo": {**self.correo, "raros": sum(x["r"] in ("raro", "sin firma") for x in v), "quiere": self.perfil().get("correo", True), "sin_cuenta": sorted({self.aviso(x) for x in v if x["r"] == "sin cuenta" and not perfil.ubica(x, self.cuentas())} - set(self.nota("herramientas.json").get("ignora", [])))}}

    @staticmethod
    def aviso(x):
        return x["banco"] + (f" ·{x['ult4']}" if x["ult4"] else "")

    def carpeta(self):
        """Lo que dejaste en «Por cargar», también dentro de otras carpetas."""
        c = self.raiz / CARPETA
        c.mkdir(parents=True, exist_ok=True)
        hay = sorted(f for f in c.rglob("*") if f.is_file() and not f.is_symlink() and f.name[0] not in ".~")
        excel = [f for f in hay if f.suffix.lower() == ".xlsx" and cargar_excel.cuenta_de(f.name, self.cuentas())]
        return {"excel": excel, "otros": [f for f in hay if f not in excel]}

    def guarda(self, f, destino):
        """Saca de «Por cargar» lo que ya se cargó, sin pisar nada."""
        destino.parent.mkdir(parents=True, exist_ok=True)
        n, d = 1, destino
        while d.exists():
            n, d = n + 1, destino.with_stem(f"{destino.stem} ({n + 1})")
        f.rename(d)

    def carga_excel(self):
        """Los Excel de la carpeta. Devuelve (cargados, problemas)."""
        van, mal = [], []
        for f in self.carpeta()["excel"]:
            try:
                if f.stat().st_size > 1_000_000:
                    raise Mal("es demasiado grande")
                van.append(self.sube_excel(f.name, f.read_bytes()))
                self.guarda(f, self.raiz / "cargados" / date.today().isoformat() / f.name)
            except (Mal, construir.Error) as e:
                mal.append(f"{f.name}: {e if isinstance(e, Mal) else 'no cuadra con tus datos'}")
        return van, mal

    def actualiza(self):
        """Todo lo que entra, con un botón: el correo y los Excel de la carpeta."""
        van, mal = self.carga_excel()
        return {"excel": van, "mal": mal, "gastos": self.revisa_correo(), "otros": [f.name for f in self.carpeta()["otros"]]}

    def revisado(self):
        f = self.raiz / ".revisado"
        return f.read_text(encoding="utf8").strip() if f.is_file() else ""

    def marca_revision(self, dia=None):
        escribe(self.raiz / ".revisado", dia or date.today().isoformat())

    def toca_revision(self):
        """De sábado a lunes, hasta que la haces."""
        hoy = date.today()
        pasaron = (hoy.weekday() - 5) % 7
        return pasaron <= 2 and self.revisado() < (hoy - timedelta(days=pasaron)).isoformat()

    def herramientas(self, movs, manuales):
        """Tus cuentas, tarjetas y billeteras, con su último uso según lo cargado."""
        L = self.nota("herramientas.json").get("lista", [])
        for x in L:
            b = x.get("busca") or {}
            r = [(m["fecha"], Decimal(m["monto"])) for m in movs if m["cuenta"] == b.get("cuenta") or (b.get("texto") and re.search(b["texto"], m["descripcion"]))]
            r += [(m["fecha"], -Decimal(m["monto"])) for m in manuales if b.get("mano") and b["mano"] in m["nota"]]
            x |= {"n_mov": len(r), "ultimo": max((f for f, _ in r), default="")}
            if b.get("neto"):  # lo que apartaste ahí menos lo que sacaste
                x["neto"] = float(-sum(v for _, v in r))
        return L

    def cambia_herramienta(self, p):
        """Dices si usas una que encontré, o agregas otra."""
        with self.candado:
            d = self.nota("herramientas.json")
            L = d.setdefault("lista", [])
            if "avisos" in p:  # de qué cuenta son los avisos que no supe ubicar
                a, x = str(p["avisos"]), next((x for x in L if x["id"] == p.get("id")), None)
                if a not in self.fuentes()["correo"]["sin_cuenta"] or (p.get("id") and not x):
                    raise Mal("La lista cambió: vuelve a abrirla.")
                b, _, n = a.partition(" ·")
                if not x:
                    d.setdefault("ignora", []).append(a)
                elif n:
                    x.setdefault("termina", []).append(n)
                else:
                    x.setdefault("sin_numero", []).append(b)
                if x and x.get("banco") != b and b not in x.get("recibe", []):
                    x.setdefault("recibe", []).append(b)
            elif "id" in p:
                x = next((x for x in L if x["id"] == p["id"]), None)
                if not x or p.get("uso") not in ("si", "no"):
                    raise Mal("Esa ya no está.")
                x["uso"] = p["uso"]
            else:
                n = " ".join(str(p.get("nombre") or "").split())[:40]
                if not n or p.get("tipo") not in ("cuenta", "credito", "otra"):
                    raise Mal("Escribe cómo se llama.")
                if any(x["nombre"].lower() == n.lower() for x in L):
                    raise Mal("Esa ya está en la lista.")
                L.append(self.cuenta_nueva(n, p["tipo"]))
            self.cambia({"herramientas.json": self.json(d)}, "tus cuentas y tarjetas")

    @staticmethod
    def cuenta_nueva(nombre, tipo, **mas):
        """Una entrada de herramientas.json. El banco sale del nombre; si tiene lector, sus avisos ya entran solos."""
        i, b = "c-" + secrets.token_hex(4), mas.pop("banco", "") or bancos.de(nombre)
        x = {"id": i, "nombre": nombre, "tipo": tipo, "uso": "si", "banco": b, "termina": [], "recibe": [], "busca": {"cuenta": i}, "entra": "Avisos por correo" if b in {m.NOMBRE for m in correo.lectores.TODOS} else ""}
        return x | ({"debe": nombre} if tipo == "credito" else {}) | mas

    def descubre(self, trae=correo.descubre, lee_llave=correo.lee_llave):
        """Una vez al mes mira qué bancos te escriben y agrega los que no tenías, para que digas si los usas."""
        v = self.nota("descubierto.json")
        llave = lee_llave()
        if not llave or not self.perfil() or v.get("dia", "") > (date.today() - timedelta(days=30)).isoformat():
            return []
        hallados, _ = trae(llave)
        with self.candado:
            d = self.nota("herramientas.json")
            L = d.setdefault("lista", [])
            ya = {b for x in L for b in [x.get("banco"), *x.get("recibe", [])]} | set(v.get("vistos", []))
            nuevos = [x for x in hallados if x["usa"] and x["banco"] not in ya]
            L += [self.cuenta_nueva(x["banco"], "cuenta") | {"uso": "", "nota": f"Te mandó {x['avisos']} avisos en el último año"} for x in nuevos]
            self.aplica({"herramientas.json": self.json(d), "descubierto.json": self.json({"dia": date.today().isoformat(), "vistos": sorted({x["banco"] for x in hallados} | set(v.get("vistos", [])))})}, "bancos encontrados")
        return [x["banco"] for x in nuevos]

    # ---------- «dile qué cambiar»: lo que dictas, con Claude Haiku ----------
    def dicta(self, p, oye=voz.texto, entiende=pide.entiende):
        """Con audio devuelve el texto; con texto, los cambios que propone. No guarda nada.

        `modo` lo elige la persona: "corrige" cambia datos y no guarda hora ni lugar; "bitacora" solo anota lo que hace o gasta."""
        modo = "bitacora" if p.get("modo") == "bitacora" else "corrige"
        if "b64" in p:
            try:
                t = oye(base64.b64decode(p["b64"], validate=True), ", ".join(x["nombre"] for x in self.cuentas())[:150])
            except voz.Falla as e:
                raise Mal(str(e)) from None
            if not t:
                raise Mal("No se oyó nada. Prueba otra vez o escríbelo.")
            return {"texto": t[:600]}
        t = " ".join(str(p["texto"]).split())[:600]
        if not t:
            raise Mal("Dime qué cambio.")
        H, viene = self.nota("herramientas.json").get("lista", []), self.tablero()["viene"]
        try:
            L, no = entiende(t, {x["id"]: x["nombre"] for x in H if x["tipo"] != "credito"}, {x["id"]: x["nombre"] for x in H if x["tipo"] == "credito"}, [v["nombre"] for v in viene], modo=modo)
        except pide.Mal as e:
            raise Mal(str(e)) from None
        van, dudas = [], [no] if no else []
        for c in L:
            try:
                de_nota = c.get("t") == "bitacora" or c.get("t") == "gasto" and c.get("medio") == "banco"
                if modo == "bitacora" and c.get("t") not in ("bitacora", "gasto"):
                    raise Mal("Eso cambia tus datos. Tócalo arriba, en «Corregir», y lo vuelvo a leer.")
                if modo == "corrige" and de_nota:
                    raise Mal("Eso es para tu bitácora. Toca «Bitácora» arriba y se guarda con su hora.")
                if modo == "corrige" and c.get("t") == "gasto":
                    c = c | {"ahora": False}
                if c.get("t") == "pago":  # Haiku usa el número de la lista; desde aquí manda el nombre
                    n = int(c.get("pago") or 0)
                    if not 1 <= n <= len(viene):
                        raise Mal("No sé qué pago es ese.")
                    c = c | {"pago": viene[n - 1]["nombre"], "cuenta": c.get("cuenta") or ("" if any(y.get("t") == "saldo" for y in L) else self.perfil().get("principal", ""))}
                van += self.comprueba(c)
            except Mal as e:
                dudas.append(str(e))
            except (KeyError, TypeError, ValueError, ArithmeticError):
                dudas.append("Una parte no la entendí.")
        return {"texto": t, "cambios": van, "dudas": list(dict.fromkeys(dudas)), "de": [[x["id"], x["nombre"]] for x in H if x["tipo"] == "cuenta" and x.get("saldo")]}

    def tablero(self):
        return json.loads((self.pantalla / "tablero.json").read_text(encoding="utf8"))

    def comprueba(self, c):
        """El cambio limpio y en palabras (`que`, `como`). Se usa al proponer y otra vez al guardar."""
        def monto(v, cero=False):
            x = Decimal(str(v)).quantize(Decimal("0.01"))
            if not x.is_finite() or not (0 if cero else Decimal("0.01")) <= x < 1_000_000:
                raise Mal("Ese monto no parece correcto.")
            return float(x)

        def sol(v):
            return f"S/ {v:,.2f}"

        def nombre(v):
            n = construir.limpio(str(v or ""))[:60]
            if not n:
                raise Mal("Falta decir qué es.")
            return n[0].upper() + n[1:]
        t, T, H = c.get("t"), self.tablero(), {x["id"]: x for x in self.nota("herramientas.json").get("lista", [])}
        x = H.get(c.get("cuenta") or c.get("tarjeta"))
        if t == "saldo":
            if not x or x["tipo"] == "credito":
                raise Mal("No sé de qué cuenta es ese saldo.")
            m, hay = monto(c["monto"], True), next((y[2] for y in T["cuentas"]["propias"] + T["cuentas"]["ajenas"] if y[0] == x.get("saldo")), x.get("monto"))
            return [{"t": t, "cuenta": x["id"], "monto": m, "que": x["nombre"], "como": f"Saldo: {sol(hay) if hay is not None else 'sin registrar'} → {sol(m)}"}]
        if t == "deuda":
            if not x or x["tipo"] != "credito":
                raise Mal("No sé de qué tarjeta es esa deuda.")
            m, hay = monto(c["monto"], True), -sum(v["monto"] for v in self.deudas_de(T, x))
            return [{"t": t, "tarjeta": x["id"], "monto": m, "que": x["nombre"], "como": f"Debes: {sol(hay) if x.get('debe') else 'sin registrar'} → {sol(m)}"}]
        if t == "pago":
            v = next((v for v in T["viene"] if v["nombre"] == c.get("pago")), None)
            if not v:
                raise Mal("Ese pago ya no está en lo que viene.")
            if x and not x.get("saldo"):
                x = None
            m = monto(c["monto"]) if c.get("monto") else round(abs(v["monto"]), 2)
            return [{"t": t, "pago": v["nombre"], "monto": m, "cuenta": x["id"] if x else "", "entra": v["monto"] > 0, "que": v["nombre"], "como": f"Ya lo {'cobraste' if v['monto'] > 0 else 'pagaste'}: {sol(m)}. Sale de «Lo que viene»"}]
        if t == "nuevo":
            m, n, f = monto(c["monto"]), nombre(c.get("nombre")), date.fromisoformat(c["fecha"]).isoformat() if c.get("fecha") else ""
            if f and not date.today().isoformat() <= f <= max(T["proyeccion"]) + "-31":
                raise Mal(f"No puedo poner «{n}» en esa fecha.")
            cobra = c.get("que") == "cobrar"  # al guardar vuelve con el nombre en `que`: manda `cobra`
            cobra = c["cobra"] if "cobra" in c else cobra
            return [{"t": t, "cobra": bool(cobra), "nombre": n, "monto": m, "fecha": f, "deuda": bool(c.get("deuda")) and not cobra, "que": n, "como": f"Por {'cobrar' if cobra else 'pagar'}: {sol(m)}, {'el ' + self.corta(f) if f else 'sin fecha'}"}]
        if t == "ingreso":
            m, n = monto(c["monto"]), nombre(c.get("nombre"))
            x = x if x and x.get("saldo") and x["tipo"] == "cuenta" else None
            return [{"t": t, "nombre": n, "monto": m, "cuenta": x["id"] if x else "", "entra": True, "que": n, "como": f"Entró: {sol(m)}"}]
        if t == "gasto":
            if c.get("medio") == "banco":
                return self.comprueba(c | {"t": "bitacora"})  # llega solo por correo: se anota en la bitácora y se unen
            m, n, f = monto(c["monto"]), nombre(c.get("nombre")), date.fromisoformat(c.get("fecha") or date.today().isoformat())
            if c.get("cat") not in ELEGIBLES - {"NO"} or c.get("medio") not in MEDIOS or not date.today() - timedelta(days=400) <= f <= date.today():
                raise Mal(f"No supe cómo anotar «{n}».")
            return [{"t": t, "nombre": n, "monto": m, "cat": c["cat"], "fecha": f.isoformat(), "medio": c["medio"], "uid": str(c.get("uid") or secrets.token_hex(8)), **self.cuando(c, f), "que": n, "como": f"Gasto de {sol(m)}, el {self.corta(f.isoformat())}, con {MEDIOS[c['medio']]}"}]
        if t == "bitacora":
            n, f = nombre(c.get("nombre") or c.get("lugar")), date.fromisoformat(c.get("fecha") or date.today().isoformat())
            m, k = monto(c["monto"]) if c.get("monto") else None, self.cuando(c, f)
            if not date.today() - timedelta(days=400) <= f <= date.today():
                raise Mal(f"No supe cuándo fue «{n}».")
            dia = "Ahora" if k["ahora"] else ("Hoy" if f == date.today() else f"El {self.corta(f.isoformat())}") + (f", {k['hora']}" if k["hora"] else "")
            return [{"t": t, "nombre": n, "monto": m, "cat": c["cat"] if c.get("cat") in ELEGIBLES - {"NO"} else "", "fecha": f.isoformat(), **k, "que": n,
                     "como": f"Bitácora: {dia[0].lower() + dia[1:]}{f', {sol(m)}' if m else ''}. Se une solo al gasto que avise el banco"}]
        if t == "categoria":
            if c.get("cat") not in ELEGIBLES:
                raise Mal("No supe en qué categoría va.")
            filas = [r | {"mes": k} for k, d in self.todo()["meses"].items() for r in d["filas"]]
            if c.get("id"):
                L = [r for r in filas if r["id"] == c["id"]]
            else:
                p = palabras(str(c.get("busca") or ""))
                L = [r for r in filas if p and p <= palabras(r["n"]) and r["v"] > 0 and not r["listo"] and (r["c"] == "SC" or "ojo" in r)]
                if not L:  # ya tenía categoría: la más reciente
                    L = sorted((r for r in filas if p and p <= palabras(r["n"]) and r["v"] > 0), key=lambda r: (r["mes"], r["d"]))[-1:]
            if not L:
                raise Mal(f"No encontré una compra de «{nombre(c.get('busca'))}».")
            return [{"t": t, "id": r["id"], "cat": c["cat"], "siempre": bool(c.get("siempre")), "que": r["n"], "como": f"{sol(r['v'])} del {self.corta(r['mes'] + '-' + format(r['d'], '02'))}"} for r in L[-6:]]
        if t == "cuenta" and c.get("uso") in ("si", "no"):
            x = x or next((y for y in H.values() if y["nombre"].lower() == str(c.get("nombre") or "").lower()), None)
            if x:
                return [{"t": t, "cuenta": x["id"], "uso": c["uso"], "que": x["nombre"], "como": "La usas" if c["uso"] == "si" else "Ya no la usas"}]
            n = nombre(c.get("nombre"))[:40]
            if c["uso"] == "si" and c.get("tipo") in ("cuenta", "credito", "otra"):
                return [{"t": t, "cuenta": "", "nombre": n, "tipo": c["tipo"], "uso": "si", "que": n, "como": "Se agrega a tus cuentas y tarjetas"}]
        raise Mal("Una parte no la entendí.")

    @staticmethod
    def cuando(c, f):
        """Si fue ahora mismo (entonces valen la hora y el lugar en que hablaste) o a otra hora, con el sitio que nombraste."""
        h = bitacora.hora(str(c.get("hora") or ""))
        return {"ahora": f == date.today() and not h and c.get("ahora") is not False, "hora": h, "lugar": construir.limpio(str(c.get("lugar") or ""))[:60]}

    @staticmethod
    def corta(f):
        return f"{int(f[8:10])} {'ene feb mar abr may jun jul ago sep oct nov dic'.split()[int(f[5:7]) - 1]}"

    @staticmethod
    def deudas_de(T, x):
        return [v for v in T["viene"] if v.get("deuda") and x.get("debe") and x["debe"] in v["nombre"]]

    def en_bitacora(self, L, m):
        """Las notas nuevas. Un gasto que ya se anota aparte solo entra si fue ahora: su nota guarda la hora y el lugar."""
        t, donde = bitacora.momento(m)
        N = self.nota("bitacora.json").get("notas", [])
        for c in L:
            if c["t"] != "bitacora" and not c["ahora"]:
                continue
            N.append({"id": secrets.token_hex(6), "fecha": f"{t:%Y-%m-%d}" if c["ahora"] else c["fecha"], "hora": f"{t:%H:%M}" if c["ahora"] else c["hora"], "que": c["nombre"], "monto": c["monto"], "cat": c["cat"], "lugar": c["lugar"]}
                     | (donde if donde and c["ahora"] else {}) | ({"uid": c["uid"]} if c["t"] == "gasto" else {}))
        return {"bitacora.json": self.json({"notas": N})}

    def borra_bitacora(self, p):
        """Una nota, o solo los lugares de todas. No pasa por «Deshacer»: lo borrado no queda en ninguna parte."""
        with self.candado:
            N = self.nota("bitacora.json").get("notas", [])
            if p.get("lugares"):
                N = [{k: v for k, v in n.items() if k not in ("lat", "lon", "radio")} for n in N]
            else:
                N = [n for n in N if n["id"] != p["id"]]
            escribe(self.csv / "bitacora.json", self.json({"notas": N}))
            self.cambios = [c for c in self.cambios if "bitacora.json" not in c[1]]

    def aplica_dicho(self, L, m=None):
        """Todo o nada, y se deshace de una vez."""
        if not isinstance(L, list) or not 1 <= len(L) <= 20:
            raise Mal("No hay cambios que guardar.")
        with self.candado:
            L = [x for c in L for x in self.comprueba(c)]
            T, d, hechos = self.tablero(), self.nota("herramientas.json"), 0
            H, C, P = {x["id"]: x for x in d.get("lista", [])}, T["cuentas"], T["proyeccion"]
            mes, hoy = min(P), date.today().isoformat()
            total = lambda: sum(y[2] for y in C["propias"]) + sum(v["monto"] for v in T["viene"])
            antes, plan = total(), 0

            def mueve(ident, monto, pon=False):
                x = H[ident]
                if x.get("aparte") or (not x.get("saldo") and x["tipo"] != "cuenta"):
                    x |= {"monto": monto, "al": hoy}
                    return
                if not x.get("saldo"):  # primera vez que dices cuánto hay: desde ahora se suma
                    x["saldo"] = x["nombre"].split(" (")[0]
                    C["propias"].append([x["saldo"], "", 0])
                y = next(y for y in C["propias"] + C["ajenas"] if y[0] == x["saldo"])
                y[2] = round(monto if pon else y[2] + monto, 2)
                if pon:
                    C["fechas"][x["saldo"]] = hoy

            def en_plan(cuando, nombre, monto, deuda=0):
                P[cuando]["entra" if monto > 0 else "sale"].append([nombre, abs(monto), deuda] if deuda else [nombre, abs(monto)])
            for c in sorted(L, key=lambda c: c["t"] == "saldo"):  # el saldo que dices manda sobre lo que se suma o resta
                if c["t"] == "saldo":
                    mueve(c["cuenta"], c["monto"], True)
                elif c["t"] == "deuda":
                    x = H[c["tarjeta"]]
                    x.setdefault("debe", x["nombre"])
                    V, falta, hay = self.deudas_de(T, x), c["monto"], -sum(v["monto"] for v in self.deudas_de(T, x))
                    if not V and falta:
                        T["viene"].append({"cuando": "Falta la fecha", "nombre": f"Tarjeta {x['nombre']}", "monto": -falta, "deuda": 1, "m": mes})
                    for i, v in enumerate(V):
                        q = falta if i == len(V) - 1 else min(falta, -v["monto"])
                        v["monto"], falta = -round(q, 2), round(falta - q, 2)
                    T["viene"] = [v for v in T["viene"] if v["monto"]]
                    if c["monto"] > hay:
                        en_plan(mes, f"Tarjeta {x['nombre']}: más deuda" if V else f"Tarjeta {x['nombre']}", -round(c["monto"] - hay, 2), 1)
                        plan -= round(c["monto"] - hay, 2)
                elif c["t"] == "pago":
                    v = next(v for v in T["viene"] if v["nombre"] == c["pago"])
                    T["viene"].remove(v)
                    if c["cuenta"]:
                        mueve(c["cuenta"], c["monto"] if c["entra"] else -c["monto"])
                    if c["entra"]:
                        T["ingresos"].setdefault(hoy[:7], []).append([c["pago"], c["monto"]])
                elif c["t"] == "ingreso":
                    T["ingresos"].setdefault(hoy[:7], []).append([c["nombre"], c["monto"]])
                    if c["cuenta"]:
                        mueve(c["cuenta"], c["monto"])
                elif c["t"] == "nuevo":
                    m, cuando = c["monto"] if c["cobra"] else -c["monto"], max(mes, c["fecha"][:7] or mes)
                    este = bool(c["fecha"]) and c["fecha"][:7] <= T["mes"]  # de este mes: el plan empieza en el próximo
                    if not este:
                        en_plan(cuando, c["nombre"], m, int(c["deuda"]))
                    if cuando == mes:  # «Lo que viene» llega hasta el primer mes del plan; lo demás se ve en el mes por mes
                        v = {"cuando": self.corta(c["fecha"]) if c["fecha"] else "Falta la fecha", "nombre": c["nombre"], "monto": m, "m": T["mes"] if este else mes} | ({"fecha": c["fecha"]} if c["fecha"] else {}) | ({"deuda": 1} if c["deuda"] else {})
                        i = next((i for i, y in enumerate(T["viene"]) if c["fecha"] and y.get("fecha", "") > c["fecha"]), len(T["viene"]))
                        T["viene"].insert(i, v)
                        plan += 0 if este else m
                elif c["t"] == "cuenta":
                    if c["cuenta"]:
                        H[c["cuenta"]]["uso"] = c["uso"]
                    else:
                        d.setdefault("lista", []).append(self.cuenta_nueva(c["nombre"], c["tipo"]))
            if any(c["t"] == "saldo" for c in L):
                reparte(T)
            # el plan mes a mes parte de lo que tienes: así sigue cerrando igual que «Lo que viene»
            P[mes]["inicia"] = round(P[mes]["inicia"] + total() - antes - plan, 2)
            C["al"] = self.corta(min(C["fechas"].get(y[0], hoy) for y in C["propias"]) if C["propias"] else hoy)
            pasos = [lambda: self.cambia({"../pantalla/tablero.json": json.dumps(T, ensure_ascii=False, indent=1) + "\n", "herramientas.json": self.json(d)}, "lo que dictaste")] if any(c["t"] not in ("gasto", "categoria", "bitacora") for c in L) else []
            pasos += [lambda c=c: self.anota({"uid": c["uid"], "cat": c["cat"], "con": c["medio"], "monto": c["monto"], "fecha": c["fecha"], "nombre": c["nombre"]}) for c in L if c["t"] == "gasto"]
            pasos += [lambda c=c: self.clasifica({"id": c["id"], "cat": c["cat"]} | ({"siempre": True} if c["siempre"] else {})) for c in L if c["t"] == "categoria"]
            if any(c["t"] == "bitacora" or c["t"] == "gasto" and c["ahora"] for c in L):
                pasos.append(lambda: self.cambia(self.en_bitacora([c for c in L if c["t"] in ("bitacora", "gasto")], m), "bitácora"))
            viejos, juntos = self.cambios, []
            try:
                for f in pasos:
                    self.cambios = []
                    try:
                        f()
                    except Mal as e:  # dos compras del mismo sitio: la regla de la primera ya vale para la otra
                        if "ya hay una regla" not in str(e):
                            raise
                    juntos += self.cambios
            except Exception:
                for a, _ in reversed(juntos):
                    self.aplica(a, "deshace")
                self.cambios = viejos
                raise
            a, puso = {}, {}
            for x, y in juntos:  # un solo «Deshacer» para todo
                a, puso = x | a, puso | y
            self.cambios = [*viejos[-19:], (a, puso)] if juntos else viejos

    def falta(self):
        """Lo que hay que bajar del banco, en una línea; vacío si nada."""
        return "Excel del BCP." if self.fuentes()["toca"] else ""

    def recuerda(self, avisa=subprocess.run):
        """Un solo aviso con todo lo que falta. Se repite cada pocos días hasta que lo cargues."""
        que, f, hoy = self.falta(), self.raiz / ".avisado", date.today()
        antes = json.loads(f.read_text(encoding="utf8")) if f.is_file() else {}
        if not que or not 9 <= time.localtime().tm_hour < 22 or (antes.get("que") == que and (hoy - date.fromisoformat(antes["dia"])).days < REPITE):
            return False
        try:
            avisa(["notify-send", "-a", "Mi plata", "Mi plata: toca cargar datos", f"{que} Déjalos en «{CARPETA}», en {self.raiz}, y toca Actualizar."], timeout=5, capture_output=True)
        except (OSError, subprocess.SubprocessError):
            pass
        escribe(f, json.dumps({"dia": hoy.isoformat(), "que": que}, ensure_ascii=False))
        return True

    def todo(self):
        """Lo calcula solo si algún archivo cambió, también si cambió por fuera de la app."""
        with self.candado:
            if not (self.csv / "perfil.json").is_file():
                raise Mal("Todavía no está lista. Abre Claude Code en la carpeta del programa y escribe /empezar.")
            T = self.tablero()
            if plan.avanza(T, self.perfil()):  # empezó otro mes
                escribe(self.pantalla / "tablero.json", json.dumps(T, ensure_ascii=False, indent=1) + "\n")
                self.cambios = []
            sello = [date.today().isoformat()] + [(f.name, s.st_mtime_ns, s.st_size) for f in [*sorted(self.csv.glob("*.csv")), *sorted(self.csv.glob("*.json")), self.pantalla / "tablero.json"] for s in [f.stat()]]
            if self.listo[0] != sello:
                self.listo = (sello, self.calcula())
            return self.listo[1] | {"deshacer": bool(self.cambios), "fuentes": self.fuentes(), "voz": voz.lista(), "revision": {"toca": self.toca_revision()}}

    def calcula(self):
        with self.candado:
            meses, filas, fuera = construir.construir(self.csv)
            tablero = json.loads((self.pantalla / "tablero.json").read_text(encoding="utf8"))
            salen, nombres = {}, {x["id"]: x["nombre"] for x in self.nota("herramientas.json").get("lista", [])}
            for mes, d in meses.items():
                salen[mes] = {"clasificado": d["clasificado"], "nota": d["nota"], "filas": [self.fila(r, nombres) for r in filas[mes]],
                              "no": [self.fila(r | {"cat": "NO", "marca": ""}, nombres) for r in fuera if r["fecha"][:7] == mes and r["correccion"] and r["monto"] > 0]}
            self.sospecha(filas, salen)
            notas = self.con_hora(filas, salen)
            return {"tablero": tablero, "meses": salen, "herramientas": self.herramientas(construir.cargar_movimientos(self.csv), self.lee("manuales.csv")[0]), "mapa": self.mapa(tablero, filas), "bitacora": notas}

    def con_hora(self, filas, salen):
        """Pone en cada gasto su hora (`h`: la del aviso del banco o la de tu nota) y devuelve las notas con el gasto al que se unieron."""
        mano = {f["nota"]: f"manual-{i}" for i, f in enumerate(self.lee("manuales.csv")[0], 2)}
        horas = {mano.get(v["mov"][5:], "") if v["mov"].startswith("mano:") else v["mov"]: v["hora"] for v in self.correos_vistos().values() if v.get("mov") and v.get("hora")}
        notas = self.nota("bitacora.json").get("notas", [])
        G = [{"id": r["id"], "fecha": r["fecha"], "hora": horas.get(r["id"], ""), "monto": float(r["bruto"])} for f in filas.values() for r in f if r["origen"] == "banco" and r["monto"] > 0]
        van = bitacora.cruza([n for n in notas if not n.get("uid")], G)
        van |= {n["id"]: i for n in notas if n.get("uid") for t, i in mano.items() if n["uid"] in t}
        de = {van[n["id"]]: n for n in notas if n["id"] in van}
        for mes in salen.values():
            for x in mes["filas"] + mes["no"]:
                n = de.get(x["id"])
                if h := horas.get(x["id"]) or (n or {}).get("hora"):
                    x["h"] = h
                if n:
                    x["b"] = n["id"]
                    if n["cat"] and x["c"] == "SC":
                        x["ideas"] = [{"cat": n["cat"], "t": "", "por": f"lo dijiste a las {n['hora']}" if n["hora"] else "lo dijiste al hablar"}, *x.get("ideas", [])]
        return [n | {"mov": van.get(n["id"], "")} for n in sorted(notas, key=lambda n: (n["fecha"], n["hora"]), reverse=True)]

    def ingesta(self, fuente, desde, hasta, nuevos, quitados=0):
        """El registro de cargas con una línea más."""
        antes = self.crudo("ingestas.csv") or "cuando,fuente,desde,hasta,nuevos,quitados\n"
        return antes + f"{datetime.now():%Y-%m-%d %H:%M},{fuente},{desde},{hasta},{nuevos},{quitados}\n"

    def mapa(self, tablero, filas):
        """Qué entra, qué se hace con eso y cuándo llegó cada cosa."""
        movs, curso, mano = self.lee("movimientos.csv")[0], self.lee("en_curso.csv")[0], self.lee("manuales.csv")[0]
        registro = list(csv.DictReader(io.StringIO(self.crudo("ingestas.csv") or "")))
        gastos = [r for f in filas.values() for r in f]
        return {"registro": registro[::-1][:30], "mano": len(mano), "saldos": tablero["cuentas"]["al"], "movs": len(movs) + len(curso), "gastos": len(gastos), "reglas": len(self.lee("reglas.csv")[0]),
                "sc": sum(r["cat"] == "SC" for r in gastos), "meses": len(filas), "por_correo": sum(m["id"].startswith("correo-") for m in curso)}

    def sospecha(self, filas, salen):
        """Marca lo inusual (`ojo`: lo máximo que le habías pagado), lo del mismo día con la misma persona (`junto`) y qué podría ser (`ideas`)."""
        todas, grupos = {r["id"]: r for f in filas.values() for r in f}, {}
        for r in todas.values():
            if r["origen"] == "banco" and r["monto"] > 0:
                grupos.setdefault(r["nombre"], []).append(r)
        abonos = [m for m in construir.cargar_movimientos(self.csv) if Decimal(m["monto_pen"]) > 0 and not m["descripcion"].startswith("HABERES")]
        dia = date.fromisoformat
        for x in (x for m in salen.values() for x in m["filas"]):
            r = todas[x["id"]]
            if r["origen"] != "banco" or r["correccion"] or r["monto"] <= 0:
                continue
            otras = [o for o in grupos[r["nombre"]] if o["id"] != r["id"]]
            antes = max((o["monto"] for o in otras if o["fecha"] < r["fecha"]), default=0)
            if r["regla"] and otras and r["monto"] >= RARO and r["monto"] > antes * Decimal("1.5"):
                x["ojo"] = float(antes)
            if x["c"] != "SC" and "ojo" not in x:
                continue
            junto = [] if x["vago"] else [o for o in otras if o["fecha"] == r["fecha"] and o["desc"] == r["desc"] and not o["correccion"]]
            x["junto"] = [{"id": o["id"], "v": float(o["monto"])} for o in junto]
            montos = {r["bruto"], r["bruto"] + sum(o["bruto"] for o in junto)}
            entro = next((m for m in abonos if Decimal(m["monto_pen"]) in montos and abs((dia(m["fecha"]) - dia(r["fecha"])).days) <= 3), None) if r["monto"] >= 50 else None
            ideas = [{"cat": "NO", "t": "Solo pasó por mi cuenta", "por": f"Entró S/ {Decimal(entro['monto_pen']):,.2f} el día {int(entro['fecha'][8:])}" if entro else ""}]
            if "ojo" in x:
                ideas.append({"cat": x["c"], "t": "", "por": "como siempre"})
            ideas.append({"cat": "NO", "t": "Me lo van a devolver", "por": ""})
            persona = x["vago"] or re.search(r"^(Yape |PLIN-)|\(transferencia\)", r["desc"])
            x["ideas"] = ideas if entro or (persona and r["monto"] >= 100) else []

    def fila(self, r, nombres):
        c = r.get("correccion")
        return {"id": r["id"], "d": int(r["fecha"][8:]), "n": r["nombre"], "v": float(r["monto"]), "c": r["cat"], "marca": r["marca"],
                "de": ("Anotado a mano" if r["cuenta"] == "manual" else nombres.get(r["cuenta"], "Otra cuenta")) + (" · por correo" if r["id"].startswith("correo-") else ""),
                "regla": bool(r["regla"]), "vago": r["nombre"] in SIN_NOMBRE, "listo": bool(c and "no volver a preguntar" in c["nota"]),
                "dijo": c["nota"].partition("): ")[2] if c and c["nota"].startswith(ACLARADO) else ""}

    def aplica(self, nuevos, que):
        """Escribe, comprueba que todo siga cuadrando y, si no, vuelve atrás."""
        antes = {n: self.crudo(n) for n in nuevos}
        self.copia()
        try:
            for n, t in nuevos.items():
                escribe(self.csv / n, t)
            construir.construir(self.csv)
        except Exception:
            for n, t in antes.items():
                escribe(self.csv / n, t)
            raise
        return antes

    def copia(self):
        """Antes del primer cambio del día guarda cómo estaba todo. Se quedan las últimas 14."""
        d = self.raiz / "copias" / date.today().isoformat()
        if not self.historial or d.exists():
            return
        try:
            shutil.copytree(self.csv, d / "datos", ignore=shutil.ignore_patterns("bitacora.json"))  # lo que borras de tu bitácora no queda en ninguna copia
            shutil.copytree(self.pantalla, d / "pantalla")
            for v in sorted(d.parent.glob("20??-??-??"))[:-14]:
                shutil.rmtree(v)
        except OSError as e:
            print(f"no se pudo guardar la copia ({type(e).__name__})", file=sys.stderr, flush=True)

    def cambia(self, nuevos, que):
        antes = self.aplica(nuevos, que)
        self.cambios = [*self.cambios[-19:], (antes, nuevos)]

    def clasifica(self, p):
        cat, siempre, unica = p["cat"], bool(p.get("siempre")), bool(p.get("unica"))
        if cat not in ELEGIBLES:
            raise Mal("categoría desconocida")
        marca, hoy = "x" if unica else "", date.today().isoformat()
        dijo, mio = construir.limpio(str(p.get("nota") or ""))[:400], p.get("mio")
        try:
            mio = None if mio is None or cat == "NO" else Decimal(str(mio)).quantize(Decimal("0.01"))
        except InvalidOperation:
            raise Mal("no entendí cuánto es tuyo") from None
        with self.candado:
            if str(p["id"]).startswith("manual-"):
                return self.clasifica_manual(p, cat, marca)
            movs = {m["id"]: m for m in construir.cargar_movimientos(self.csv)}
            m = movs.get(p["id"])
            if not m:
                raise Mal("esa compra ya no está")
            filas, campos = self.lee("correcciones.csv")
            suyas = [c for c in filas if c["id"] == m["id"]]
            if len(suyas) > 1 or (suyas and suyas[0]["monto_propio"] and not suyas[0]["nota"].startswith(ACLARADO)):
                raise Mal("esta compra está repartida: se cambia a mano")
            if mio is not None and not (mio.is_finite() and 0 < mio < -Decimal(m["monto_pen"])):
                raise Mal("tu parte debe ser menor que el total")
            if siempre:
                reglas = construir.cargar_reglas(self.csv)
                if suyas or construir.buscar_regla(reglas, m["descripcion"], m["cuenta"], Decimal(m["monto_pen"]), m["fecha"]):
                    raise Mal("ya hay una regla para este comercio")
                if construir.nombre_visible(m["descripcion"]) in SIN_NOMBRE:
                    raise Mal("sin nombre no se puede recordar")
                rs, cr = self.lee("reglas.csv")
                rs.append({**dict.fromkeys(cr, ""), "orden": max((int(r["orden"]) for r in rs), default=0) + 10, "patron": f"^{re.escape(m['descripcion'])}$",
                           "categoria": cat, "nombre": construir.nombre_visible(m["descripcion"]), "marca": marca, "nota": f"Elegido en la app ({hoy})"})
                return self.cambia({"reglas.csv": texto_csv(rs, cr)}, "regla nueva")
            nota = f"{ACLARADO} ({hoy}): {dijo or 'con un toque'}" if dijo or mio is not None else ""
            if suyas:
                suyas[0].update(categoria=cat, marca=marca, nota=nota or f"Cambiado en la app ({hoy})", monto_propio=mio or "")
            else:
                ya, junto = {c["id"] for c in filas}, [movs.get(i) for i in p.get("tambien") or []]
                if any(not o or o["id"] in ya or (o["fecha"], o["descripcion"]) != (m["fecha"], m["descripcion"]) for o in junto):
                    raise Mal("la lista cambió: vuelve a abrirla")
                filas += [{"id": o["id"], "fecha": o["fecha"], "cuenta": o["cuenta"], "monto": o["monto"], "categoria": cat, "monto_propio": (mio or "") if o is m else "",
                           "nombre": "", "marca": marca, "nota": nota or f"Clasificado en la app ({hoy})"} for o in [m, *junto]]
            self.cambia({"correcciones.csv": texto_csv(filas, campos)}, "clasifica una compra")

    def explica(self, p, oye=voz.texto):
        """Lo que dices (audio) o escribes de un movimiento, y qué propone hacer con él. No guarda nada: eso lo confirma `clasifica`."""
        x = next((x for m in self.todo()["meses"].values() for x in m["filas"] + m["no"] if x["id"] == p["id"]), None)
        if not x:
            raise Mal("esa compra ya no está")
        if "b64" in p:
            try:
                t = oye(base64.b64decode(p["b64"], validate=True), "" if x["vago"] else x["n"].split()[0].capitalize())
            except voz.Falla as e:
                raise Mal(str(e)) from None
            if not t:
                raise Mal("No se oyó nada. Prueba otra vez o escríbelo.")
        else:
            t = str(p["texto"])
        t = construir.limpio(t)[:400]
        return {"texto": t, **aclara.entiende(t, x["v"])}

    def clasifica_manual(self, p, cat, marca):
        filas, campos = self.lee("manuales.csv")
        i = int(p["id"][7:]) - 2
        if not 0 <= i < len(filas) or abs(float(filas[i]["monto"]) - float(p["v"])) > .005 or int(filas[i]["fecha"][8:]) != int(p["d"]):
            raise Mal("la lista cambió: vuelve a abrirla")
        filas[i].update(categoria=cat, marca=marca)
        self.cambia({"manuales.csv": texto_csv(filas, campos)}, "clasifica una anotación")

    def anota(self, p):
        uid, cat, con = str(p["uid"]), p["cat"], p["con"]
        if not re.fullmatch(r"[a-z0-9]{8,32}", uid) or cat not in ELEGIBLES - {"NO"} or con not in MEDIOS:
            raise Mal("faltan datos")
        try:
            monto = Decimal(str(p["monto"])).quantize(Decimal("0.01"))
        except InvalidOperation:
            raise Mal("monto inválido") from None
        fecha = date.fromisoformat(p["fecha"])
        nombre = construir.limpio(str(p["nombre"]))[:60]
        if not monto.is_finite() or not Decimal(0) < monto < Decimal(100000) or not nombre:
            raise Mal("falta el monto o qué fue")
        if not date.today() - timedelta(days=400) <= fecha <= date.today() + timedelta(days=1):
            raise Mal("revisa la fecha")
        with self.candado:
            filas, campos = self.lee("manuales.csv")
            if any(uid in f["nota"] for f in filas):  # el celular reintentó algo que ya había llegado
                return
            filas.append({**dict.fromkeys(campos, ""), "fecha": fecha.isoformat(), "comercio": nombre, "monto": f"{monto}", "categoria": cat,
                          "marca": "x" if p.get("unica") else "", "nota": f"Anotado en la app; pagado con {MEDIOS[con]} [{uid}]"})
            self.cambia({"manuales.csv": texto_csv(filas, campos)}, "anota un gasto")

    # ---------- Excel y correos: dos fuentes para los mismos movimientos ----------
    def correos_vistos(self):
        return self.nota("correos.json")

    def correos_leidos(self):
        """Los ya leídos y cuántos hay que volver a leer: los que perdieron su movimiento y los que ya sabemos de qué cuenta son."""
        v, C = self.correos_vistos(), self.cuentas()
        hay = {m["id"] for m in construir.cargar_movimientos(self.csv)}
        quedan = {k: x for k, x in v.items() if (x["mov"] in hay if x["r"] == "nuevo" else not perfil.ubica(x, C) if x["r"] == "sin cuenta" else True)}
        return quedan, len(v) - len(quedan)

    def sin_hora(self):
        """Avisos leídos antes de que la app guardara la hora: se leen una vez más."""
        return {k for k, x in self.correos_leidos()[0].items() if x.get("mov") and "hora" not in x}

    @staticmethod
    def json(d):
        return json.dumps(d, ensure_ascii=False, indent=0, sort_keys=True) + "\n"

    def sube_excel(self, nombre, contenido):
        c = cargar_excel.cuenta_de(nombre, self.cuentas())
        if not c:
            como = ", ".join(x["excel"][0].capitalize() for x in self.cuentas() if x.get("excel"))
            raise Mal(f"No sé de qué cuenta es «{nombre[:40]}». " + (f"El nombre debe empezar con: {como}." if como else "Ninguna de tus cuentas recibe Excel."))
        cuenta, suyo = c["id"], c["nombre"]
        try:
            filas, desde, hasta = cargar_excel.lee_excel(contenido, c["tipo"] == "credito")
        except cargar_excel.Malo as e:
            raise Mal(f"{suyo}: {e}") from None
        if hasta > (date.today() + timedelta(days=1)).isoformat():
            raise Mal(f"{suyo}: trae fechas del futuro")
        with self.candado:
            curso = self.lee("en_curso.csv")[0]
            nuevo, entran, sobran = cargar_excel.incorpora(filas, desde, hasta, cuenta, self.lee("movimientos.csv")[0], curso, cargar_excel.cambio(self.csv))
            cargas, vistos = self.nota("cargas.json"), self.correos_vistos()
            antes = cargas.get(cuenta, {}).get("hasta")
            cargas[cuenta] = {"subido": date.today().isoformat(), "hasta": max(hasta, antes or hasta)}
            cambia = {"en_curso.csv": texto_csv(nuevo, cargar_excel.CAMPOS), "cargas.json": self.json(cargas),
                      "ingestas.csv": self.ingesta(f"Excel de {suyo}", desde, hasta, entran, len(sobran))}
            if sobran:
                co, campos = self.lee("correcciones.csv")
                cambia["correcciones.csv"] = texto_csv([c for c in co if c["id"] not in sobran], campos)
                cambia["correos.json"] = self.json({k: {"r": "no está en el banco"} if v.get("mov") in sobran else v for k, v in vistos.items()})
            self.cambia(cambia, f"carga el Excel de {suyo}")
        return {"cuenta": suyo, "nuevos": entran, "quitados": len(sobran), "hueco": [antes, desde] if antes and desde > antes else None}

    def negados(self):
        """(cuenta, fecha) -> ¿un Excel ya cargado cubre ese día? Si el gasto no está ahí, el banco no lo registró (mismos márgenes que cargar_excel.incorpora)."""
        cubre = [(k, r["desde"], (date.fromisoformat(r["hasta"]) - timedelta(days=3)).isoformat())
                 for r in csv.DictReader(io.StringIO(self.crudo("ingestas.csv") or "")) for k, n in [(x["id"], x["nombre"]) for x in self.cuentas()] if r["fuente"] == f"Excel de {n}"]
        ult = {}  # los estados de cuenta también cubren
        for m in self.lee("movimientos.csv")[0]:
            ult[m["cuenta"]] = max(ult.get(m["cuenta"], ""), m["fecha"])
        cubre += [(k, "", (date.fromisoformat(f) - timedelta(days=3)).isoformat()) for k, f in ult.items()]
        return lambda cuenta, f: any(k == cuenta and a < f <= b for k, a, b in cubre)

    def suma_correos(self, llegan):
        """Cada correo se une a su movimiento si ya estaba; si no, crea uno por confirmar."""
        with self.candado:
            vistos, curso = self.correos_leidos()[0], self.lee("en_curso.csv")[0]
            movs = self.lee("movimientos.csv")[0] + curso
            usados, tc, entran, dia = {v.get("mov") for v in vistos.values()}, cargar_excel.cambio(self.csv), 0, date.fromisoformat
            negado, C, antes = self.negados(), self.cuentas(), set(vistos)
            for i, g in sorted(llegan, key=lambda x: (x[1]["fecha"] if isinstance(x[1], dict) else "", x[0])):
                if i in vistos:
                    if isinstance(g, dict) and vistos[i].get("mov"):
                        vistos[i]["hora"] = g.get("hora", "")
                    continue
                if not isinstance(g, dict):
                    vistos[i] = {"r": g}
                    continue
                de = perfil.ubica(g, C)
                if not de:
                    vistos[i] = {"r": "sin cuenta", "banco": g["banco"], "credito": g["credito"], "ult4": g["ult4"]}
                    continue
                if de["tipo"] == "ajena":
                    vistos[i] = {"r": "no"}
                    continue
                g = g | {"cuenta": de["id"]}
                c = [(abs((dia(m["fecha"]) - dia(g["fecha"])).days), m["id"]) for m in movs if m["cuenta"] == g["cuenta"] and Decimal(m["monto"]) == g["monto"] and m["id"] not in usados]
                cerca = min((x for x in c if x[0] <= 2), default=None)
                if cerca:
                    vistos[i] = {"mov": cerca[1], "r": "ya estaba"}
                elif negado(g["cuenta"], g["fecha"]):  # un cobro de Uber que cambió, por ejemplo
                    vistos[i] = {"r": "no está en el banco"}
                    continue
                else:
                    f = cargar_excel.fila(correo.identidad(i), g["fecha"], g["cuenta"], g["desc"], g["monto"], g["moneda"], tc)
                    curso.append(f)
                    vistos[i], entran = {"mov": f["id"], "r": "nuevo"}, entran + 1
                vistos[i]["hora"] = g.get("hora", "")
                usados.add(vistos[i]["mov"])
            if llegan:
                cambia = {"en_curso.csv": texto_csv(cargar_excel.ordena(curso), cargar_excel.CAMPOS), "correos.json": self.json(vistos)}
                dias = [g["fecha"] for i, g in llegan if isinstance(g, dict) and i not in antes]
                if dias:
                    cambia["ingestas.csv"] = self.ingesta("Avisos por correo", min(dias), max(dias), entran)
                self.aplica(cambia, f"{entran} gastos por correo")
            return entran

    def revisa_correo(self, trae=correo.trae, lee_llave=correo.lee_llave):
        """Una pasada por Gmail, la pida el reloj o el botón: nunca dos a la vez. Devuelve cuántos gastos entraron."""
        with self.turno:
            entran = 0
            try:
                llave = lee_llave()
                self.correo["activo"] = bool(llave)
                if llave:
                    entran = trae(self, llave)
                    self.correo.update(hace=int(time.time()), mal="")
            except correo.imaplib.IMAP4.abort:
                self.correo["mal"] = "Gmail cortó la conexión"
            except correo.imaplib.IMAP4.error:
                self.correo["mal"] = "Gmail no aceptó la contraseña"
            except OSError:
                self.correo["mal"] = "sin conexión con Gmail"
            except Exception as e:  # un correo raro no debe apagar la vigilancia
                self.correo["mal"] = "no pude guardar lo que llegó"
                print(f"correo: {type(e).__name__}", file=sys.stderr, flush=True)
            return entran

    def vigila(self):
        """Mientras la app está encendida: revisa el correo y recuerda bajar los Excel."""
        while True:
            self.revisa_correo()
            try:
                self.descubre()
                self.recuerda()
            except Exception as e:
                print(f"recordatorio: {type(e).__name__}", file=sys.stderr, flush=True)
            time.sleep(RITMO)

    def deshace(self):
        with self.candado:
            if not self.cambios:
                raise Mal("no hay nada que deshacer")
            antes, puso = self.cambios[-1]
            if any(self.crudo(n) != t for n, t in puso.items()):
                self.cambios.clear()
                raise Mal("los datos cambiaron por otro lado: ya no se puede deshacer")
            self.aplica(antes, "deshace")
            self.cambios.pop()


class Llave:
    """El PIN, las huellas y quién ya entró. Las entradas viven en memoria: al reiniciar, se pide de nuevo.

    Las huellas van en el mismo archivo que el PIN: si lo borras para crear otro, también dejan de valer."""

    def __init__(self, archivo):
        self.archivo, self.dentro, self.fallos, self.hasta, self.candado = Path(archivo), {}, 0, 0, threading.Lock()
        self.retos = {}

    def creado(self):
        return self.archivo.is_file()

    @staticmethod
    def resume(pin, sal):
        return hashlib.scrypt(pin.encode(), salt=sal, n=2**14, r=8, p=1).hex()

    def crea(self, pin):
        with self.candado:
            if self.creado():
                raise Mal("ya hay un PIN")
            if not re.fullmatch(r"\d{6}", pin):
                raise Mal("son 6 números")
            sal = secrets.token_bytes(16)
            self.archivo.parent.mkdir(parents=True, exist_ok=True)
            fd = os.open(self.archivo, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as f:
                json.dump({"sal": sal.hex(), "pin": self.resume(pin, sal)}, f)
            return self.abre()

    def entra(self, pin):
        with self.candado:
            falta = int(self.hasta - time.time()) + 1
            if self.hasta > time.time():
                raise Mal(f"Espera {falta} segundos")
            g = json.loads(self.archivo.read_text(encoding="utf8"))
            if hmac.compare_digest(self.resume(pin[:20], bytes.fromhex(g["sal"])), g["pin"]):
                self.fallos = 0
                return self.abre()
            self.fallos += 1
            if self.fallos >= INTENTOS:  # cada fallo extra duplica la espera, hasta una hora
                self.hasta = time.time() + min(3600, ESPERA * 2 ** (self.fallos - INTENTOS))
            raise Mal("Ese no es el PIN")

    def abre(self):
        t, ahora = secrets.token_urlsafe(32), time.time()
        self.dentro = {k: v for k, v in self.dentro.items() if v > ahora} | {t: ahora + DURA}
        return t

    def vale(self, t):
        with self.candado:
            if not t or self.dentro.get(t, 0) < time.time():
                self.dentro.pop(t, None)
                return False
            self.dentro[t] = time.time() + DURA
            return True

    def sale(self, t):
        with self.candado:
            self.dentro.pop(t, None)

    def guardadas(self):
        return json.loads(self.archivo.read_text(encoding="utf8")).get("huellas", []) if self.creado() else []

    def huellas(self):
        """Sin la librería de firmas no hay huella: None."""
        return [{k: x[k] for k in ("id", "equipo", "desde")} for x in self.guardadas()] if huella.HAY else None

    def guarda_huellas(self, l):
        tmp = self.archivo.with_name(self.archivo.name + ".tmp")
        tmp.unlink(missing_ok=True)
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
            json.dump(json.loads(self.archivo.read_text(encoding="utf8")) | {"huellas": l}, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, self.archivo)

    def reto(self, para):
        """Vale una vez, dos minutos y solo para quien lo pidió: una entrada abierta o una huella guardada."""
        with self.candado:
            r, ahora = secrets.token_urlsafe(32), time.time()
            self.retos = dict([(k, v) for k, v in self.retos.items() if v[1] > ahora][-49:]) | {r: (para, ahora + 120)}
            return r

    def gasta(self, p, para):
        quien, hasta = self.retos.pop(huella.reto(p), (None, 0))
        if quien != para or hasta < time.time():
            raise huella.No

    def crea_huella(self, p, ficha, origen, equipo):
        with self.candado:
            try:
                self.gasta(p, ("crea", ficha))
                huella.nueva(p, origen)
            except (ValueError, KeyError, TypeError, AttributeError):
                raise Mal("No se pudo activar la huella. Intenta otra vez.") from None
            self.guarda_huellas([x for x in self.guardadas() if x["id"] != p["id"]] + [{"id": p["id"], "clave": p["clave"], "equipo": equipo, "desde": date.today().isoformat()}])

    def entra_huella(self, p, origen):
        with self.candado:
            try:
                self.gasta(p, ("entra", p["id"]))
                huella.firmada(p, next(x["clave"] for x in self.guardadas() if x["id"] == p["id"]), origen)
            except (ValueError, KeyError, TypeError, AttributeError, StopIteration):
                raise Mal("No pude comprobar tu huella. Escribe tu PIN.") from None
            return self.abre()

    def quita_huella(self, ident, ficha):
        """También cierra lo que esté abierto en otros equipos, por si perdiste el celular."""
        with self.candado:
            self.guarda_huellas([x for x in self.guardadas() if x["id"] != ident])
            self.dentro = {k: v for k, v in self.dentro.items() if k == ficha}


def crea_servidor(datos, llave, puerto, direccion=""):
    yo = {f"127.0.0.1:{puerto}", f"localhost:{puerto}"}
    origenes = {f"http://{y}" for y in yo}
    if direccion:
        yo.add(direccion)
        origenes.add(f"https://{direccion}")

    class Web(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        timeout = 120
        disable_nagle_algorithm = True  # sin esto, cada respuesta espera unos 40 ms de más
        wbufsize = -1  # cabeceras y cuerpo salen juntos

        def responde(self, codigo, cuerpo=b"", tipo="application/json; charset=utf-8", galleta=None):
            if not isinstance(cuerpo, bytes):
                cuerpo = json.dumps(cuerpo, ensure_ascii=False).encode()
            comprime = len(cuerpo) > 1000 and "gzip" in (self.headers.get("Accept-Encoding") or "") and not tipo.startswith(("font/", "image/png", "image/jpeg"))
            if comprime:
                cuerpo = gzip.compress(cuerpo, 5)
            self.send_response(codigo)
            if comprime:
                self.send_header("Content-Encoding", "gzip")
            for k, v in (("Vary", "Accept-Encoding"), ("Content-Type", tipo), ("Content-Length", str(len(cuerpo))), ("Cache-Control", "no-store"), ("X-Content-Type-Options", "nosniff"), ("Content-Security-Policy", CSP), ("Referrer-Policy", "no-referrer")):
                self.send_header(k, v)
            if galleta is not None:
                segura = "; Secure" if self.headers.get("Host") == direccion else ""
                self.send_header("Set-Cookie", f"miplata={galleta}; Path=/; HttpOnly; SameSite=Strict{segura}" + ("" if galleta else "; Max-Age=0"))
            self.end_headers()
            try:
                self.wfile.write(cuerpo)
                self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                self.close_connection = True

        def propio(self):  # otra página web no puede leer ni cambiar nada aquí
            o = self.headers.get("Origin")
            return self.headers.get("Host") in yo and (o is None or o in origenes)

        def ficha(self):
            c = SimpleCookie(self.headers.get("Cookie") or "").get("miplata")
            return c.value if c else ""

        def origen(self):
            a = self.headers.get("Host")
            return f"https://{a}" if a == direccion else f"http://{a}"

        def equipo(self):
            u = self.headers.get("User-Agent") or ""
            return next((n for c, n in (("Android", "Celular Android"), ("iPhone", "iPhone"), ("iPad", "iPad"), ("Mac", "Mac"), ("Windows", "PC con Windows")) if c in u), "Computadora")

        def todo(self):
            return datos.todo() | {"huellas": llave.huellas()}

        def huella(self, hace, p):
            ficha = self.ficha()
            if not huella.HAY:
                return self.responde(404, {})
            if hace == "reto" and "id" in p:  # para entrar: todavía no hay PIN
                vale = any(x["id"] == p["id"] for x in llave.guardadas())
                return self.responde(200, {"vale": vale, "reto": llave.reto(("entra", p["id"])) if vale else ""})
            if hace == "entra":
                ficha = llave.entra_huella(p, self.origen())
                return self.responde(200, self.todo(), galleta=ficha)
            if not llave.vale(ficha):
                return self.responde(401, {})
            if hace == "reto":
                return self.responde(200, {"reto": llave.reto(("crea", ficha))})
            if hace == "crea":
                llave.crea_huella(p, ficha, self.origen(), self.equipo())
            elif hace == "quita":
                llave.quita_huella(str(p["id"]), ficha)
            else:
                return self.responde(404, {})
            self.responde(200, self.todo())

        def do_GET(self):
            if not self.propio():
                return self.responde(403, {})
            ruta = self.path.split("?")[0]
            if ruta == "/api/estado":
                aqui = {"proceso": os.getpid()} if self.headers.get("Host") != direccion else {}  # empezar.py la reinicia con esto en Windows
                return self.responde(200, {"pin": llave.creado(), "dentro": llave.vale(self.ficha())} | aqui)
            if ruta == "/api/datos":
                if not llave.vale(self.ficha()):
                    return self.responde(401, {"pin": llave.creado()})
                try:
                    return self.responde(200, self.todo())
                except Mal as e:
                    return self.responde(422, {"mal": str(e)})
                except (construir.Error, OSError, ValueError, KeyError) as e:
                    print(f"datos: {type(e).__name__}", file=sys.stderr, flush=True)
                    return self.responde(500, {"mal": "Tus archivos no cuadran. Pídele a Claude que los revise; hay copias de los últimos días en la carpeta «copias»."})
            p = WEB / {"/": "index.html"}.get(ruta, ruta[1:] if re.fullmatch(r"/[\w-]+\.\w+", ruta) else "no")
            if not p.is_file():
                return self.responde(404, {})
            tipo = {".woff2": "font/woff2", ".js": "text/javascript; charset=utf-8", ".css": "text/css; charset=utf-8", ".html": "text/html; charset=utf-8", ".webmanifest": "application/manifest+json", ".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg"}.get(p.suffix) or mimetypes.guess_type(p.name)[0]
            cuerpo = p.read_bytes()
            if ruta == "/sw.js":  # la versión sale del contenido: si algo cambia, el celular se actualiza solo
                v = hashlib.sha256(b"".join(f.read_bytes() for f in sorted(WEB.iterdir()))).hexdigest()[:12]
                cuerpo = cuerpo.replace(b"VERSION", v.encode())
            self.responde(200, cuerpo, tipo or "application/octet-stream")

        def do_POST(self):
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                n = 0
            tope = 1_500_000 if self.path in ("/api/excel", "/api/explicar", "/api/dicta") and llave.vale(self.ficha()) else 20_000
            if not self.propio() or (self.headers.get("Content-Type") or "").split(";")[0] != "application/json" or not 0 < n <= tope:
                self.close_connection = True
                return self.responde(403, {})
            cuerpo = self.rfile.read(n)
            try:
                p = json.loads(cuerpo)
                if self.path == "/api/crear":
                    return self.responde(200, {"bien": True}, galleta=llave.crea(str(p["pin"])))
                if self.path == "/api/entrar":
                    ficha = llave.entra(str(p["pin"]))
                    return self.responde(200, self.todo(), galleta=ficha)
                if self.path.startswith("/api/huella/"):
                    return self.huella(self.path[12:], p)
                if self.path == "/api/salir":
                    llave.sale(self.ficha())
                    return self.responde(200, {"bien": True}, galleta="")
                if not llave.vale(self.ficha()):
                    return self.responde(401, {})
                if self.path == "/api/excel":
                    fue = datos.sube_excel(str(p["nombre"]), base64.b64decode(p["b64"], validate=True))
                    return self.responde(200, self.todo() | {"fue": fue})
                if self.path == "/api/actualizar":
                    fue = datos.actualiza()
                    return self.responde(200, self.todo() | {"fue": fue})
                if self.path == "/api/dicta":
                    return self.responde(200, datos.dicta(p))
                if self.path == "/api/explicar":
                    return self.responde(200, datos.explica(p))
                hace = {"/api/clasificar": lambda: datos.clasifica(p), "/api/anotar": lambda: datos.anota(p), "/api/deshacer": datos.deshace, "/api/revision": datos.marca_revision, "/api/aplica": lambda: datos.aplica_dicho(p["cambios"], p.get("momento")), "/api/bitacora": lambda: datos.borra_bitacora(p), "/api/herramienta": lambda: datos.cambia_herramienta(p)}.get(self.path)
                if not hace:
                    return self.responde(404, {})
                hace()
                self.responde(200, self.todo())
            except Mal as e:
                self.responde(422, {"mal": str(e)})
            except construir.Error:
                self.responde(422, {"mal": "Ese cambio no cuadra con tus datos. No guardé nada."})
            except (ValueError, KeyError, TypeError, AttributeError):
                self.responde(400, {"mal": "No se entendió el pedido."})
            except OSError as e:
                print(f"disco: {type(e).__name__}", file=sys.stderr, flush=True)
                self.responde(500, {"mal": "No se pudo guardar."})

        def log_message(self, *a):
            pass

    class Servidor(ThreadingHTTPServer):
        daemon_threads = True
        allow_reuse_address = os.name != "nt"  # en Windows dejaría abrir dos apps en el mismo puerto

    return Servidor(("127.0.0.1", puerto), Web)


if __name__ == "__main__":
    aj = perfil.lee(perfil.CASA, "config.json")
    los = Datos(perfil.RAIZ)
    web = crea_servidor(los, Llave(perfil.CASA / "pin.json"), aj.get("puerto", 8790), aj.get("direccion", ""))
    threading.Thread(target=los.vigila, daemon=True).start()
    web.serve_forever()
