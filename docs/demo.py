"""Graba las imágenes del README con una persona inventada:
uv run --with playwright --with pillow --with fonttools --with brotli python docs/demo.py"""
import base64
import csv
import io
import itertools
import random
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date, timedelta
from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parent
RAIZ = DOCS.parent
sys.path[:0] = [str(RAIZ), str(RAIZ / "app")]
import empezar  # noqa: E402
import plan  # noqa: E402
import servidor  # noqa: E402

HOY = date.today()
SIG = plan.siguiente(HOY.isoformat()[:7])
YO = {"cuentas": [{"nombre": "Sueldo BCP", "tipo": "cuenta", "saldo": 2350}, {"nombre": "Yape", "tipo": "cuenta", "saldo": 184.5}, {"nombre": "Ahorros Interbank", "tipo": "cuenta", "saldo": 900}, {"nombre": "Visa BCP", "tipo": "credito"}],
      "principal": "Sueldo BCP", "ingresos": [{"nombre": "Sueldo", "monto": 2600, "dia": 30}, {"nombre": "Gratificación", "monto": 2600, "dia": 15, "meses": [7, 12]}],
      "fijos": [{"nombre": "Alquiler", "monto": 650, "dia": 5, "cat": "Ca"}, {"nombre": "Internet", "monto": 80, "dia": 12, "cat": "Ca"}], "gasto": {"Co": 520, "Tr": 180, "Sa": 160, "Pe": 120, "Es": 90},
      "deudas": [{"nombre": "Visa BCP", "monto": 780, "fecha": SIG + "-10"}], "metas": {"colchon": 2000, "emergencia": 7000, "extra": 3500, "nombre": "Viaje a Cusco"}, "objetivo": "Viajar sin deudas", "correo": False}
TIENDAS = [("Bodega de la esquina", "Co", 8, 35), ("Menú del día", "Co", 12, 18), ("Mercado", "Co", 40, 110), ("Taxi", "Tr", 9, 28), ("Pasajes", "Tr", 5, 12), ("Cine", "Sa", 25, 60), ("Pizza con amigos", "Sa", 30, 70), ("Farmacia", "Pe", 15, 60), ("Zapatillas", "Pe", 120, 160), ("Curso en línea", "Es", 60, 95)]


def persona():
    """Cinco meses de compras inventadas."""
    r = random.Random(7)
    raiz = empezar.crea(YO, Path(tempfile.mkdtemp()) / "x")
    d = servidor.Datos(raiz, historial=False)
    F = [{"orden": i, "patron": f"^{n}$", "categoria": c, "nombre": n} for i, (n, c, _, _) in enumerate(TIENDAS, 1)] + [{"orden": 90, "patron": "^Alquiler$", "categoria": "Ca", "nombre": "Alquiler"}]
    campos = d.lee("reglas.csv")[1]
    servidor.escribe(d.csv / "reglas.csv", servidor.texto_csv([dict.fromkeys(campos, "") | x for x in F], campos))
    sueldo, yape, _, visa = [x["id"] for x in d.cuentas()]
    M = []
    for n in range(150):
        f = HOY - timedelta(days=n)
        L = [t for t in TIENDAS if r.random() < (.05 if t[2] > 50 else .17)]
        M += [(f, r.choice([sueldo, yape, visa]), t[0], round(r.uniform(t[2], t[3]), 1)) for t in L] + ([(f, sueldo, "Alquiler", 650)] if f.day == 5 else [])
    M += [(HOY - timedelta(days=i + 1), yape, n, v) for i, (n, v) in enumerate((("Yape Ana Pru", 45), ("Tienda Uno", 89.9), ("Yape Luis Pru", 30)))]
    with open(d.csv / "en_curso.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(empezar.MOVS.split(","))
        w.writerows((f"demo{i}", x[0].isoformat(), x[1], x[2], f"-{x[3]:.2f}", "PEN", f"-{x[3]:.2f}", "en_curso") for i, x in enumerate(sorted(M, key=lambda x: x[0])))
    # horas y lugares inventados: sitios conocidos de Lima, ninguno de una persona real
    B, V = [], {}
    for i, x in enumerate(sorted(M, key=lambda x: x[0])):
        h = r.choices((8, 13, 16, 19, 21), (3, 6, 2, 8, 3) if x[0].weekday() > 3 else (4, 7, 2, 4, 1))[0] + r.randint(0, 1)
        V[f"c{i}"] = {"r": "ya estaba", "mov": f"demo{i}", "hora": f"{h:02}:{r.randint(0, 59):02}"}
    for i, (que, cat, lugar, la, lo) in enumerate((("Almuerzo con el equipo", "Co", "San Isidro", -12.0975, -77.0365), ("Agua y galletas", "Co", "Parque Kennedy", -12.1219, -77.0299), ("Cine", "Sa", "Larcomar", -12.1320, -77.0305), ("Café", "Co", "Barranco", -12.1492, -77.0218), ("Pasaje", "Tr", "Estación Central", -12.0573, -77.0361), ("Zapatillas", "Pe", "Jockey Plaza", -12.0864, -76.9766), ("Helado", "Sa", "Magdalena", -12.0925, -77.0720))):
        B.append({"id": f"b{i}", "fecha": (HOY - timedelta(days=i)).isoformat(), "hora": f"{13 + i % 7}:{12 + i * 5}", "que": que, "monto": 9.5 + i * 6, "cat": cat, "lugar": lugar, "lat": la, "lon": lo, "radio": 15, "uid": f"x{i}"})
    servidor.escribe(d.csv / "correos.json", servidor.json.dumps(V))
    servidor.escribe(d.csv / "bitacora.json", servidor.json.dumps({"notas": B}))
    T = d.tablero()
    ms = sorted({x[0].isoformat()[:7] for x in M})
    T["ingresos"] = {m: [["Sueldo", 2600]] for m in ms}
    T["cuentas"]["saldos"] = [[m, 1500 + 380 * i] for i, m in enumerate(ms[:-1])]
    servidor.escribe(d.pantalla / "tablero.json", servidor.json.dumps(T))
    d.marca_revision()
    d.revisa_correo = lambda *a: 0
    return d


def oye(d):
    """Lo que responderían la voz a texto y Claude, preparado: en la demo no hay nadie hablando."""
    ids, real = {x["nombre"]: x["id"] for x in d.cuentas()}, d.dicta
    dicho = [{"t": "saldo", "cuenta": ids["Yape"], "monto": 80}, {"t": "nuevo", "que": "pagar", "nombre": "Dentista", "monto": 150, "fecha": SIG + "-20", "deuda": False}]
    servidor.voz.lista = lambda: True

    def dicta(p):
        time.sleep(1)
        return {"texto": DICE} if "b64" in p else real(p, entiende=lambda *a, **k: (dicho, ""))
    d.dicta = dicta


def sirve(d):
    ll = servidor.Llave(d.raiz / "pin.json")
    ll.crea("246810")
    w = servidor.crea_servidor(d, ll, 0)
    n = w.server_port
    w.server_close()
    w = servidor.crea_servidor(d, ll, n)
    threading.Thread(target=w.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{n}/"


def letra(tam, peso):
    t = TTFont(RAIZ / "app/web/onest.woff2")
    t.flavor = None
    b = io.BytesIO()
    t.save(b)
    b.seek(0)
    f = ImageFont.truetype(b, tam)
    try:
        f.set_variation_by_axes([peso])
    except OSError:
        pass
    return f


def redondo(im, r):
    m = Image.new("L", (im.width * 2, im.height * 2))
    ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), r * 2, fill=255)
    return m.resize(im.size, Image.LANCZOS)


def entra(nav, U, vp, escala, calma=False):
    cx = nav.new_context(viewport=vp, device_scale_factor=escala, is_mobile=vp["width"] < 900, has_touch=vp["width"] < 900, service_workers="block", reduced_motion="reduce" if calma else "no-preference")
    g = cx.new_page()
    g.goto(U)
    g.wait_for_selector("#pin:enabled")
    g.fill("#pin", "246810")
    g.wait_for_selector(".hero")
    g.wait_for_timeout(1500)
    return g


FONDO, CAJA, VERDE = "#0d1117", "#12161c", "#7fd9b0"
DICE = "En Yape me quedan 80 y el 20 pago 150 de dentista"
CORTA = [("Cuánto tienes", "Tus cuentas juntas y lo que falta revisar."), ("Háblale", "Jala la gota y elige: corregir o bitácora."), ("Qué viene", "Cobros, pagos y deudas, uno por uno."), ("En qué se va", "Cada compra con su categoría."), ("Cuándo llegas", "Tu plan de 12 meses y tus metas."), ("A tu gusto", "Once temas, o tu propia foto.")]
VOZ = [("Jala la gota", "Elige para qué: corregir datos o tu bitácora."), ("Habla normal", f"«{DICE}»."), ("Tú confirmas", "Te muestra qué entendió. Nada cambia sin tu visto bueno.")]
LARGA = [("Tu PIN", "Solo tú entras. Los datos se quedan en tu PC."), ("Tu estado", "Cuánto tienes, qué te falta y qué viene."), ("Clasifica", "Un toque por compra. Lo que se repite se recuerda."), ("Jala la gota", "Elige para qué: corregir datos o tu bitácora."), ("Habla normal", f"«{DICE}»."), ("Tú confirmas", "Nada se guarda sin tu visto bueno, y se puede deshacer."), ("Lo que viene", "Cada cobro y cada pago, y con cuánto quedas."), ("Tu plan", "Doce meses y cuándo llegas a cada meta."), ("A tu gusto", "Once temas, o tu propia foto.")]


class Graba:
    """Lo que se ve en el celular, cuadro a cuadro, y en qué momento empieza cada escena."""

    def __init__(self, g):
        self.g, self.cuadros, self.marcas, self.s = g, [], [], g.context.new_cdp_session(g)
        self.s.on("Page.screencastFrame", self.llega)
        self.s.send("Page.startScreencast", {"format": "jpeg", "quality": 95, "everyNthFrame": 2})
        g.wait_for_timeout(300)
        self.t0 = time.monotonic()

    def llega(self, e):
        self.cuadros.append((time.monotonic(), base64.b64decode(e["data"])))
        self.s.send("Page.screencastFrameAck", {"sessionId": e["sessionId"]})

    def escena(self):
        self.marcas.append(time.monotonic() if self.marcas else self.t0)

    def ve(self, v, ms):
        self.g.evaluate("v => sigue(v)", v)
        self.g.wait_for_timeout(ms)

    def toca(self, que, ms):
        self.g.locator(que).first.dispatch_event("click")
        self.g.wait_for_timeout(ms)

    def baja(self, y, ms):
        self.g.evaluate("y => scrollTo({top: y, behavior: 'smooth'})", y)
        self.g.wait_for_timeout(ms)

    def tema(self, t, ms):
        self.g.evaluate("t => abreTema(t, {clientX: 195, clientY: 180}, () => {})", t)
        self.g.wait_for_timeout(ms)

    def jala(self):
        """Un dedo arrastra la gota del micrófono hasta el medio, como en el celular."""
        g = self.g
        g.evaluate("""() => { const d = document.createElement('div'); d.id = 'dedo'; Object.assign(d.style, {position: 'fixed', width: '34px', height: '34px', margin: '-17px 0 0 -17px', borderRadius: '50%', background: '#ffffff55', border: '2px solid #ffffffcc', zIndex: 99, pointerEvents: 'none', left: '-60px'}); document.body.append(d); addEventListener('pointermove', e => { d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; }, true); }""")
        c = g.locator("#mic").bounding_box()
        x, y = c["x"] + c["width"] / 2, c["y"] + c["height"] / 2
        m = g.evaluate("[dest()[0].x, dest()[0].y]")  # el círculo «Corregir»
        g.mouse.move(x, y)
        g.wait_for_timeout(500)
        g.mouse.down()
        for i in range(1, 27):
            a = (i / 26) ** 1.6
            g.mouse.move(x + (m[0] - x) * a, y + (m[1] - y) * a)
            g.wait_for_timeout(28)
        g.mouse.up()
        g.evaluate("document.getElementById('dedo').remove()")

    def habla(self, ms):
        """Graba con el micrófono de mentira del navegador y espera la propuesta."""
        self.g.wait_for_timeout(ms)
        self.g.evaluate("hablar()")
        self.g.wait_for_selector(".cams")

    def fin(self):
        self.t1 = time.monotonic()
        self.s.send("Page.stopScreencast")
        self.g.context.close()


def parte(dr, texto, letra, ancho):
    L, lin = [], ""
    for p in texto.split():
        if lin and dr.textlength(f"{lin} {p}", font=letra) > ancho:
            L.append(lin)
            lin = p
        else:
            lin = f"{lin} {p}".strip()
    return [*L, lin]


def mezcla(c, ap, f=18):
    return tuple(round(f + (int(c[k:k + 2], 16) - f) * ap) for k in (1, 3, 5))


def compone(r, textos, z, fps):
    """El celular a la derecha y, a la izquierda, qué se está viendo. `z`: tamaño (1 = 860 x 560)."""
    e = lambda v: round(v * z)
    W, H, ph = e(860), e(560), e(510)
    pw = ph // 2
    px, py, T1, T2, mc = W - pw - e(90), (H - ph) // 2, letra(e(46), 700), letra(e(20), 400), None
    for n in range(int((r.t1 - r.t0) * fps)):
        t = r.t0 + n / fps
        crudo = next((c for a, c in reversed(r.cuadros) if a <= t), r.cuadros[0][1])
        i = max(k for k, a in enumerate(r.marcas) if a <= t)
        im = Image.new("RGB", (W, H), FONDO)
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((0, 0, W - 1, H - 1), e(26), fill=CAJA, outline="#232a33")
        ap = min(1, (t - r.marcas[i]) / .35)
        x = e(60) + round((1 - ap) ** 3 * e(18))
        dr.text((x, e(196)), textos[i][0], font=T1, fill=mezcla("#f1f4f6", ap))
        for k, lin in enumerate(parte(dr, textos[i][1], T2, e(330))):
            dr.text((x, e(268 + 30 * k)), lin, font=T2, fill=mezcla("#a4adb6", ap))
        for k in range(len(textos)):
            a = 60 + k * 16 + (12 if k > i else 0)
            dr.rounded_rectangle((e(a), e(372), e(a + (20 if k == i else 8)), e(380)), e(4), fill=VERDE if k == i else "#3a434d")
        dr.rounded_rectangle((px - e(9), py - e(9), px + pw + e(8), py + ph + e(8)), e(40), fill="#05070a", outline="#39424c", width=2)
        c = Image.open(io.BytesIO(crudo)).convert("RGB").resize((pw, ph), Image.LANCZOS)
        mc = mc or redondo(c, e(32))
        im.paste(c, (px, py), mc)
        yield im


def corto(nav, U):
    r = Graba(entra(nav, U, {"width": 390, "height": 780}, 1))
    r.escena()
    r.g.evaluate("pinta(false, 0)")
    r.g.wait_for_timeout(2300)
    r.escena()
    r.jala()
    r.habla(1900)
    r.g.wait_for_timeout(1700)
    r.g.evaluate("$('hoja').close()")
    r.g.wait_for_timeout(300)
    r.escena()
    r.ve("viene", 1300)
    for i in (2, 4):
        r.toca(f"rect[data-w='{i}']", 750)
    r.escena()
    r.ve("gastos", 1500)
    r.baja(330, 1400)
    r.escena()
    r.ve("plan", 1500)
    for i in (4, 8):
        r.toca(f"rect[data-q='{i}']", 700)
    r.escena()
    r.ve("hoy", 0)
    for t in ("dubai", "cripto", "grafito"):
        r.tema(t, 1050)
    r.fin()
    L = list(compone(r, CORTA, 1, 14))
    L[0].save(DOCS / "demo.webp", save_all=True, append_images=L[1:], duration=71, loop=0, quality=72, method=4)


def con_voz(nav, U):
    r = Graba(entra(nav, U, {"width": 390, "height": 780}, 1))
    r.escena()
    r.g.wait_for_timeout(700)
    r.jala()
    r.g.wait_for_timeout(300)
    r.escena()
    r.habla(3400)
    r.escena()
    r.g.wait_for_timeout(1900)
    r.toca("#ord .pri", 2300)
    r.fin()
    L = list(compone(r, VOZ, 1, 16))
    L[0].save(DOCS / "hablar.webp", save_all=True, append_images=L[1:], duration=62, loop=0, quality=74, method=4)


def donde(nav, U):
    g = entra(nav, U, {"width": 1160, "height": 760}, 2)
    g.evaluate("sigue('cuando')")
    g.wait_for_timeout(900)
    g.evaluate("franja = [4, 6]; $('horas').innerHTML = horas()")
    g.wait_for_timeout(300)
    A = Image.open(io.BytesIO(g.locator(".hor").screenshot())).convert("RGB")
    B = Image.open(io.BytesIO(g.locator(".map").screenshot())).convert("RGB")
    h = 760
    A, B = (x.resize((round(x.width * h / x.height), h), Image.LANCZOS) for x in (A, B))
    q = Image.new("RGB", (A.width + B.width + 140, h + 100), "#1a1e26")
    q.paste(A, (50, 50))
    q.paste(B, (A.width + 90, 50))
    q.thumbnail((1720, 1720), Image.LANCZOS)
    q.save(DOCS / "donde.webp", quality=84, method=6)


def tarjeta(z, titulo, texto, seg, fps):
    e = lambda v: round(v * z)
    W, H, T1, T2 = e(860), e(560), letra(e(60), 700), letra(e(23), 400)
    for n in range(int(seg * fps)):
        ap = min(1, n / fps / .5, (seg - n / fps) / .3)
        im = Image.new("RGB", (W, H), CAJA)
        dr = ImageDraw.Draw(im)
        dr.text((W / 2, e(235)), titulo, font=T1, fill=mezcla("#f1f4f6", ap), anchor="mm")
        for k, lin in enumerate(parte(dr, texto, T2, e(600))):
            dr.text((W / 2, e(305 + 34 * k)), lin, font=T2, fill=mezcla("#a4adb6", ap), anchor="mm")
        yield im


# (segundo en que aparece, quién, texto)
CHARLA = [(.3, "$", "claude"), (1.5, ">", "/empezar"), (2.9, "", "¿Quieres que mire en tu Gmail qué bancos te escriben? Solo leo."), (4.7, ">", "sí"), (5.6, "", "Encontré estos:"), (6.0, "+", "BCP            sus compras entran solas"), (6.4, "+", "Yape           sus compras entran solas"), (6.8, "-", "Scotiabank     falta un lector, lo escribimos juntos"),
          (8.2, "", "¿Cuánto te pagan y qué día?"), (9.6, ">", "2600, el 30"), (10.8, "", "Tu plan de 12 meses está listo."), (11.4, "+", "Abre http://localhost:8790 y crea tu PIN")]


def terminal(z, seg, fps):
    e = lambda v: round(v * z)
    W, H = e(860), e(560)
    M = next(f for f in ("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", "/usr/share/fonts/truetype/ubuntu/UbuntuMono[wght].ttf") if Path(f).exists())
    F, T = ImageFont.truetype(M, e(16)), letra(e(17), 600)
    for n in range(int(seg * fps)):
        t = n / fps
        im = Image.new("RGB", (W, H), CAJA)
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((e(50), e(40), W - e(50), H - e(40)), e(16), fill="#0a0d11", outline="#2a323b", width=2)
        dr.text((W / 2, e(64)), "Claude te guía. Ejemplo con datos inventados", font=T, fill="#a4adb6", anchor="mm")
        for k, c in enumerate(("#ff5f57", "#febc2e", "#28c840")):
            dr.ellipse((e(72 + k * 20), e(58), e(84 + k * 20), e(70)), fill=c)
        y = 100
        for a, q, tx in CHARLA:
            if t < a:
                break
            if q in "$>" and q:
                escrito = tx[:int((t - a) * 14) + 1]
                dr.text((e(78), e(y)), f"{q} {escrito}" + ("▌" if len(escrito) < len(tx) else ""), font=F, fill="#f1f4f6")
            else:
                dr.text((e(78), e(y)), {"+": "✓ ", "-": "• "}.get(q, "") + tx, font=F, fill=mezcla({"+": VERDE, "-": "#f0b860"}.get(q, "#b9c2ca"), min(1, (t - a) / .3), 10))
            y += 33
        yield im


def largo(nav, d, U):
    """El recorrido completo, sin sonido."""
    z, fps = 1280 / 860, 20
    cx = nav.new_context(viewport={"width": 390, "height": 780}, is_mobile=True, has_touch=True, service_workers="block")
    g = cx.new_page()
    g.goto(U)
    g.wait_for_selector("#pin:enabled")
    r = Graba(g)
    r.escena()
    g.wait_for_timeout(900)
    g.locator("#pin").press_sequentially("246810", delay=230)
    g.wait_for_selector(".hero")
    g.wait_for_timeout(500)
    r.escena()
    g.wait_for_timeout(2200)
    r.baja(420, 1900)
    r.escena()
    r.ve("revisar", 1900)
    r.toca("[data-c=Co]", 1500)
    r.toca("[data-c=Pe]", 1700)
    r.ve("hoy", 700)
    r.escena()
    r.jala()
    r.escena()
    r.habla(3200)
    r.escena()
    g.wait_for_timeout(2300)
    r.toca("#ord .pri", 2200)
    r.escena()
    r.ve("viene", 1500)
    for i in (2, 4, 5):
        r.toca(f"rect[data-w='{i}']", 850)
    r.escena()
    r.ve("plan", 1700)
    for i in (3, 6, 9):
        r.toca(f"rect[data-q='{i}']", 850)
    r.baja(420, 1700)
    r.escena()
    r.ve("hoy", 300)
    for t in ("dubai", "cripto", "oficina", "grafito"):
        r.tema(t, 1100)
    r.fin()
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"1280x{round(560 * z)}", "-r", str(fps), "-i", "-", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", "-c:v", "libx264", "-crf", "21", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(DOCS / "video.mp4")], stdin=subprocess.PIPE)
    for im in itertools.chain(tarjeta(z, "Mi plata", "Tu plata, clara. En tu propia PC.", 2.6, fps), terminal(z, 13.5, fps), compone(r, LARGA, z, fps), tarjeta(z, "Empieza con /empezar", "Necesitas Claude Code y una media hora. Tus datos se guardan solo en tu PC.", 3.5, fps)):
        ff.stdin.write(im.tobytes())
    ff.stdin.close()
    ff.wait()
    # GitHub no reproduce MP4 dentro de la página; esta copia sí se mueve
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(DOCS / "video.mp4"), "-vf", "fps=12,scale=960:-1:flags=lanczos", "-c:v", "libwebp_anim", "-quality", "70", "-loop", "0", str(DOCS / "recorrido.webp")], check=True)


def temas(nav, U):
    L = ("grafito", "cripto", "dubai", "deportivo", "helicoptero", "oficina")
    g = entra(nav, U, {"width": 390, "height": 640}, 1.5, True)
    I = []
    for t in L:
        g.evaluate("t => ponTema(t)", t)
        g.wait_for_timeout(500)
        I.append(Image.open(io.BytesIO(g.screenshot())).convert("RGB").resize((300, 492), Image.LANCZOS))
    g.context.close()
    o = Image.new("RGBA", (6 * 300 + 5 * 24, 492))
    for i, x in enumerate(I):
        o.paste(x, (i * 324, 0), redondo(x, 26))
    o.save(DOCS / "temas.webp", quality=84)


def compu(nav, U):
    g = entra(nav, U, {"width": 1360, "height": 800}, 1.5, True)
    g.evaluate("sigue('plan')")
    g.wait_for_timeout(600)
    x = Image.open(io.BytesIO(g.screenshot())).convert("RGB")
    x.putalpha(redondo(x, 26))
    x.save(DOCS / "plan.webp", quality=84)
    g.context.close()


if __name__ == "__main__":
    que = sys.argv[1:] or ["corto", "voz", "largo", "fotos"]
    with sync_playwright() as p:
        nav, d = p.chromium.launch(args=["--use-fake-device-for-media-stream", "--use-fake-ui-for-media-stream"]), persona()
        oye(d)
        U = sirve(d)
        if "corto" in que:
            corto(nav, U)
        if "voz" in que:
            con_voz(nav, U)
        if "fotos" in que:
            temas(nav, U)
            compu(nav, U)
            donde(nav, U)
        if "largo" in que:
            largo(nav, d, U)
