"""El plan de 12 meses, calculado con lo que la persona dijo en perfil.json. Sin adivinar: lo que no dijo, no aparece.

tablero.json guarda `cuentas` (saldos), `viene` (lo que falta de este mes y todo el próximo) y `proyeccion` (del próximo mes en adelante).
Siempre se cumple: lo que tienes + lo que viene = con cuánto cierras el próximo mes."""
import calendar
from datetime import date

NOMBRE = {"Co": "Comida", "Tr": "Transporte", "Ca": "Casa", "Pa": "Pareja", "Sa": "Salidas", "Fa": "Familia", "Pe": "Personal", "Es": "Estudios"}
MESES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
NORMAL, HASTA = "Gasto de un mes normal", 12


def siguiente(mes, n=1):
    a, m = map(int, mes.split("-"))
    k = a * 12 + m - 1 + n
    return f"{k // 12}-{k % 12 + 1:02}"


def fecha(mes, dia):
    a, m = map(int, mes.split("-"))
    return f"{mes}-{min(int(dia), calendar.monthrange(a, m)[1]):02}"


def corta(f):
    return f"{int(f[8:])} {MESES[int(f[5:7]) - 1][:3]}"


def toca(x, mes):
    """Algo que no es de todos los meses (gratificación, seguro anual) lleva `meses`: [7, 12]. `hasta`: el último mes que se paga."""
    return (not x.get("meses") or int(mes[5:]) in x["meses"]) and (not x.get("desde") or mes >= x["desde"][:7]) and (not x.get("hasta") or mes <= x["hasta"][:7])


def mes_tipo(perfil, mes):
    """Lo que entra y sale un mes cualquiera, sin deudas."""
    entra = [[x["nombre"], round(x["monto"], 2)] for x in perfil.get("ingresos", []) if toca(x, mes)]
    sale = [[x["nombre"], round(x["monto"], 2), 0, x.get("cat", "Ca")] for x in perfil.get("fijos", []) if toca(x, mes)]
    return {"entra": entra, "sale": sale + [[NOMBRE[c], round(v, 2), 0, c] for c, v in perfil.get("gasto", {}).items() if v > 0]}


def entrada(nombre, monto, m, f="", deuda=0, nota=""):
    return {"cuando": corta(f) if f else MESES[int(m[5:]) - 1].capitalize(), "nombre": nombre, "monto": round(monto, 2), "m": m} | ({"fecha": f} if f else {}) | ({"deuda": 1} if deuda else {}) | ({"nota": nota} if nota else {})


def de_plan(perfil, p, mes):
    """El mes `mes` de la proyección convertido en «lo que viene»: cobros y deudas por separado; el gasto, junto."""
    dias = {x["nombre"]: x.get("dia") for x in [*perfil.get("ingresos", []), *perfil.get("fijos", [])]}
    vence = {x["nombre"]: x.get("fecha", "") for x in perfil.get("deudas", [])}
    V = [entrada(x[0], x[1], mes, fecha(mes, dias[x[0]]) if dias.get(x[0]) else "") for x in p["entra"]]
    V += [entrada(x[0], -x[1], mes, vence.get(x[0], "") if vence.get(x[0], "")[:7] == mes else "", 1) for x in p["sale"] if len(x) > 2 and x[2]]
    resto = [x for x in p["sale"] if not (len(x) > 2 and x[2])]
    V += [entrada(x[0], -x[1], mes, fecha(mes, dias[x[0]])) for x in resto if dias.get(x[0])]
    normal = round(sum(x[1] for x in resto if not dias.get(x[0])), 2)
    return ordena(V + ([entrada(NORMAL, -normal, mes) | {"base": normal}] if normal else []))


def ajusta(T):
    """Tu gasto diario de este mes baja según hasta qué día están tus saldos: lo ya gastado ya salió de ellos."""
    mes, dias = T["mes"], [T["cuentas"]["fechas"].get(x[0], "") for x in T["cuentas"]["propias"]]
    al = min(dias, default="")  # manda el saldo más viejo
    n = calendar.monthrange(*map(int, mes.split("-")))[1]
    falta = 1 if al[:7] < mes else (n - int(al[8:])) / n if al[:7] == mes else 0
    for v in T["viene"]:
        if v.get("base") and v["m"] == mes:
            v["monto"] = -round(v["base"] * falta, 2)
    T["viene"] = [v for v in T["viene"] if v["monto"] or v.get("base")]


def ordena(V):
    # sin fecha: a medio mes, que es cuando ya se gastó la mitad
    return sorted(V, key=lambda v: (v["m"], v.get("fecha") or v["m"] + "-15", v["monto"] > 0))


def arma(perfil, saldos, ajenas=(), hoy=None):
    """El tablero de alguien que recién empieza. `saldos`: [(nombre, monto)]."""
    hoy = hoy or date.today()
    mes, h = hoy.isoformat()[:7], hoy.isoformat()
    P = {m: mes_tipo(perfil, m) | {"nota": ""} for m in (siguiente(mes, i) for i in range(1, HASTA + 1))}
    primero, V = min(P), []
    for x in perfil.get("ingresos", []):  # lo que falta de este mes
        if toca(x, mes) and x.get("dia") and fecha(mes, x["dia"]) > h:
            V.append(entrada(x["nombre"], x["monto"], mes, fecha(mes, x["dia"])))
    for x in perfil.get("fijos", []):
        if toca(x, mes) and x.get("dia") and fecha(mes, x["dia"]) > h:
            V.append(entrada(x["nombre"], -x["monto"], mes, fecha(mes, x["dia"])))
    ultimo, base = calendar.monthrange(hoy.year, hoy.month)[1], round(sum(perfil.get("gasto", {}).values()), 2)
    if base:
        V.append(entrada("Tu día a día", -base * (ultimo - hoy.day) / ultimo, mes, nota="Estimado") | {"cuando": f"Hasta el {ultimo} {MESES[hoy.month - 1][:3]}", "base": base})
    for x in perfil.get("deudas", []):
        f = x.get("fecha") or ""
        if f and f[:7] <= mes:
            V.append(entrada(x["nombre"], -x["monto"], mes, f, 1))
        else:
            P[f[:7] if f[:7] in P else primero]["sale"].append([x["nombre"], round(x["monto"], 2), 1])
    propias = [[n, "", round(v, 2)] for n, v in saldos]
    P[primero]["inicia"] = round(sum(x[2] for x in propias) + sum(v["monto"] for v in V), 2)
    M = perfil.get("metas", {})
    return {"krs": {"objetivo": perfil.get("objetivo") or "Ordenar mi plata", "plazo": f"desde {MESES[hoy.month - 1]} de {hoy.year}", "deuda": round(sum(x["monto"] for x in perfil.get("deudas", [])), 2), "colchon": M.get("colchon", 0)},
            "viene": ordena(V) + de_plan(perfil, P[primero], primero), "mes": mes, "aviso": "",
            "cuentas": {"al": corta(h), "propias": propias, "ajenas": [[n, "No es tu plata, no se suma", round(v, 2)] for n, v in ajenas], "saldos": [], "fechas": {n: h for n, _ in [*saldos, *ajenas]}},
            "metas": {"colchon": M.get("colchon", 0), "emergencia": max(M.get("emergencia", 0), M.get("colchon", 0)), "extra": M.get("extra", 0), "nombre": M.get("nombre") or "Tu meta"},
            "ingresos": {}, "proyeccion": P, "notasMes": {}, "sin": perfil.get("sin", [])}


def total(T):
    return round(sum(x[2] for x in T["cuentas"]["propias"]) + sum(v["monto"] for v in T["viene"]), 2)


def avanza(T, perfil, hoy=None):
    """Cambió el mes: lo que era «el próximo» pasa a ser este y se agrega uno al final. Devuelve True si cambió algo.

    Lo que tenía fecha o era deuda y no marcaste como pagado se queda, para que decidas; el gasto diario del mes cerrado se va."""
    ahora, cambio = (hoy or date.today()).isoformat()[:7], False
    while T["mes"] < ahora:
        viejo, P = T["mes"], T["proyeccion"]
        nuevo = siguiente(viejo)
        T["cuentas"]["saldos"].append([viejo, round(sum(x[2] for x in T["cuentas"]["propias"]), 2)])
        V = [v for v in T["viene"] if v["m"] == nuevo or v.get("fecha") or v.get("deuda")]
        P.pop(nuevo, None)
        final = siguiente(max(P) if P else nuevo)
        while len(P) < HASTA:
            P[final] = mes_tipo(perfil, final) | {"nota": ""}
            final = siguiente(final)
        primero = min(P)
        P[primero]["inicia"] = round(sum(x[2] for x in T["cuentas"]["propias"]) + sum(v["monto"] for v in V), 2)
        T["viene"], T["mes"], cambio = V + de_plan(perfil, P[primero], primero), nuevo, True
    return cambio
