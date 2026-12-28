"""Arma app/web/lima.json, el mapa sin internet, con datos de OpenStreetMap (licencia ODbL).

  python3 docs/mapa.py vias.json costa.json nombres.json     (respuestas de Overpass, con `out geom` y `out center`)

Cada línea: [clase, nombre o "", lat0, lon0, dlat, dlon, ...] en diezmilésimas de grado (unos 11 m)."""
import json
import sys
from collections import defaultdict
from math import cos, hypot, radians
from pathlib import Path

E, K = 10_000, cos(radians(12.05))
CLASE = {"motorway": 0, "trunk": 0, "primary": 1, "secondary": 2}


def simple(p, tol=1.3):
    """Douglas-Peucker, sin recursión."""
    deja, pila = {0, len(p) - 1}, [(0, len(p) - 1)]
    while pila:
        a, b = pila.pop()
        (y1, x1), (y2, x2) = p[a], p[b]
        dx, dy = (x2 - x1) * K, y2 - y1
        n, peor, i = hypot(dx, dy), 0, None
        for j in range(a + 1, b):
            ex, ey = (p[j][1] - x1) * K, p[j][0] - y1
            d = abs(dx * ey - dy * ex) / n if n else hypot(ex, ey)
            if d > peor:
                peor, i = d, j
        if peor > tol:
            deja.add(i)
            pila += [(a, i), (i, b)]
    return [p[i] for i in sorted(deja)]


def une(tramos):
    """Junta los tramos que siguen uno al otro: menos líneas y mejor simplificadas."""
    inicio, usado, sale = defaultdict(list), set(), []
    for i, t in enumerate(tramos):
        inicio[t[0]].append(i)
    fines = {t[-1] for t in tramos}
    for i in sorted(range(len(tramos)), key=lambda i: tramos[i][0] in fines):
        if i in usado:
            continue
        usado.add(i)
        t = list(tramos[i])
        while (j := next((j for j in inicio[t[-1]] if j not in usado), None)) is not None:
            usado.add(j)
            t += tramos[j][1:]
        sale.append(t)
    return sale


def linea(clase, nombre, p):
    q = [(round(a * E), round(b * E)) for a, b in p]
    q = simple([x for i, x in enumerate(q) if not i or x != q[i - 1]])
    if len(q) < 2:
        return None
    return [clase, nombre, *q[0], *(v for a, b in zip(q, q[1:]) for v in (b[0] - a[0], b[1] - a[1]))]


vias, costa, nombres = (json.loads(Path(f).read_text())["elements"] for f in sys.argv[1:4])
grupos = defaultdict(list)
for w in vias:
    grupos[CLASE[w["tags"]["highway"]], w["tags"].get("name", "")].append([(g["lat"], g["lon"]) for g in w["geometry"]])
L = [x for (c, n), t in sorted(grupos.items()) for p in une(t) if (x := linea(c, n, p))]
C = [x for p in une([[(g["lat"], g["lon"]) for g in w["geometry"]] for w in costa]) if (x := linea(3, "", p))]
N = {}
for e in nombres:
    c, n = e.get("center") or e, e["tags"].get("name")
    if n and (e["type"] == "relation" or n not in N):
        N[n] = [round(c["lat"] * E), round(c["lon"] * E), int(e["type"] == "relation")]
f = Path(__file__).resolve().parent.parent / "app/web/lima.json"
f.write_text(json.dumps({"de": "© colaboradores de OpenStreetMap", "caja": [-123500, -772000, -117500, -767500], "vias": L, "costa": C, "nombres": [[n, *v] for n, v in N.items()]}, ensure_ascii=False, separators=(",", ":")))
print(len(L), "vías,", len(C), "de costa,", len(N), "nombres,", f.stat().st_size // 1024, "KB")
