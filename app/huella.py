"""Entrar con la huella del celular (WebAuthn). La huella nunca sale del equipo: aquí solo llega una firma, y se comprueba con la clave pública que se guardó al activarla."""
import base64
import hashlib
import json

try:  # viene con Ubuntu (python3-cryptography); si falta, queda solo el PIN
    from cryptography.exceptions import InvalidSignature
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.hashes import SHA256
    from cryptography.hazmat.primitives.serialization import load_der_public_key
    HAY = True
except ImportError:
    HAY = False

PRESENTE, VERIFICADO, CON_CLAVE = 1, 4, 64


class No(ValueError):
    pass


def de64(t):
    return base64.urlsafe_b64decode(t + "=" * (-len(t) % 4))


def reto(p):
    """El reto que dice haber firmado el equipo. Falta comprobar que sea uno nuestro."""
    return str(json.loads(de64(p["datos"]))["challenge"])


def revisa(p, tipo, origen):
    """Que sea para esta app, en este momento, y que el equipo haya verificado a la persona."""
    d, auth = json.loads(de64(p["datos"])), de64(p["auth"])
    sitio = origen.split("://")[1].split(":")[0]
    if d["type"] != tipo or d["origin"] != origen or d.get("crossOrigin"):
        raise No
    if len(auth) < 37 or auth[:32] != hashlib.sha256(sitio.encode()).digest():
        raise No
    if auth[32] & (PRESENTE | VERIFICADO) != PRESENTE | VERIFICADO:
        raise No
    return auth


def clave(t):
    k = load_der_public_key(de64(t))
    if not isinstance(k, ec.EllipticCurvePublicKey) or not isinstance(k.curve, ec.SECP256R1):
        raise No
    return k


def nueva(p, origen):
    auth = revisa(p, "webauthn.create", origen)
    ident = de64(p["id"])
    if not auth[32] & CON_CLAVE or not 16 <= len(ident) <= 1023 or auth[53:55 + len(ident)] != len(ident).to_bytes(2, "big") + ident:
        raise No
    clave(p["clave"])


def firmada(p, publica, origen):
    auth = revisa(p, "webauthn.get", origen)
    try:
        clave(publica).verify(de64(p["firma"]), auth + hashlib.sha256(de64(p["datos"])).digest(), ec.ECDSA(SHA256()))
    except InvalidSignature:
        raise No from None
