<p align="center"><img src="docs/portada.svg" alt="Mi plata: cuánto tienes, qué viene y cuándo llegas a tus metas. En tu propia PC." width="100%"></p>

<p align="center">
<a href="https://github.com/giankuway-ai/mi-plata/actions/workflows/windows.yml"><img src="https://github.com/giankuway-ai/mi-plata/actions/workflows/windows.yml/badge.svg" alt="Pruebas en Windows"></a>
<img src="https://img.shields.io/badge/Python-3.10%2B-7fd9b0?labelColor=1a1f26" alt="Python 3.10 o más nuevo">
<img src="https://img.shields.io/badge/dependencias-ninguna-7fd9b0?labelColor=1a1f26" alt="Sin dependencias">
<img src="https://img.shields.io/badge/tus_datos-en_tu_PC-7fd9b0?labelColor=1a1f26" alt="Tus datos en tu PC">
</p>

<p align="center"><b><a href="#instalarla">Instalarla</a> · <a href="docs/recorrido.webp">Ver el video</a> · <a href="#qué-sale-de-tu-pc">Tu privacidad</a></b></p>

<p align="center"><a href="docs/recorrido.webp"><img src="docs/demo.webp" alt="La app en un celular: saldos, lo que viene, gastos, plan y temas" width="860"></a><br><sub>Toca la animación para ver el recorrido completo (1 minuto, sin sonido), o <a href="docs/video.mp4?raw=true">descárgalo en MP4</a>. Todos los datos son inventados.</sub></p>

## Qué hace

| | |
|---|---|
| 🔎 **Descubre tus bancos** | Mira en tu Gmail cuáles te escriben, si le das permiso |
| 📥 **Trae tus compras** | Desde los avisos del banco, solas, cada 10 minutos |
| 🏷️ **Las ordena** | Un toque por compra; lo que se repite se recuerda |
| 🎙️ **Te escucha** | «En Yape me quedan 80 y el 20 pago 150 de dentista» |
| 📈 **Te dice cuándo llegas** | 12 meses de plan con tu sueldo, tus deudas y tus metas |

<p align="center"><img src="docs/plan.webp" alt="El plan de 12 meses en la computadora" width="860"></p>

## Instalarla

Necesitas una cuenta de Claude con Claude Code. Calcula una media hora.

### 1. Instala los programas
**Windows.** Abre PowerShell y pega estas dos líneas, una por una:
```
winget install Python.Python.3.13 Git.Git
irm https://claude.ai/install.ps1 | iex
```
Cierra PowerShell y ábrelo de nuevo. No uses el Python de Microsoft Store: con ese la app no se prende sola.

**Linux o Mac.** Python 3.10 o más nuevo, Git y [Claude Code](https://claude.com/claude-code).

### 2. Descarga Mi plata
```
git clone https://github.com/giankuway-ai/mi-plata.git
cd mi-plata
claude
```
### 3. Escribe `/empezar`
Claude te guía desde ahí:
1. Mira qué bancos te escriben a Gmail, si le das permiso, y te pregunta cuáles usas.
2. Te pregunta cuánto tienes, cuánto ganas, qué pagas cada mes, qué debes y qué quieres lograr.
3. Arma tu plan de 12 meses y enciende la app.
4. Abres http://localhost:8790 y creas tu PIN.

Ten a la mano los saldos de tus cuentas y las fechas de tus pagos.

**Nunca escribas una contraseña en el chat de Claude.** La de Gmail es una especial de 16 letras y se pega solo en la terminal, cuando él te lo indique.

### 4. Cada semana
- Abre la app y clasifica las compras nuevas.
- Actualiza tus saldos con «Hablar»: «En Yape me quedan 80».

La app se prende sola con tu PC. Para usarla en el celular, pídeselo a Claude en esta carpeta.

### Si algo falla
Abre `claude` en la carpeta `mi-plata` y cuéntale qué pasó. Para traer mejoras: `git pull` y después `python3 empezar.py servicio`.

## Cómo funciona

<p align="center"><img src="docs/diagrama.svg" alt="El correo del banco, los Excel y lo que anotas entran a tu PC; salen tu estado, tus gastos y tu plan" width="100%"></p>

## Qué bancos lee solo
BCP, Yape, Interbank (Plin) y la tarjeta Sip, desde los avisos que te mandan por correo. También los Excel de la web del BCP. Reconoce otros bancos peruanos; para leer sus compras, Claude puede escribir el lector contigo. Todo lo demás se anota a mano o hablando.

Algunos bancos no avisan todo por correo: por ejemplo, un yapeo entre personas puede no llegar.

## Qué sale de tu PC
- **Al instalar:** lo que le cuentes a Claude en la conversación.
- **Con «Hablar»:** la frase que dices y los nombres de tus cuentas y pagos. Nunca tus saldos guardados ni tus movimientos.
- **Gmail:** la app entra a leer los avisos del banco. No envía, marca ni borra nada.
- Nada más. Quien te pasó este repositorio no ve nada tuyo.

## Elige tu tema

<p align="center"><img src="docs/temas.webp" alt="Seis temas: grafito, cripto, Dubái, deportivo, helicóptero y oficina" width="100%"></p>

Hay once, y también puedes usar tu propia foto.

## Dónde queda todo
| Qué | Dónde |
|---|---|
| Tus datos y las copias de 14 días | `Mi plata`, en tu carpeta personal |
| PIN, huella y clave de Gmail | `.config/mi-plata`, en tu carpeta personal |

Están sin cifrar, protegidos por tu usuario de la PC. Úsala en una PC con contraseña.

En Windows, donde diga `python3` escribe `py`. La app se prende al iniciar sesión.

## Olvidé mi PIN
Borra `pin.json` en `.config/mi-plata` y reinicia: `python3 empezar.py servicio`. Tus datos no se pierden.

## Quitarla
`python3 empezar.py quita-servicio`, borra las dos carpetas de la tabla y revoca la contraseña en https://myaccount.google.com/apppasswords

## Estado
Probada en Linux y, con pruebas automáticas, en Windows. En Mac debería funcionar, pero no se ha probado.
