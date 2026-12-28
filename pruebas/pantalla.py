"""La app en un navegador con datos inventados: uv run --with playwright python pruebas/pantalla.py [lleno|vacio|deudas|todos] [carpeta de fotos]"""
import copy
import sys
import threading
from datetime import timedelta
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reglas as R  # noqa: E402
from servidor import Llave, crea_servidor  # noqa: E402

CUAL = sys.argv[1] if len(sys.argv) > 1 else "todos"
sys.stdout.reconfigure(encoding="utf8")
FOTOS = Path(sys.argv[2]) if len(sys.argv) > 2 else None
mal = 0


def ok(q, si):
    global mal
    mal += not si
    print(("bien  " if si else "FALLA ") + q, flush=True)


def sirve(d):
    ll = Llave(d.raiz / "pin.json")
    w = crea_servidor(d, ll, 0)
    n = w.server_port
    w.server_close()
    w = crea_servidor(d, ll, n)
    threading.Thread(target=w.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{n}/"


def lleno():
    d = R.nuevo()
    d.suma_correos([(k, R.correo.abre(v)) for k, v in R.AVISOS.items()])
    for i in range(1, 5):
        d.anota({"uid": f"prueba{i:03}", "cat": ["Co", "Tr", "Sa", "Pe"][i % 4], "con": "efectivo", "monto": str(i * 17), "fecha": (R.HOY - timedelta(days=i * 9)).isoformat(), "nombre": f"Gasto {i}"})
    return d


def sin_plata():
    return R.nuevo({"cuentas": [{"nombre": "Efectivo", "tipo": "cuenta", "saldo": 0}], "correo": False})


def solo_gasta():
    return R.nuevo({"cuentas": [{"nombre": "BBVA", "tipo": "cuenta", "saldo": 100}], "gasto": {"Co": 900}, "deudas": [{"nombre": "Banco", "monto": 5000}], "correo": True, "excel": False})


with sync_playwright() as p:
    nav = p.chromium.launch()
    for quien, arma in (("lleno", lleno), ("vacio", sin_plata), ("deudas", solo_gasta)):
        if CUAL not in (quien, "todos"):
            continue
        d = arma()
        d.revisa_correo = lambda *a: 0
        U = sirve(d)
        for eq, vp in (("cel", {"width": 390, "height": 844}), ("pc", {"width": 1280, "height": 850})):
            er = []
            cx = nav.new_context(viewport=vp, is_mobile=eq == "cel", has_touch=eq == "cel", reduced_motion="reduce")
            cx.set_default_timeout(8000)
            g = cx.new_page()
            g.on("pageerror", lambda e: er.append(str(e)))
            g.on("console", lambda m: er.append(m.text) if m.type == "error" and "401" not in m.text and "422" not in m.text else None)
            g.goto(U)
            g.wait_for_selector("#pin")
            g.fill("#pin", "246810")
            if eq == "cel":
                g.wait_for_selector("h1:has-text('Repítelo')")
                g.fill("#pin", "246810")
            g.wait_for_selector(".hero")
            raro, ancho = [], []
            for v in ("hoy", "gastos", "plan", "anotar", "datos", "viene", "revisar", "futuro", "cuentas", "ajustes", "cuando"):
                g.evaluate("v => sigue(v)", v)
                g.wait_for_timeout(120)
                t = g.inner_text("#v") + g.inner_html("#v")
                raro += [f"{v}: {x}" for x in ("NaN", "undefined", "Infinity", "[object", "null") if x in t]
                if g.evaluate("document.documentElement.scrollWidth > innerWidth"):
                    ancho.append(v)
                if FOTOS:
                    g.screenshot(path=FOTOS / f"{quien}-{eq}-{v}.png", full_page=True)
            g.evaluate("sigue('futuro')")
            g.click("[data-y=real]")
            raro += [f"real: {x}" for x in ("NaN", "undefined") if x in g.inner_html("#v")]
            ok(f"{quien}, {eq}: sin textos rotos {raro or ''}", not raro)
            ok(f"{quien}, {eq}: nada se sale de lado {ancho or ''}", not ancho)
            ok(f"{quien}, {eq}: sin errores {er or ''}", not er)
            if quien == "lleno" and eq == "cel":
                g.evaluate("sigue('cuentas')")
                g.click("button[data-q4='Interbank'][data-u=si]:has-text('Yape')")
                g.wait_for_selector("#aviso:has-text('Toca Actualizar')")
                ok("al decir de qué cuenta es, deja de preguntar", g.locator("[data-q4=Interbank]").count() == 0 and g.locator("[data-q4=Sip]").count() > 0)
                g.evaluate("sigue('revisar')")
                antes = g.evaluate("faltan(ultimo()).length")
                ok("no ofrece las categorías que no usa", g.locator("[data-c=Pa]").count() == 0 and g.locator("[data-c=Co]").count() == 1)
                g.click("[data-c=Co]")
                g.wait_for_selector("#aviso:has-text('Comida')")
                ok("clasifica una compra", antes == 0 or g.evaluate("faltan(ultimo()).length") == antes - 1)
                g.evaluate("sigue('hoy')")
                g.evaluate("guiaT(); $('lava').dataset.o = 'graba'")
                ok("al hablar se ve el selector completo", g.evaluate("document.querySelector('#guia .modo').getBoundingClientRect().top > 0"))
                g.evaluate("delete $('lava').dataset.o; D.voz = false")
                g.click("#mic")
                g.wait_for_selector("#ord-t")
                g.click("dialog [data-md=bitacora]")
                ok("se elige para qué hablar, con ejemplos de cada cosa", "Estoy en el Tambo" in g.inner_text("#ord") and g.evaluate("modo") == "bitacora")
                g.click("dialog [data-a=cerrar]")
                g.evaluate("sigue('anotar')")
                g.fill("#a-m", "12.50")
                g.fill("#a-n", "Menú")
                g.click("form [data-c=Co]")
                g.click("form .pri")
                g.wait_for_selector("#aviso:has-text('Anotado')")
                ok("anota un gasto", "Menú" in g.inner_html("#v"))
            cx.close()
    d = R.nuevo()
    (d.raiz / "datos/perfil.json").unlink()
    g = nav.new_page()
    g.goto(sirve(d))
    for _ in range(2):
        g.wait_for_selector("#pin:enabled")
        g.fill("#pin", "246810")
        g.wait_for_timeout(500)
    ok("sin datos, dice qué hacer", "/empezar" in g.inner_text("#v"))
print("todo bien" if not mal else f"{mal} fallas")
sys.exit(bool(mal))
