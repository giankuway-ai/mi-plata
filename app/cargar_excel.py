"""Los Excel que exporta la web del BCP. Se puede repetir: no duplica. El Excel manda sobre los correos: si un aviso no sale
en el Excel de esos días (un cobro que cambió, por ejemplo), se quita."""
import csv, datetime, hashlib, io, zipfile
import xml.etree.ElementTree as ET
from collections import Counter
from decimal import Decimal as D, ROUND_HALF_UP

CAMPOS = ['id', 'fecha', 'cuenta', 'descripcion', 'monto', 'moneda', 'monto_pen', 'estado']
NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
dia = datetime.date.fromisoformat


class Malo(ValueError):
    pass


def cuenta_de(nombre, cuentas):
    """El archivo se llama como la cuenta: «Yape.xlsx», «Sueldo dic.xlsx», «Visa.xlsx»."""
    n = nombre.lower()
    hay = [(len(p), c) for c in cuentas for p in c.get('excel', []) if n.startswith(p)]
    return max(hay, key=lambda x: x[0])[1] if hay else None


def tabla(contenido):
    """Las filas de la primera hoja. Sin dependencias; no acepta archivos que se inflan al abrirse."""
    try:
        z = zipfile.ZipFile(io.BytesIO(contenido))
        if sum(i.file_size for i in z.infolist()) > 20_000_000:
            raise Malo('ese archivo es demasiado grande')
        partes = {n: z.read(n) for n in ('xl/worksheets/sheet1.xml', 'xl/sharedStrings.xml') if n in z.namelist()}
        if any(b'<!DOCTYPE' in p for p in partes.values()):
            raise Malo('ese archivo no es un Excel del BCP')
        hoja = ET.fromstring(partes['xl/worksheets/sheet1.xml'])
        comunes = [''.join(t.text or '' for t in s.iter(NS + 't')) for s in ET.fromstring(partes['xl/sharedStrings.xml'])] if len(partes) > 1 else []
        filas = []
        for r in hoja.iter(NS + 'row'):
            f = {}
            for c in r.iter(NS + 'c'):
                v, tipo = c.find(NS + 'v'), c.get('t')
                t = ''.join(x.text or '' for x in c.iter(NS + 't')) if tipo == 'inlineStr' else v.text if v is not None else None
                f[c.get('r', '').rstrip('0123456789')] = comunes[int(t)] if tipo == 's' and t else t
            filas.append([f.get(k) for k in 'ABCDE'])
        return filas
    except (zipfile.BadZipFile, KeyError, ET.ParseError, IndexError):
        raise Malo('ese archivo no es un Excel del BCP') from None


def lee_excel(contenido, credito):
    """[(fecha, descripcion, monto, moneda)] y las fechas que cubre."""
    filas = tabla(contenido)
    if not filas or [str(x or '').lower() for x in filas[0][:4]] != ['fecha', 'descripcion', 'moneda', 'monto']:
        raise Malo('ese Excel no tiene las columnas del BCP')
    visa, salen, fechas = credito, [], []
    for r in filas[1:]:
        if not r[0]:
            continue
        f = str(r[0])[:10]
        f = '-'.join(reversed(f.split('/'))) if '/' in f else f
        try:
            dia(f)
            monto = D(str(r[3])).quantize(D('0.01'))
        except (ValueError, ArithmeticError):
            raise Malo('ese Excel trae una fecha o un monto que no entiendo') from None
        fechas.append(f)
        if visa and monto > 0:  # pagos de la tarjeta
            continue
        desc = ' '.join((r[1][:22] if visa else r[1]).split())
        salen.append((f, desc, monto, 'USD' if '$' == r[2] else 'PEN'))
    if not fechas:
        raise Malo('ese Excel no trae movimientos')
    return salen, min(fechas), max(fechas)


def fila(ident, f, cuenta, desc, monto, mon, tc):
    pen = monto if mon == 'PEN' else (monto * tc).quantize(D('0.01'), ROUND_HALF_UP)
    return dict(id=ident, fecha=f, cuenta=cuenta, descripcion=desc, monto=f'{monto:.2f}', moneda=mon,
                monto_pen=f'{pen:.2f}', estado='en_curso')


def incorpora(filas, desde, hasta, cuenta, oficiales, curso, tc):
    """(curso nuevo, cuantos entraron, ids de correos que el banco no confirma)."""
    todos = oficiales + curso
    ids, libres = {m['id'] for m in todos}, [m for m in todos if m['cuenta'] == cuenta]
    for margen in (0, 2):  # primero la misma fecha; luego fecha corrida hasta 2 dias
        quedan = []
        for x in filas:
            m = next((m for m in libres if D(m['monto']) == x[2] and abs((dia(m['fecha']) - dia(x[0])).days) <= margen), None)
            libres.remove(m) if m else quedan.append(x)
        filas = quedan
    # los ultimos dias aun pueden estar por entrar y el primero puede venir cortado: ahi no se quita nada
    tope = (dia(hasta) - datetime.timedelta(days=3)).isoformat()
    sobran = {m['id'] for m in libres if m['id'].startswith('correo-') and desde < m['fecha'] <= tope}
    n, nuevos = Counter(), []
    for f, desc, monto, mon in filas:
        clave = f'{f}|{cuenta}|{desc}|{monto:.2f}'
        while True:
            ident = hashlib.sha256(f'{clave}|{n[clave]}'.encode()).hexdigest()[:16]
            n[clave] += 1
            if ident not in ids:
                break
        nuevos.append(fila(ident, f, cuenta, desc, monto, mon, tc))
    return ordena([m for m in curso if m['id'] not in sobran] + nuevos), len(nuevos), sobran


def ordena(curso):
    return sorted(curso, key=lambda m: (m['fecha'], m['cuenta'], m['descripcion']))


def cambio(datos):
    with open(datos / 'tipo_cambio.csv', newline='', encoding='utf8') as f:
        return next(D(r['tc']) for r in csv.DictReader(f) if r['estado'] == 'default')
