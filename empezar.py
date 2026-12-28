#!/usr/bin/env python3
"""Prepara Mi plata en este equipo. Lo normal es que lo use tu Claude: abre Claude Code en esta carpeta y escribe /empezar.

  python3 empezar.py revisa                     qué hay instalado y qué falta
  python3 empezar.py crea respuestas.json       arma tus datos con lo que respondiste (--rehacer: los vuelve a armar y guarda una copia)
  python3 empezar.py servicio                   deja la app encendida y la prende con el equipo
  python3 empezar.py quita-servicio             lo contrario; no borra tus datos
  python3 empezar.py celular DIRECCION          la dirección que te dio Tailscale (vacío = solo este equipo)
  python3 empezar.py voz                        instala la voz a texto (unos 850 MB, funciona sin internet)"""
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.request
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI / "app"))
import cargar_excel  # noqa: E402
import correo  # noqa: E402
import perfil  # noqa: E402
import plan  # noqa: E402
import voz  # noqa: E402
from servidor import GASTOS, Datos, escribe  # noqa: E402

PUERTO, NOMBRE = 8790, "mi-plata"
MOVS = ",".join(cargar_excel.CAMPOS)
VACIOS = {"movimientos.csv": MOVS, "en_curso.csv": MOVS, "manuales.csv": "fecha,comercio,monto,categoria,marca,llega_en_estado,nota",
          "correcciones.csv": "id,fecha,cuenta,monto,categoria,monto_propio,nombre,marca,nota", "reglas.csv": "orden,patron,categoria,nombre,factor,monto_max,desde,hasta,marca,nota,cuenta",
          "ingestas.csv": "cuando,fuente,desde,hasta,nuevos,quitados"}
TIPOS = {"cuenta", "credito", "otra", "ajena"}


class Mal(Exception):
    pass


# ---------- las respuestas ----------
def numero(x, que, cero=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not (0 if cero else 0.01) <= x < 10_000_000:
        raise Mal(f"{que}: el monto debe ser un número{'' if cero else ' mayor que 0'}, sin «S/» ni comas.")
    return round(float(x), 2)


def texto(x, que, tope=40):
    t = " ".join(str(x or "").split())
    if not t or len(t) > tope:
        raise Mal(f"{que}: falta el nombre o pasa de {tope} letras.")
    if re.search(r"\d{5,}", t):
        raise Mal(f"{que}: no pongas números de cuenta, tarjeta o documento.")
    return t


def fecha(x, que):
    try:
        return date.fromisoformat(str(x)).isoformat()
    except ValueError:
        raise Mal(f"{que}: la fecha va así: 2027-01-31.") from None


def repetido(L, que):
    n = [x["nombre"].lower() for x in L]
    if len(n) != len(set(n)):
        raise Mal(f"{que}: hay dos con el mismo nombre.")


def cada_mes(L, que, cat=False):
    van = []
    for x in L or []:
        n = texto(x.get("nombre"), que)
        y = {"nombre": n, "monto": numero(x.get("monto"), n)}
        if x.get("dia") is not None:
            if not isinstance(x["dia"], int) or not 1 <= x["dia"] <= 31:
                raise Mal(f"{n}: el día va del 1 al 31.")
            y["dia"] = x["dia"]
        if x.get("meses"):
            if not all(isinstance(m, int) and 1 <= m <= 12 for m in x["meses"]):
                raise Mal(f"{n}: los meses van del 1 al 12.")
            y["meses"] = sorted(set(x["meses"]))
        for k in ("desde", "hasta"):
            if x.get(k):
                if not re.fullmatch(r"20\d\d-(0[1-9]|1[0-2])", str(x[k])):
                    raise Mal(f"{n}: «{k}» va así: 2027-06.")
                y[k] = x[k]
        if cat:
            y["cat"] = x.get("cat", "Ca")
            if y["cat"] not in GASTOS:
                raise Mal(f"{n}: la categoría es una de {', '.join(sorted(GASTOS))}.")
        van.append(y)
    repetido(van, que)
    return van


def comprueba(r):
    """(perfil, cuentas, saldos propios, saldos ajenos) o Mal con lo que hay que corregir."""
    sobra = set(r) - {"cuentas", "principal", "ingresos", "fijos", "gasto", "deudas", "metas", "objetivo", "sin", "correo", "excel", "desde"}
    if sobra:
        raise Mal(f"No conozco: {', '.join(sorted(sobra))}.")
    L, propias, ajenas = [], [], []
    for x in r.get("cuentas") or []:
        n = texto(x.get("nombre"), "Cuenta")
        if x.get("tipo") not in TIPOS:
            raise Mal(f"{n}: el tipo es uno de {', '.join(sorted(TIPOS))}.")
        fin = [str(t) for t in x.get("termina") or []]
        if any(not re.fullmatch(r"\d{4}", t) for t in fin):
            raise Mal(f"{n}: en «termina» van solo los 4 últimos números.")
        c = Datos.cuenta_nueva(n, x["tipo"], banco=x.get("banco") or "", termina=fin, recibe=list(x.get("recibe") or []))
        if x.get("excel"):
            if c["banco"] != "BCP":
                raise Mal(f"{n}: por ahora solo sé leer los Excel del BCP.")
            c["excel"] = [str(p).lower() for p in x["excel"]]
        if x.get("saldo") is not None:
            if x["tipo"] == "credito":
                raise Mal(f"{n}: lo que debes en una tarjeta va en «deudas», con ese mismo nombre.")
            v = numero(x["saldo"], n, True)
            c["saldo"] = n
            (ajenas if x["tipo"] == "ajena" else propias).append((n, v))
        L.append(c)
    if not propias:
        raise Mal("Falta al menos una cuenta con saldo. Si usa efectivo, vale una cuenta «Efectivo».")
    repetido(L, "Cuentas")
    todas = [t for c in L for t in c["termina"]]
    if len(todas) != len(set(todas)):
        raise Mal("Dos cuentas terminan en los mismos números.")
    M = {k: numero((r.get("metas") or {}).get(k) or 0, k, True) for k in ("colchon", "emergencia", "extra")}
    if M["extra"]:
        M["nombre"] = texto(r["metas"].get("nombre"), "Meta")
    if M["emergencia"] and M["emergencia"] < M["colchon"]:
        raise Mal("El fondo de emergencia incluye el colchón: no puede ser menor.")
    G = r.get("gasto") or {}
    if set(G) - GASTOS or set(r.get("sin") or []) - GASTOS:
        raise Mal(f"Las categorías son {', '.join(sorted(GASTOS))}.")
    deudas = [{"nombre": texto(x.get("nombre"), "Deuda"), "monto": numero(x.get("monto"), "Deuda")} | ({"fecha": fecha(x["fecha"], x["nombre"])} if x.get("fecha") else {}) for x in r.get("deudas") or []]
    P = {"ingresos": cada_mes(r.get("ingresos"), "Ingresos"), "fijos": cada_mes(r.get("fijos"), "Pagos fijos", True), "gasto": {c: numero(v, plan.NOMBRE[c], True) for c, v in G.items()},
         "deudas": deudas, "metas": M, "objetivo": texto(r.get("objetivo") or "Ordenar mi plata", "Objetivo", 80), "sin": sorted(set(r.get("sin") or [])), "correo": bool(r.get("correo", True)), "excel": bool(r.get("excel", False)),
         "desde": fecha(r.get("desde") or date.today().replace(day=1), "desde"), "principal": ""}
    if r.get("principal"):
        P["principal"] = next((c["id"] for c in L if c["nombre"] == r["principal"] and c["tipo"] == "cuenta"), "")
        if not P["principal"]:
            raise Mal("«principal» debe ser el nombre de una de sus cuentas.")
    return P, L, propias, ajenas


def crea(r, raiz=None, rehacer=False, hoy=None):
    """Arma la carpeta de datos. Con `rehacer` cambia el perfil y el plan, y conserva movimientos, anotaciones y reglas."""
    raiz = Path(raiz or perfil.RAIZ)
    datos, pantalla, ya = raiz / "datos", raiz / "pantalla", (raiz / "datos/perfil.json").is_file()
    if ya and not rehacer:
        raise Mal(f"Ya hay datos en {raiz}. Para cambiar las respuestas usa --rehacer: guarda una copia y conserva los movimientos.")
    P, L, propias, ajenas = comprueba(r)
    if ya:
        copia = raiz / "copias" / f"antes-de-rehacer-{time.strftime('%Y%m%d-%H%M%S')}"
        shutil.copytree(datos, copia / "datos", ignore=shutil.ignore_patterns("bitacora.json"))
        shutil.copytree(pantalla, copia / "pantalla")
        viejas = {x["nombre"].lower(): x for x in perfil.lee(datos, "herramientas.json").get("lista", [])}
        for c in L:  # el mismo nombre es la misma cuenta: sus movimientos siguen siendo suyos
            v = viejas.pop(c["nombre"].lower(), None)
            if v:
                if P["principal"] == c["id"]:
                    P["principal"] = v["id"]
                c.update(id=v["id"], busca={"cuenta": v["id"]}, termina=sorted({*c["termina"], *v.get("termina", [])}), recibe=sorted({*c["recibe"], *v.get("recibe", [])}))
        L += [v | {"uso": "no"} for v in viejas.values()]
    for d in (raiz, datos, pantalla, raiz / "Por cargar"):
        d.mkdir(parents=True, exist_ok=True)
    os.chmod(raiz, 0o700)
    for n, campos in VACIOS.items():
        if not (datos / n).exists():
            escribe(datos / n, campos + "\n")
    if not (datos / "tipo_cambio.csv").exists():
        escribe(datos / "tipo_cambio.csv", "estado,tc,origen\ndefault,3.40,valor por defecto editable\n")
    guarda = lambda f, d: escribe(f, json.dumps(d, ensure_ascii=False, indent=1) + "\n")
    guarda(datos / "herramientas.json", {"lista": L})
    guarda(pantalla / "tablero.json", plan.arma(P, propias, ajenas, hoy))
    guarda(datos / "perfil.json", P)  # al final: si algo falla antes, la app no abre a medias
    return raiz


# ---------- el equipo ----------
def revisa():
    d, llave = perfil.RAIZ / "datos", correo.lee_llave()
    hay = lambda p: "sí" if shutil.which(p) else "no"
    con_huella = True
    try:
        import cryptography  # noqa: F401
    except ImportError:
        con_huella = False
    print(json.dumps({"sistema": sys.platform, "python": sys.version.split()[0] + (" (de Microsoft Store: no sirve, instala Python.Python.3.13 con winget)" if de_la_tienda() else ""), "claude": hay("claude"), "tailscale": hay("tailscale"), "ffmpeg": hay("ffmpeg"), "huella": "sí" if con_huella else "falta el paquete cryptography de Python (opcional)",
                      "gmail": "conectado" if llave else "sin conectar", "voz": "sí" if voz.lista() else "no", "datos": str(perfil.RAIZ) if (d / "perfil.json").is_file() else "sin crear",
                      "app": "encendida" if encendida() else "apagada", "abre": f"http://localhost:{ajustes().get('puerto', PUERTO)}", "lee_solo": [m.NOMBRE for m in correo.lectores.TODOS]}, ensure_ascii=False, indent=1))


def ajustes(**cambia):
    a = perfil.lee(perfil.CASA, "config.json") | cambia
    if cambia:
        perfil.CASA.mkdir(parents=True, exist_ok=True)
        escribe(perfil.CASA / "config.json", json.dumps(a, indent=1) + "\n")
    return a


def encendida():
    """El número de proceso de la app, o 0 si está apagada."""
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{ajustes().get('puerto', PUERTO)}/api/estado", timeout=3) as r:
            return json.load(r)["proceso"]
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def unidad():
    if sys.platform == "darwin":
        return Path.home() / f"Library/LaunchAgents/{NOMBRE}.plist"
    return Path.home() / f".config/systemd/user/{NOMBRE}.service"


def en_windows(orden=None):
    """Lo que Windows prende al iniciar sesión. Sin `orden`, lo quita."""
    import winreg
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run") as k:
        if orden:
            return winreg.SetValueEx(k, NOMBRE, 0, winreg.REG_SZ, orden)
        try:
            winreg.DeleteValue(k, NOMBRE)
        except FileNotFoundError:
            pass


def apaga_windows():
    n = encendida()
    if not n:
        return
    try:
        os.kill(n, signal.SIGTERM)
    except OSError:
        pass
    for _ in range(20):
        if encendida() != n:
            return
        time.sleep(.25)
    raise Mal("No pude cerrar la app que estaba abierta. Reinicia la PC y vuelve a intentar.")


def de_la_tienda():
    """El Python de Microsoft Store guarda aparte lo que se le pide prender al inicio: no sirve aquí."""
    return os.name == "nt" and "WindowsApps" in sys.executable + sys.base_prefix


def servicio_windows():
    if de_la_tienda():
        raise Mal("Este Python es el de Microsoft Store y no puede prender la app al iniciar. Instala el normal: winget install Python.Python.3.13. Cierra la terminal, ábrela y usa: py -3.13 empezar.py servicio")
    w = Path(sys.executable).with_name("pythonw.exe")
    orden = [str(w if w.exists() else sys.executable), str(AQUI / "app" / "servidor.py")]
    apaga_windows()
    en_windows(subprocess.list2cmdline(orden))
    suelta = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP
    for extra in (subprocess.CREATE_BREAKAWAY_FROM_JOB, 0):  # que siga viva al cerrar la terminal
        try:
            subprocess.Popen(orden, creationflags=suelta | extra, cwd=Path.home(), stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except PermissionError:
            continue
    raise Mal("Windows no me dejó encender la app. Reinicia la PC: se prenderá sola.")


def servicio():
    if os.name == "nt":
        servicio_windows()
        return espera()
    f, py, app, corre = unidad(), sys.executable, AQUI / "app/servidor.py", lambda *a: subprocess.run(a, check=True)
    f.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        import plistlib
        f.write_bytes(plistlib.dumps({"Label": NOMBRE, "ProgramArguments": [py, str(app)], "RunAtLoad": True, "KeepAlive": True, "Umask": 0o077, "EnvironmentVariables": {"PATH": os.environ["PATH"]}}))
        subprocess.run(["launchctl", "unload", str(f)], capture_output=True)
        corre("launchctl", "load", str(f))
    else:
        f.write_text(f'[Unit]\nDescription=Mi plata\n\n[Service]\nExecStart="{py}" "{app}"\nEnvironment="PATH={os.environ["PATH"]}"\nRestart=on-failure\nRestartSec=5\nUMask=0077\n\n[Install]\nWantedBy=default.target\n')
        corre("systemctl", "--user", "daemon-reload")
        corre("systemctl", "--user", "enable", NOMBRE)
        corre("systemctl", "--user", "restart", NOMBRE)
    espera()


def espera():
    for _ in range(40):
        if encendida():
            return print(f"Encendida: http://localhost:{ajustes().get('puerto', PUERTO)}")
        time.sleep(.5)
    raise Mal("La app no respondió. Pruébala a mano para ver el error: python3 app/servidor.py")


def quita_servicio():
    if os.name == "nt":
        apaga_windows()
        en_windows()
        return print(f"Apagada, y ya no se prende sola. Tus datos siguen en {perfil.RAIZ}.")
    f = unidad()
    if sys.platform == "darwin":
        subprocess.run(["launchctl", "unload", str(f)], capture_output=True)
    else:
        subprocess.run(["systemctl", "--user", "disable", "--now", NOMBRE], capture_output=True)
    f.unlink(missing_ok=True)
    print(f"Ya no se prende sola. Tus datos siguen en {perfil.RAIZ}.")


def celular(d):
    d = re.sub(r"^https://|/$", "", d.strip())
    if d and not re.fullmatch(r"[a-z0-9-]+(\.[a-z0-9-]+)*\.ts\.net(:\d+)?", d):
        raise Mal("Esa no parece una dirección de Tailscale: termina en .ts.net")
    ajustes(direccion=d)
    print("Guardado. Reinicia la app: python3 empezar.py servicio")


def instala_voz():
    if not shutil.which("ffmpeg"):
        raise Mal("Falta ffmpeg. En Ubuntu: sudo apt install ffmpeg. En Mac: brew install ffmpeg. En Windows: winget install Gyan.FFmpeg, y abre otra terminal")
    d = voz.CASA
    d.mkdir(parents=True, exist_ok=True)
    py = d / "env" / voz.PY
    if not py.exists():
        subprocess.run([sys.executable, "-m", "venv", str(d / "env")], check=True)
    subprocess.run([str(py), "-m", "pip", "install", "-q", "faster-whisper"], check=True)
    subprocess.run([str(py), "-c", "import sys; from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8', download_root=sys.argv[1])", str(d / "modelos")], check=True)
    (d / "lista").touch()
    print("Lista. En la app, arrastra la gota al medio y habla.")


def main(a):
    if a == ["revisa"]:
        revisa()
    elif a[:1] == ["crea"] and len(a) > 1:
        r = json.loads(Path(a[1]).read_text(encoding="utf8"))
        raiz = crea(r, rehacer="--rehacer" in a)
        d = Datos(raiz).todo()
        T = d["tablero"]
        print(f"Listo, en {raiz}\nTienes S/ {sum(x[2] for x in T['cuentas']['propias']):,.2f}. Terminas {plan.MESES[int(min(T['proyeccion'])[5:]) - 1]} con S/ {plan.total(T):,.2f}.\nBorra {a[1]}: ya no hace falta.")
    elif a == ["servicio"]:
        servicio()
    elif a == ["quita-servicio"]:
        quita_servicio()
    elif a[:1] == ["celular"]:
        celular(a[1] if len(a) > 1 else "")
    elif a == ["voz"]:
        instala_voz()
    else:
        print(__doc__)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")  # Windows usa otra y cambia las tildes
    sys.stderr.reconfigure(encoding="utf8")
    try:
        main(sys.argv[1:])
    except Mal as e:
        sys.exit(str(e))
    except json.JSONDecodeError as e:
        sys.exit(f"El archivo de respuestas no es un JSON válido (línea {e.lineno}).")
    except subprocess.CalledProcessError as e:
        sys.exit(f"Falló: {' '.join(map(str, e.cmd))[:200]}")
