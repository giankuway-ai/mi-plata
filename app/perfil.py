"""Quién usa la app: sus cuentas, lo que gana, lo que paga y sus metas. Todo vive en su carpeta, fuera de este repositorio."""
import json
import os
import unicodedata
from pathlib import Path

RAIZ = Path(os.environ.get("MIPLATA") or Path.home() / "Mi plata")  # datos, copias y «Por cargar»
CASA = Path(os.environ.get("MIPLATA_CASA") or Path.home() / ".config/mi-plata")  # PIN, clave de Gmail y ajustes


SIN_VENTANA = 0x08000000 if os.name == "nt" else 0  # que Windows no abra una consola negra


def plano(t):
    t = unicodedata.normalize("NFD", str(t).lower())
    return "".join(c for c in t if unicodedata.category(c) != "Mn")


def lee(datos, nombre, vacio=None):
    f = Path(datos) / nombre
    return json.loads(f.read_text(encoding="utf8")) if f.is_file() else ({} if vacio is None else vacio)


def cuentas(datos):
    """Las que la persona dijo que usa."""
    return [x for x in lee(datos, "herramientas.json").get("lista", []) if x.get("uso") == "si"]


def ubica(g, L):
    """De qué cuenta es lo que dice un aviso (`banco`, `credito`, `ult4`). Devuelve la cuenta, o None si no se puede saber."""
    hay = [x for x in L if g["banco"] in [x.get("banco"), *x.get("recibe", [])]]
    exacta = [x for x in hay if g["ult4"] and g["ult4"] in x.get("termina", [])]
    if exacta:
        return exacta[0]
    mismas = [x for x in hay if (x["tipo"] == "credito") == g["credito"] or g["banco"] in x.get("sin_numero", [])]
    # una sola posible: vale, salvo que ya sepamos sus números y el aviso traiga otros
    if len(mismas) == 1 and not (g["ult4"] and mismas[0].get("termina")):
        return mismas[0]
    # sin número y con varias posibles: la que la persona eligió en la app
    return next((x for x in mismas if not g["ult4"] and g["banco"] in x.get("sin_numero", [])), None)
