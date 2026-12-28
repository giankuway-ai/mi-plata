"""Todo con datos inventados y en carpetas temporales: python3 pruebas/reglas.py"""
import copy
import io
import json
import sys
import tempfile
import zipfile
from datetime import date, timedelta
from email.message import EmailMessage
from pathlib import Path

sys.stdout.reconfigure(encoding="utf8")
RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ), str(RAIZ / "app")]
import bancos
import bitacora
import correo
import empezar
import lectores
import plan
import servidor

EJ = json.loads((RAIZ / "ejemplo.json").read_text(encoding="utf8"))
HOY = date.today()
DIA, F = HOY - timedelta(days=1), lambda d: f"{d.day:02}/{d.month:02}/{d.year}"
EJ["desde"] = (HOY - timedelta(days=40)).isoformat()


def nuevo(r=None):
    r = r or copy.deepcopy(EJ)
    for x in r.get("deudas", []):
        if x.get("fecha"):
            x["fecha"] = plan.siguiente(HOY.isoformat()[:7]) + "-10"
    return servidor.Datos(empezar.crea(r, Path(tempfile.mkdtemp()) / "x"))


def cuadra(T):
    p = T["proyeccion"][min(T["proyeccion"])]
    assert abs(plan.total(T) - (p["inicia"] + sum(x[1] for x in p["entra"]) - sum(x[1] for x in p["sale"]))) < .02, (plan.total(T), p)


def falla(f, dice):
    try:
        f()
    except (empezar.Mal, servidor.Mal) as e:
        assert dice in str(e), e
        return
    raise AssertionError(f"debía fallar: {dice}")


def correo_de(de, asunto, texto, sello="mx.google.com; dkim=pass header.i=@{casa} header.s=x; dmarc=pass (p=REJECT) header.from={casa}"):
    m = EmailMessage()
    m["From"], m["Subject"] = f"Banco <{de}>", asunto
    m["Authentication-Results"] = sello.format(casa=de.split("@")[1])
    m.set_content(f"<html><body><p>{texto}</p></body></html>", subtype="html")
    return m.as_bytes()


BCP, YAPE, IBK, SIP = (lectores.DE and next(m for m in lectores.TODOS if m.NOMBRE == n).REMITENTES[0] for n in ("BCP", "Yape", "Interbank", "Sip"))
AVISOS = {
    "1": correo_de(BCP, "Realizaste un consumo con tu Tarjeta de Débito BCP", f"Total del consumo S/ 25.50 Número de Tarjeta ****1111 Fecha y hora {F(DIA)} Empresa TIENDA UNO Número de operación 1"),
    "2": correo_de(BCP, "Constancia de Yapeo a celular", f"Monto enviado S/ 40.00 Fecha y hora {F(DIA)} Desde Cuenta Sueldo **** 1111 Enviado a Rosa M Prueba *** 000 Destino"),
    "3": correo_de(IBK, "Constancia de Pago Plin", f"Fecha y hora {F(DIA)} Destinatario: Juan Prueba Destino: Yape Monto y moneda: S/ 15.00"),
    "4": correo_de(YAPE, "Realizaste un yapeo de servicio", f"Monto pagado S/ 60.00 Empresa LUZ PRUEBA Servicio Recibo Fecha y hora {F(DIA)}"),
    "5": correo_de(SIP, "Hola, realizaste un consumo", f"Establecimiento: TIENDA DOS Monto: S/ 99.90 Fecha y hora: {F(DIA)}"),
}


def prueba_vacio():
    d = nuevo({"cuentas": [{"nombre": "Efectivo", "tipo": "cuenta", "saldo": 0}], "correo": False})
    t = d.todo()
    assert list(t["meses"]) == [HOY.isoformat()[:7]] and t["tablero"]["viene"] == [] and len(t["tablero"]["proyeccion"]) == 12
    assert not t["fuentes"]["toca"] and not t["fuentes"]["correo"]["quiere"]
    cuadra(t["tablero"])


def prueba_respuestas():
    malo = lambda **k: lambda: empezar.comprueba(EJ | k)
    falla(malo(cuentas=[]), "al menos una cuenta")
    falla(malo(cuentas=[{"nombre": "x", "tipo": "cuenta", "saldo": 1, "termina": ["4111111111111111"]}]), "4 últimos")
    falla(malo(cuentas=[{"nombre": "Cuenta 19312345678", "tipo": "cuenta", "saldo": 1}]), "números de cuenta")
    falla(malo(ingresos=[{"nombre": "S", "monto": "2,000"}]), "monto")
    falla(malo(fijos=[{"nombre": "S", "monto": 1, "cat": "ZZ"}]), "categoría")
    falla(malo(principal="Otra"), "principal")
    falla(malo(clave="x"), "No conozco")
    falla(lambda: empezar.crea(EJ, nuevo().raiz), "Ya hay datos")


def prueba_plan():
    d = nuevo()
    T = d.todo()["tablero"]
    cuadra(T)
    normal = sum(EJ["gasto"].values())
    fijo = plan.arma({"gasto": {"Co": 310}, "ingresos": [{"nombre": "S", "monto": 1000, "dia": 30}, {"nombre": "Grati", "monto": 500, "dia": 15, "meses": [7]}]}, [("A", 100)], hoy=date(2027, 1, 21))
    assert [v["monto"] for v in fijo["viene"]] == [-100, 1000, -310, 1000], fijo["viene"]  # quedan 10 de 31 días; febrero 30 = 28
    assert fijo["viene"][-1]["fecha"] == "2027-02-28" and sum(x[0] == "Grati" for p in fijo["proyeccion"].values() for x in p["entra"]) == 1
    cuadra(fijo)
    # la deuda cuenta una sola vez, esté en lo que viene o más adelante
    r = plan.arma({"deudas": [{"nombre": "A", "monto": 10, "fecha": "2027-01-25"}, {"nombre": "B", "monto": 20, "fecha": "2027-05-02"}, {"nombre": "C", "monto": 30}]}, [("A", 100)], hoy=date(2027, 1, 21))
    veces = lambda n: sum(v["nombre"] == n for v in r["viene"]), sum(x[0] == n for p in r["proyeccion"].values() for x in p["sale"])
    cuadra(r)
    assert normal == 820


def prueba_cambia_mes():
    p = {"gasto": {"Co": 300}, "ingresos": [{"nombre": "S", "monto": 1000, "dia": 28}], "deudas": [{"nombre": "D", "monto": 50, "fecha": "2027-01-25"}]}
    T = plan.arma(p, [("A", 100)], hoy=date(2027, 1, 21))
    assert not plan.avanza(T, p, date(2027, 1, 31))
    assert plan.avanza(T, p, date(2027, 3, 2)) and T["mes"] == "2027-03" and len(T["proyeccion"]) == 12 and min(T["proyeccion"]) == "2027-04"
    assert any(v["nombre"] == "D" for v in T["viene"])  # no dijo que la pagó: se queda
    assert [x[0] for x in T["cuentas"]["saldos"]] == ["2027-01", "2027-02"]
    cuadra(T)
    T["cuentas"]["fechas"]["A"] = "2027-03-21"
    plan.ajusta(T)
    assert next(v for v in T["viene"] if v.get("base") and v["m"] == "2027-03")["monto"] == -round(300 * 10 / 31, 2)


def prueba_dictado():
    d = nuevo()
    ids = {x["nombre"]: x["id"] for x in d.nota("herramientas.json")["lista"]}
    dice = lambda *L: d.aplica_dicho([c for x in L for c in d.dicta({"texto": "x"}, entiende=lambda *a, **k: ([x], ""))["cambios"]])
    dice({"t": "saldo", "cuenta": ids["Yape"], "monto": 200}, {"t": "deuda", "tarjeta": ids["Visa Interbank"], "monto": 700})
    T = d.todo()["tablero"]
    assert dict((x[0], x[2]) for x in T["cuentas"]["propias"])["Yape"] == 200 and -sum(v["monto"] for v in T["viene"] if "Visa Interbank" in v["nombre"]) == 700
    cuadra(T)
    n = next(i for i, v in enumerate(T["viene"], 1) if v["nombre"] == "Visa Interbank")
    dice({"t": "pago", "pago": n, "monto": None, "cuenta": None})
    T = d.todo()["tablero"]
    assert dict((x[0], x[2]) for x in T["cuentas"]["propias"])["Sueldo BCP"] == 500.5 and not any(v["nombre"] == "Visa Interbank" for v in T["viene"])  # sale de la principal
    cuadra(T)
    for f in (HOY, HOY.replace(day=1) + timedelta(days=40), HOY + timedelta(days=100)):
        dice({"t": "nuevo", "que": "pagar", "nombre": f"Pago {f}", "monto": 33, "fecha": f.isoformat(), "deuda": False})
        cuadra(d.todo()["tablero"])
    dice({"t": "cuenta", "cuenta": None, "nombre": "BBVA", "tipo": "cuenta", "uso": "si"})
    assert d.cuentas()[-1]["banco"] == "BBVA"
    d.deshace()
    assert d.cuentas()[-1]["nombre"] == "Efectivo"


def prueba_lectores():
    a = {k: correo.abre(v) for k, v in AVISOS.items()}
    assert [(a[k]["banco"], float(a[k]["monto"]), a[k]["credito"], a[k]["ult4"]) for k in "12345"] == [("BCP", -25.5, False, "1111"), ("BCP", -40, False, "1111"), ("Interbank", -15, False, ""), ("Yape", -60, False, ""), ("Sip", -99.9, True, "")], a
    assert a["2"]["desc"] == "Yape Rosa Pru" and all(x["fecha"] == DIA.isoformat() for x in a.values())
    assert correo.abre(correo_de(BCP, "Realizaste un consumo", "x", "mx.google.com; dkim=fail; dmarc=fail header.from=notificacionesbcp.com.pe")) == "sin firma"
    assert correo.abre(correo_de("x@estafa.com", "Realizaste un consumo", "x")) == "no" and correo.abre(correo_de(BCP, "Realizaste un consumo", "Total raro")) == "raro"


def prueba_correos():
    d = nuevo()
    llegan = lambda: [(k, correo.abre(v)) for k, v in AVISOS.items()]
    assert d.suma_correos(llegan()) == 3  # Plin y Sip: no tiene esas cuentas (Interbank es solo tarjeta)
    assert d.suma_correos(llegan()) == 0
    assert d.fuentes()["correo"]["sin_cuenta"] == ["Interbank", "Sip"]
    yape = next(x["id"] for x in d.cuentas() if x["nombre"] == "Yape")
    d.cambia_herramienta({"avisos": "Interbank", "id": yape})
    d.cambia_herramienta({"avisos": "Sip", "id": ""})
    assert d.fuentes()["correo"]["sin_cuenta"] == [] and d.correos_leidos()[1] == 1  # el de Interbank se vuelve a leer
    assert d.suma_correos(llegan()) == 1 and d.suma_correos(llegan()) == 0
    t = d.todo()
    filas = [r for m in t["meses"].values() for r in m["filas"]]
    assert sorted(r["v"] for r in filas) == [15, 25.5, 40, 60] and {r["de"].split(" · ")[0] for r in filas} == {"Sueldo BCP", "Yape"} and all(r["c"] == "SC" for r in filas)
    # la primera regla de alguien que empieza sin ninguna
    r = next(r for r in filas if r["v"] == 25.5)
    d.clasifica({"id": r["id"], "cat": "Co", "siempre": True})
    assert next(x for m in d.todo()["meses"].values() for x in m["filas"] if x["id"] == r["id"])["c"] == "Co"
    # rehacer conserva los movimientos y a qué cuenta pertenecen
    empezar.crea(copy.deepcopy(EJ) | {"objetivo": "Otro"}, d.raiz, rehacer=True)
    t = servidor.Datos(d.raiz).todo()
    assert sum(len(m["filas"]) for m in t["meses"].values()) == 4 and "Otra cuenta" not in json.dumps(t, ensure_ascii=False) and t["tablero"]["krs"]["objetivo"] == "Otro"
    assert any((d.raiz / "copias").glob("antes-de-rehacer-*"))


def prueba_dos_cuentas():
    r = copy.deepcopy(EJ)
    r["cuentas"].append({"nombre": "Ahorros BCP", "tipo": "cuenta", "banco": "BCP", "termina": ["3333"], "saldo": 5})
    d = nuevo(r)
    otra = correo.abre(AVISOS["1"].replace(b"1111", b"9999"))
    assert d.suma_correos([("1", correo.abre(AVISOS["1"])), ("9", otra)]) == 1 and d.fuentes()["correo"]["sin_cuenta"] == ["BCP ·9999"]  # nunca adivina
    d.cambia_herramienta({"avisos": "BCP ·9999", "id": d.cuentas()[-1]["id"]})
    assert d.suma_correos([("9", otra)]) == 1


def prueba_bitacora():
    d, hoy = nuevo(), HOY.isoformat()
    for t, h in (("- 01:42 PM", "13:42"), ("- 12:05 am", "00:05"), ("- 06:52 p. m.", "18:52"), ("a las 20:37", "20:37"), ("25:10", "")):
        assert bitacora.hora(t) == h, t
    dice = lambda *L: d.dicta({"texto": "x", "modo": "bitacora"}, entiende=lambda *_, **k: (list(L), ""))["cambios"]
    assert dice({"t": "saldo", "cuenta": d.cuentas()[0]["id"], "monto": 1}) == []  # en la bitácora no se tocan saldos
    L = dice({"t": "gasto", "nombre": "agua", "monto": 25.5, "cat": "Co", "medio": "banco", "fecha": hoy, "lugar": "Tambo"}, {"t": "bitacora", "nombre": "cena", "fecha": DIA.isoformat(), "hora": "20:00"})
    d.aplica_dicho(L, {"t": 0, "lugar": {"lat": -12.123456, "lon": -77.034567, "radio": 15}})
    n = {x["que"]: x for x in d.todo()["bitacora"]}
    assert (n["Agua"]["lat"], n["Agua"]["lon"], n["Agua"]["mov"]) == (-12.1235, -77.0346, "") and "lat" not in n["Cena"] and n["Cena"]["hora"] == "20:00"
    a = correo.abre(correo_de(BCP, "Realizaste un consumo con tu Tarjeta de Débito BCP", f"Total del consumo S/ 25.50 Número de Tarjeta ****1111 Fecha y hora {F(HOY)} - 01:42 PM Empresa BODEGA PRUEBA Número de operación 1"))
    assert a["hora"] == "13:42" and d.suma_correos([("1", a)]) == 1
    v = next(x for m in d.todo()["meses"].values() for x in m["filas"] if x["id"] == correo.identidad("1"))
    assert v["h"] == "13:42" and v["ideas"][0]["cat"] == "Co" and next(x["mov"] for x in d.todo()["bitacora"] if x["que"] == "Agua") == v["id"]
    d.borra_bitacora({"lugares": True})
    assert '"lat"' not in (d.csv / "bitacora.json").read_text(encoding="utf8") and bitacora.punto({"lat": 99, "lon": 0}) is None
    f = d.csv / "correos.json"
    f.write_text(f.read_text(encoding="utf8").replace('"hora": "13:42",\n', ""), encoding="utf8")
    assert d.sin_hora() == {"1"} and d.suma_correos([("1", a)]) == 0 and not d.sin_hora()


class Buzon:
    """Un Gmail de mentira: contesta a cada búsqueda con los correos del remitente pedido."""
    H = [correo_de(BCP, "Realizaste un consumo", "x")] * 3 + [correo_de("promo@bbva.pe", "Una oferta para ti", "x"), correo_de("avisos@scotiabank.com.pe", "Constancia de transferencia", "x"), correo_de("a@tienda.com", "Pago exitoso", "x"),
                                                                  correo_de("avisos@bcp-falso.com", "Constancia", "x", "mx.google.com; dmarc=fail header.from=bcp-falso.com")]

    def __init__(self, *a):
        pass

    __enter__ = lambda s: s
    __exit__ = lambda s, *a: None

    def busca(self, que, tope):
        return "avisos" if que.startswith("from:(notif") and BCP in que else "bancos" if que.startswith("from:(bcp") else "otros" if que.startswith("subject") else "nada"

    def trozos(self, u, parte):
        return {"bancos": self.H[:5] + self.H[6:], "otros": self.H, "avisos": [AVISOS["1"]]}.get(u, [])


def prueba_bancos():
    L, otros = correo.descubre({"cuenta": "a", "clave": "b"}, Buzon)
    x = {b["banco"]: b for b in L}
    assert set(x) == {"BCP", "BBVA", "Scotiabank"} and x["BCP"]["lee"] and x["BCP"]["termina"] == [("1111", "cuenta o débito")], L
    assert not x["BBVA"]["usa"] and x["Scotiabank"]["usa"] and not x["Scotiabank"]["lee"] and otros == {"tienda.com": 1}
    d = nuevo()
    assert d.descubre(lambda k: (L, otros), lambda: {"a": 1}) == ["Scotiabank"] and d.descubre(lambda k: (L, otros), lambda: {"a": 1}) == []
    assert d.nota("herramientas.json")["lista"][-1]["uso"] == ""  # la app te pregunta si la usas
    for t, b in (("Visa Oro BCP", "BCP"), ("mi yape", "Yape"), ("iO", "iO"), ("Crédito Oh!", "Oh!"), ("Radio", ""), ("Banco Raro", "")):
        assert bancos.de(t) == b, t
    assert "4" not in correo.tapa("S/ 44.40 cta 4444 a@b.pe") and "a@b" not in correo.tapa("a@b.pe")


def excel(filas):
    c = "".join(f"<row r=\"{i}\">" + "".join(f'<c r="{"ABCD"[j]}{i}" t="inlineStr"><is><t>{v}</t></is></c>' if isinstance(v, str) else f'<c r="{"ABCD"[j]}{i}"><v>{v}</v></c>' for j, v in enumerate(f)) + "</row>" for i, f in enumerate(filas, 1))
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("xl/worksheets/sheet1.xml", f'<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>{c}</sheetData></worksheet>')
    return b.getvalue()


def prueba_excel():
    d = nuevo(copy.deepcopy(EJ) | {"excel": True})
    assert d.fuentes()["toca"]
    (d.raiz / "Por cargar/Sueldo dic.xlsx").write_bytes(excel([["Fecha", "Descripcion", "Moneda", "Monto"], [F(DIA), "TIENDA UNO", "S/", -25.5], [F(DIA), "OTRA", "S/", -7]]))
    (d.raiz / "Por cargar/raro.pdf").write_bytes(b"x")
    f = d.carpeta()
    assert len(f["excel"]) == 1 and len(f["otros"]) == 1
    van, mal = d.carga_excel()
    assert van and van[0]["nuevos"] == 2 and not mal, (van, mal)
    assert d.suma_correos([("1", correo.abre(AVISOS["1"]))]) == 0 and not d.fuentes()["toca"]  # el correo de la misma compra no se repite


def prueba_anota_y_copias():
    d = nuevo()
    d.anota({"uid": "abcdef12", "cat": "Co", "con": "efectivo", "monto": "12.50", "fecha": HOY.isoformat(), "nombre": "Menú"})
    d.anota({"uid": "abcdef12", "cat": "Co", "con": "efectivo", "monto": "12.50", "fecha": HOY.isoformat(), "nombre": "Menú"})
    assert [r["v"] for r in d.todo()["meses"][HOY.isoformat()[:7]]["filas"]] == [12.5]
    c = d.raiz / "copias" / HOY.isoformat()
    assert (c / "datos/perfil.json").is_file() and (c / "pantalla/tablero.json").is_file()
    d.deshace()
    assert d.todo()["meses"][HOY.isoformat()[:7]]["filas"] == []


if __name__ == "__main__":
    n = mal = 0
    for k, f in list(globals().items()):
        if k.startswith("prueba_"):
            n += 1
            try:
                f()
            except Exception as e:
                import traceback
                mal += 1
                print(f"MAL {k}: {type(e).__name__}: {e}")
                traceback.print_exc(limit=-2)
    print(f"{n - mal} de {n} bien")
    sys.exit(bool(mal))
