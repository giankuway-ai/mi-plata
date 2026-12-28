"""datos/*.csv -> los gastos de cada mes, con su categoría.

Entradas: movimientos.csv y en_curso.csv (lo que dice el banco), manuales.csv (lo que no pasa por él), reglas.csv (memoria
comercio -> categoría) y correcciones.csv (decisiones sobre un movimiento puntual). Prioridad: corrección > regla > SC (sin clasificar).
Las reglas valen para salidas; un abono solo resta si hay corrección."""
import csv, datetime, re
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP

CATEGORIAS = ['Co', 'Tr', 'Ca', 'Pa', 'Sa', 'Fa', 'Pe', 'Es', 'SC']
CENT, CERO = Decimal('0.01'), Decimal(0)
MESES = 'enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre'.split()


class Error(Exception):
    pass


def leer(ruta, obligatorio=True):
    if not ruta.exists():
        if obligatorio:
            raise Error(f'falta {ruta}')
        return []
    with open(ruta, newline='', encoding='utf8') as f:
        return list(csv.DictReader(f))


def centimos(v):
    return v.quantize(CENT, ROUND_HALF_UP)


def limpio(texto):
    """Nada de numeros de cuenta, servicio, telefono o documento en lo que sale."""
    texto = texto.replace('[oculto]', '')
    texto = re.sub(r'\d{5,}', '', texto)
    return ' '.join(texto.replace('|', '/').split())


def nombre_visible(desc):
    if re.match(r'(Pago YAPE (a|de) \d|YAPE$)', desc, re.I):
        return 'Yape sin nombre'
    if desc.startswith('TRANSF.BCO'):
        return 'Transferencia a otro banco'
    if desc.startswith('TRAN.CTAS.TERC'):
        return 'Transferencia a un tercero'
    if desc.startswith('TRAN.CEL'):
        return 'Transferencia sin nombre'
    return limpio(re.sub(r'^(ABON )?(Yape |PLIN-)', '', desc)) or 'Sin nombre'


def cargar_reglas(datos):
    reglas = sorted(leer(datos / 'reglas.csv'), key=lambda r: int(r['orden']))
    for r in reglas:
        if r['categoria'] not in CATEGORIAS + ['NO']:
            raise Error(f'reglas.csv orden {r["orden"]}: categoria invalida {r["categoria"]!r}')
        r['re'] = re.compile(r['patron'], re.I)
    return reglas


def buscar_regla(reglas, desc, cuenta, monto, fecha):
    for r in reglas:
        if (r['re'].search(desc)
                and (not r['cuenta'] or re.search(r['cuenta'], cuenta))
                and (not r['monto_max'] or abs(monto) <= Decimal(r['monto_max']))
                and (not r['desde'] or fecha >= r['desde'])
                and (not r['hasta'] or fecha <= r['hasta'])):
            return r
    return None


def cargar_movimientos(datos):
    movs = leer(datos / 'movimientos.csv') + leer(datos / 'en_curso.csv', False)
    ids = [m['id'] for m in movs]
    if len(ids) != len(set(ids)):
        raise Error('hay ids repetidos entre movimientos.csv y en_curso.csv')
    return movs


def cargar_correcciones(datos, por_id):
    filas = leer(datos / 'correcciones.csv', False)
    huerfanas = [c for c in filas if c['id'] not in por_id]
    if huerfanas:
        raise Error('correcciones sin movimiento :\n  ' + '\n  '.join(
            f'{c["id"]}  {c["fecha"]}  {c["monto"]}  {c["categoria"]}  {c["nombre"]}' for c in huerfanas))
    grupos = defaultdict(list)
    for c in filas:
        m = por_id[c['id']]
        if c['categoria'] not in CATEGORIAS + ['NO']:
            raise Error(f'correccion {c["id"]}: categoria invalida {c["categoria"]!r}')
        if Decimal(c['monto']) != Decimal(m['monto']):
            raise Error(f'correccion {c["id"]}: monto {c["monto"]} no coincide con el movimiento ({m["monto"]})')
        grupos[c['id']].append(c)
    for i, g in grupos.items():
        if len(g) > 1:
            if any(not c['monto_propio'] for c in g):
                raise Error(f'correccion {i}: repartida en {len(g)} filas, todas necesitan monto_propio')
            if abs(sum(Decimal(c['monto_propio']) for c in g)) > abs(Decimal(por_id[i]['monto_pen'])) + CENT:
                raise Error(f'correccion {i}: las partes suman mas que el movimiento')
    return grupos


def construir(datos, ahora=None):
    """Devuelve (meses, filas por mes, movimientos que no cuentan)."""
    reglas = cargar_reglas(datos)
    movs = cargar_movimientos(datos)
    por_id = {m['id']: m for m in movs}
    correcciones = cargar_correcciones(datos, por_id)
    filas, fuera = defaultdict(list), []

    def fila(fecha, nombre, monto, cat, marca, **extra):
        filas[fecha[:7]].append({'fecha': fecha, 'nombre': limpio(nombre), 'monto': centimos(monto),
                                 'cat': cat, 'marca': marca, **extra})

    for m in movs:
        pen, fecha = Decimal(m['monto_pen']), m['fecha']
        regla = buscar_regla(reglas, m['descripcion'], m['cuenta'], pen, fecha)
        factor = Decimal(regla['factor']) if regla and regla['factor'] and pen < 0 else Decimal(1)
        visible = (regla and regla['nombre']) or nombre_visible(m['descripcion'])
        base = {'origen': 'banco', 'id': m['id'], 'cuenta': m['cuenta'], 'moneda': m['moneda'],
                'bruto': -pen, 'regla': regla, 'desc': m['descripcion']}

        def descartar(motivo, c=None):
            fuera.append({'correccion': c, 'fecha': fecha, 'monto': -pen, 'nombre': limpio(visible), 'motivo': motivo, **base})

        if m['id'] in correcciones:
            for c in correcciones[m['id']]:
                if c['categoria'] == 'NO':
                    descartar(f'correccion: {c["nota"]}', c)
                    continue
                monto = Decimal(c['monto_propio']) if c['monto_propio'] else -pen * factor
                fila(fecha, c['nombre'] or visible, monto, c['categoria'], c['marca'], correccion=c, **base)
        elif regla and regla['categoria'] == 'NO':
            descartar(f'no es gasto (regla {regla["orden"]}: {regla["nombre"]})')
        elif pen >= 0:
            descartar('es un abono sin correccion: no resta gasto')
        else:
            fila(fecha, visible, -pen * factor, regla['categoria'] if regla else 'SC',
                 regla['marca'] if regla else '', correccion=None, **base)

    for i, x in enumerate(leer(datos / 'manuales.csv', False), 2):
        monto, fecha = Decimal(x['monto']), x['fecha']
        if x['llega_en_estado']:
            dia = datetime.date.fromisoformat(fecha)
            for m in movs:
                if (m['estado'] != 'en_curso' and m['estado'] >= x['llega_en_estado']
                        and -Decimal(m['monto_pen']) == monto and m['id'] not in correcciones
                        and abs((datetime.date.fromisoformat(m['fecha']) - dia).days) <= 3):
                    raise Error(f'manuales.csv linea {i} ({fecha} {x["comercio"]} {monto}) ya parece estar en el '
                                f'banco: {m["id"]} {m["fecha"]} {limpio(m["descripcion"])}. Borra la linea manual '
                                '(o, si son pagos distintos, vacia su columna llega_en_estado).')
        regla = buscar_regla(reglas, x['comercio'], 'manual', monto, fecha)
        cat = x['categoria'] or (regla['categoria'] if regla else 'SC')
        if cat not in CATEGORIAS:
            if cat == 'NO':
                continue
            raise Error(f'manuales.csv linea {i}: categoria invalida {cat!r}')
        if monto < 0 and not x['categoria']:
            raise Error(f'manuales.csv linea {i}: un abono necesita categoria explicita')
        factor = Decimal(regla['factor']) if regla and regla['factor'] and not x['categoria'] else Decimal(1)
        nombre = x['comercio'] if x['categoria'] else (regla and regla['nombre']) or nombre_visible(x['comercio'])
        marca = x['marca'] if x['categoria'] else x['marca'] or (regla['marca'] if regla else '')
        fila(fecha, nombre, monto * factor, cat, marca, origen='manual', id=f'manual-{i}', cuenta='manual',
             moneda='PEN', bruto=monto, regla=None if x['categoria'] else regla, correccion=None, nota=x['nota'])

    return armar(filas, ahora or datetime.date.today().isoformat()[:7]), filas, fuera


def siguiente(mes):
    a, m = map(int, mes.split('-'))
    return f'{a + m // 12}-{m % 12 + 1:02}'


def armar(filas, ahora):
    """El mes actual sale siempre, aunque todavía no tenga gastos."""
    meses = {}
    for mes in sorted({*(k for k in filas if k <= ahora), ahora}):
        L = filas[mes]
        L.sort(key=lambda r: (r['fecha'], r['nombre'], r['monto'], r['cat'], r['id']))
        total = sum((r['monto'] for r in L), CERO)
        sc = sum((r['monto'] for r in L if r['cat'] == 'SC'), CERO)
        pct = max(CERO, min(Decimal(100), 100 - 100 * sc / total)) if total > 0 else Decimal(100)
        manual = sum(1 for r in L if r['origen'] == 'manual')
        notas = [f'Incluye {manual} {"anotación" if manual == 1 else "anotaciones"} fuera del banco.'] if manual else []
        notas.append('No cuenta los traspasos entre tus cuentas ni el pago de tus tarjetas.')
        meses[mes] = {'nota': ' '.join(notas), 'clasificado': float(pct.quantize(Decimal('0.1'), ROUND_HALF_UP))}
    return meses
