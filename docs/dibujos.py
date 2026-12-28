"""La portada y el diagrama animados del README: uv run --with fonttools --with brotli python docs/dibujos.py"""
import base64
import io
from pathlib import Path

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont

DOCS = Path(__file__).resolve().parent
M = "M130 372V222l92 88 160-168v230"


def letra(texto):
    """Onest dentro del SVG, solo con las letras que usa: GitHub no deja cargar nada de afuera."""
    t, o = TTFont(DOCS.parent / "app/web/onest.woff2"), Options()
    o.flavor = "woff2"
    s = Subsetter(o)
    s.populate(text=texto)
    s.subset(t)
    b = io.BytesIO()
    t.flavor = "woff2"
    t.save(b)
    return base64.b64encode(b.getvalue()).decode()


def svg(nombre, W, H, titulo, estilo, cuerpo):
    fuente = f"@font-face{{font-family:O;src:url(data:font/woff2;base64,{letra(cuerpo)}) format('woff2');font-weight:100 900}}"
    calma = "@media (prefers-reduced-motion:reduce){*{animation:none!important}.pt{display:none}}"
    (DOCS / nombre).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{titulo}"><style>{fuente}text{{font-family:O,system-ui,sans-serif}}{estilo}{calma}</style>{cuerpo}</svg>\n', encoding="utf8")


def portada():
    alto = [70, 96, 84, 128, 118, 160, 150, 196, 184, 232, 252, 286]
    barras = "".join(f'<rect class="b" style="animation-delay:{.25 + i * .07:.2f}s" x="{640 + i * 44}" y="{360 - v}" width="30" height="{v}" rx="7" fill="url(#v)" opacity="{.35 + i * .05:.2f}"/>' for i, v in enumerate(alto))
    linea = "M" + " L".join(f"{655 + i * 44} {342 - v}" for i, v in enumerate(alto))
    svg("portada.svg", 1200, 400, "Mi plata: tu plata, clara. En tu propia PC.",
        ".b{transform-box:fill-box;transform-origin:50% 100%;animation:c .9s cubic-bezier(.2,.8,.2,1) both}@keyframes c{from{transform:scaleY(0)}}.l{stroke-dasharray:1;animation:l 1.6s .9s ease-out both}@keyframes l{from{stroke-dashoffset:1}}.t{animation:t .8s cubic-bezier(.2,.8,.2,1) both}@keyframes t{from{opacity:0;transform:translateY(14px)}}.g{animation:g 7s ease-in-out infinite alternate}@keyframes g{to{transform:translate(-60px,26px)}}.p{transform-box:fill-box;transform-origin:center;animation:p 2.4s 2.4s ease-out infinite}@keyframes p{0%{transform:scale(1);opacity:.5}70%,to{transform:scale(3.2);opacity:0}}",
        f'''<defs><linearGradient id="v" x2="0" y2="1"><stop stop-color="#8ff0c2"/><stop offset="1" stop-color="#3f9f78"/></linearGradient><radialGradient id="h"><stop stop-color="#7fd9b0" stop-opacity=".28"/><stop offset="1" stop-color="#7fd9b0" stop-opacity="0"/></radialGradient><clipPath id="k"><rect width="1200" height="400" rx="28"/></clipPath></defs>
<g clip-path="url(#k)"><rect width="1200" height="400" fill="#101318"/><ellipse class="g" cx="960" cy="110" rx="430" ry="260" fill="url(#h)"/><path d="M620 360h540" stroke="#2b333c"/>{barras}<path class="l" pathLength="1" d="{linea}" fill="none" stroke="#f1f4f6" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><circle class="p" cx="1139" cy="56" r="8" fill="#8ff0c2"/><circle cx="1139" cy="56" r="8" fill="#f1f4f6"/>
<g class="t"><rect x="70" y="76" width="64" height="64" rx="17" fill="#20262e"/><g transform="translate(76 82) scale(.102)"><path d="{M}" fill="none" stroke="#7fd9b0" stroke-width="56" stroke-linecap="round" stroke-linejoin="round"/></g></g>
<text class="t" style="animation-delay:.12s" x="68" y="222" font-size="76" font-weight="750" letter-spacing="-2.500" fill="#f1f4f6">Mi plata</text><text class="t" style="animation-delay:.24s" x="70" y="272" font-size="25" fill="#b4bdc6">Cuánto tienes, qué viene y cuándo</text><text class="t" style="animation-delay:.3s" x="70" y="306" font-size="25" fill="#b4bdc6">llegas a tus metas. En tu propia PC.</text></g>''')


def diagrama():
    cajas = {"a": (40, 60, "Correo del banco", "BCP, Yape, Plin, Sip"), "b": (40, 160, "Excel del BCP", "opcional"), "c": (40, 260, "Tú", "efectivo y «Hablar»"), "e": (850, 60, "Estado", "cómo estás hoy"), "f": (850, 160, "Gastos", "en qué se va"), "g": (850, 260, "Plan", "los próximos 12 meses")}
    caja = lambda x, y, t, s: f'<rect x="{x}" y="{y}" width="250" height="72" rx="16" fill="#1a1f26" stroke="#323b45"/><text x="{x + 20}" y="{y + 32}" font-size="19" font-weight="650" fill="#f1f4f6">{t}</text><text x="{x + 20}" y="{y + 55}" font-size="15" fill="#a4adb6">{s}</text>'
    rutas = [f"M290 {cajas[k][1] + 36}C360 {cajas[k][1] + 36} 360 196 420 196" for k in "abc"] + [f"M720 196C780 196 780 {cajas[k][1] + 36} 850 {cajas[k][1] + 36}" for k in "efg"]
    lineas = "".join(f'<path d="{r}" fill="none" stroke="#7fd9b0" stroke-width="2" opacity=".35"/>' for r in rutas)
    puntos = "".join(f'<circle class="pt" r="5" fill="#8ff0c2" opacity="0"><animateMotion dur="3.600s" begin="{(0 if i < 3 else 1.5) + i % 3 * .35:.2f}s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.4;1" calcMode="linear" path="{r}"/><animate attributeName="opacity" dur="3.600s" begin="{(0 if i < 3 else 1.5) + i % 3 * .35:.2f}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;.05;.36;.4;1"/></circle>' for i, r in enumerate(rutas))
    svg("diagrama.svg", 1140, 392, "Tus fuentes entran a Mi plata, en tu PC, y salen como estado, gastos y plan", ".x{animation:x 3.6s ease-in-out infinite}@keyframes x{50%{stroke-opacity:.35}}",
        f'''<rect width="1140" height="392" rx="28" fill="#101318"/>{lineas}<rect class="x" x="420" y="86" width="300" height="220" rx="24" fill="#16201d" stroke="#7fd9b0" stroke-width="2"/><g transform="translate(537 104) scale(.13)"><path d="{M}" fill="none" stroke="#7fd9b0" stroke-width="56" stroke-linecap="round" stroke-linejoin="round"/></g><text x="570" y="196" text-anchor="middle" font-size="24" font-weight="700" fill="#f1f4f6">Tu PC</text>{"".join(f'<text x="570" y="{226 + i * 25}" text-anchor="middle" font-size="16" fill="#b4bdc6">{t}</text>' for i, t in enumerate(("une sin repetir", "clasifica con tus reglas", "calcula tu plan")))}{"".join(caja(*c) for c in cajas.values())}{puntos}<text x="570" y="366" text-anchor="middle" font-size="16" fill="#a4adb6">Todo se guarda aquí, en tu PC</text>''')



def correo():
    # cada aviso del banco sale del Gmail y se vuelve una fila de la misma lista
    A = [("BCP", "#ff8a3d", "Realizaste un consumo", "Bodega", "25.50"), ("Yape", "#c77dff", "Pagaste un servicio", "Luz", "60.00"), ("Interbank", "#4fd18b", "Constancia de Pago Plin", "Juan", "15.00"), ("Sip", "#6cb6ff", "Realizaste un consumo", "Farmacia", "32.90")]
    izq = der = pts = css = ""
    for i, (b, c, asunto, que, monto) in enumerate(A):
        y, d = 92 + i * 72, i * .9
        marca = lambda x, y: f'<rect x="{x}" y="{y}" width="36" height="36" rx="11" fill="{c}" fill-opacity=".18" stroke="{c}" stroke-opacity=".6"/><text x="{x + 18}" y="{y + 24}" text-anchor="middle" font-size="17" font-weight="700" fill="{c}">{b[0]}</text>'
        izq += f'<g class="a" style="animation-delay:{d:.1f}s"><rect x="40" y="{y}" width="370" height="60" rx="14" fill="#1a1f26" stroke="#323b45"/>{marca(54, y + 12)}<text x="104" y="{y + 26}" font-size="17" font-weight="650" fill="#f1f4f6">{b}</text><text x="104" y="{y + 47}" font-size="14.500" fill="#a4adb6">{asunto}</text></g>'
        der += f'<g class="f" style="animation-delay:{d + .9:.1f}s">{marca(752, y + 12)}<text x="802" y="{y + 26}" font-size="17" font-weight="650" fill="#f1f4f6">{que}</text><text x="802" y="{y + 47}" font-size="14.500" fill="#a4adb6">{b}, por correo</text><text x="1076" y="{y + 36}" text-anchor="end" font-size="18" font-weight="700" fill="#f1f4f6">S/ {monto}</text></g>'
        ruta = f"M410 {y + 30}C500 {y + 30} 480 230 540 230H600C660 230 640 {y + 30} 738 {y + 30}"
        pts += f'<path d="{ruta}" fill="none" stroke="{c}" stroke-width="2" opacity=".25"/><circle class="pt" r="5.500" fill="{c}" opacity="0"><animateMotion dur="9s" begin="{d + .1:.1f}s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.11;1" calcMode="linear" path="{ruta}"/><animate attributeName="opacity" dur="9s" begin="{d + .1:.1f}s" repeatCount="indefinite" values="0;1;1;0;0" keyTimes="0;.01;.1;.11;1"/></circle>'
    svg("correo.svg", 1140, 410, "Los avisos de BCP, Yape, Interbank y Sip que llegan a tu Gmail se juntan en una sola lista", ".a{animation:a 9s infinite}@keyframes a{0%,14%,to{stroke-opacity:1}3%{transform:translateX(6px)}7%{transform:none}}.f{animation:f 9s infinite both}@keyframes f{0%{opacity:0;transform:translateX(-16px)}5%,56%{opacity:1;transform:none}62%,to{opacity:0;transform:none}}",
        f'''<rect width="1140" height="410" rx="28" fill="#101318"/><text x="42" y="60" font-size="22" font-weight="700" fill="#f1f4f6">Tu Gmail</text><rect x="736" y="26" width="364" height="358" rx="20" fill="#16201d" stroke="#7fd9b0" stroke-width="2"/><text x="756" y="60" font-size="22" font-weight="700" fill="#f1f4f6">Mi plata</text><text x="1076" y="60" text-anchor="end" font-size="15" fill="#7fd9b0">todo junto</text>{pts}<rect x="528" y="188" width="84" height="84" rx="24" fill="#20262e" stroke="#39424c"/><g transform="translate(537 196) scale(.13)"><path d="{M}" fill="none" stroke="#7fd9b0" stroke-width="56" stroke-linecap="round" stroke-linejoin="round"/></g>{izq}{der}''')


portada()
diagrama()
correo()
