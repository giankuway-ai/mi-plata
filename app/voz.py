"""De tu voz a texto dentro de este equipo, con Whisper. Es opcional: se instala con `python3 empezar.py voz`.

El audio entra por memoria, nunca se guarda en disco, y el programa se cierra al terminar para no ocupar memoria."""
import os
import subprocess
import sys
import threading
from pathlib import Path

try:
    from perfil import CASA as AJUSTES, SIN_VENTANA
except ImportError:  # corre aislado, solo para transcribir
    AJUSTES, SIN_VENTANA = Path(), 0

CASA = AJUSTES / "voz"
PY = "Scripts/python.exe" if os.name == "nt" else "bin/python"
MAXIMO = 90  # segundos; la página deja de grabar a los 60
AYUDA = "Yape, Plin"
turno = threading.Lock()


class Falla(Exception):
    pass


def lista(casa=CASA):
    return (casa / "lista").exists() and (casa / "env" / PY).exists()


def texto(audio, nombre="", casa=CASA):
    """Lo que dice el audio, o "" si no se entiende. `nombre`: la persona o tienda, para que la escriba bien."""
    if not turno.acquire(blocking=False):
        raise Falla("Estoy pasando otro audio a texto. Espera un momento.")
    try:
        p = subprocess.run([str(casa / "env" / PY), "-I", "-X", "utf8", __file__, str(casa / "modelos")], input=audio, capture_output=True, timeout=100, creationflags=SIN_VENTANA,
                           env=os.environ | {"HF_HUB_OFFLINE": "1", "PLATA_AYUDA": ", ".join(x for x in (nombre, AYUDA) if x)})
    except (OSError, subprocess.SubprocessError):
        raise Falla("No pude pasar tu voz a texto. Escríbelo aquí.") from None
    finally:
        turno.release()
    if p.returncode:
        raise Falla("No pude leer ese audio. Prueba otra vez o escríbelo.")
    return p.stdout.decode().strip()


def _main(modelos):
    import re

    import numpy as np
    from faster_whisper import WhisperModel
    a = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-t", str(MAXIMO), "-f", "f32le", "-ac", "1", "-ar", "16000", "-"], stdin=sys.stdin.buffer, capture_output=True, check=True).stdout
    m, onda, ayuda = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=4, download_root=modelos), np.frombuffer(a, dtype=np.float32), os.environ.get("PLATA_AYUDA")
    oye = lambda ayuda: " ".join(p.text.strip() for p in m.transcribe(onda, language="es", vad_filter=True, beam_size=5, condition_on_previous_text=False, hotwords=ayuda)[0] if re.search(r"\w", p.text))
    t, pistas = oye(ayuda), {x.lower() for x in re.findall(r"\w+", ayuda or "")}
    P = re.findall(r"\w+", t.lower())
    if len(P) > 1 and sum(x in pistas for x in P) >= .7 * len(P):  # con ruido repite la ayuda: eso no lo dijo nadie
        t = oye(None)
    print(t)


if __name__ == "__main__":
    _main(sys.argv[1])
