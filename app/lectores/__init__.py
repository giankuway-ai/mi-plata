"""Un archivo por banco. Para agregar uno: copia `sip.py`, cambia REMITENTES y `lee`, y agrega un ejemplo inventado en pruebas/lectores.py.

Cada lector define NOMBRE, REMITENTES (direcciones exactas) y `lee(asunto, t)`, que recibe el correo ya sin etiquetas y devuelve:
- un gasto, hecho con `gasto(...)`;
- "no" si ese correo no es un gasto de la persona;
- "raro" si parecía serlo y no se pudo leer (se le avisa, nunca se adivina)."""
import importlib
import pkgutil

TODOS = [m for x in pkgutil.iter_modules(__path__) if x.name != "base" for m in [importlib.import_module(f"{__name__}.{x.name}")]]
DE = {r: m for m in TODOS for r in m.REMITENTES}
