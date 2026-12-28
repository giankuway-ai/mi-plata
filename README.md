<p align="center"><img src="docs/portada.svg" alt="Mi plata: cuánto tienes, qué viene y cuándo llegas a tus metas. En tu propia PC." width="100%"></p>

<p align="center">
<a href="https://github.com/giankuway-ai/mi-plata/actions/workflows/windows.yml"><img src="https://github.com/giankuway-ai/mi-plata/actions/workflows/windows.yml/badge.svg" alt="Pruebas en Windows"></a>
<img src="https://img.shields.io/badge/Python-3.10%2B-7fd9b0?labelColor=1a1f26" alt="Python 3.10 o más nuevo">
<img src="https://img.shields.io/badge/dependencias-ninguna-7fd9b0?labelColor=1a1f26" alt="Sin dependencias">
<img src="https://img.shields.io/badge/tus_datos-en_tu_PC-7fd9b0?labelColor=1a1f26" alt="Tus datos en tu PC">
</p>

<p align="center"><b><a href="#instalarla">Instalarla</a> · <a href="docs/recorrido.webp">Ver el video</a> · <a href="#todo-parte-de-tu-gmail">Tus bancos juntos</a> · <a href="#háblale">Háblale</a> · <a href="#mapa-y-horas">Mapa</a> · <a href="#qué-sale-de-tu-pc">Tu privacidad</a></b></p>

<p align="center"><a href="docs/recorrido.webp"><img src="docs/demo.webp" alt="La app en un celular: saldos, micrófono, lo que viene, gastos, plan y temas" width="860"></a><br><sub>Toca la animación para ver el recorrido completo (1 minuto, sin sonido), o <a href="docs/video.mp4?raw=true">descárgalo en MP4</a>. Todos los datos son inventados.</sub></p>

## Todo parte de tu Gmail

Tus bancos ya te avisan por correo cada vez que gastas. Mi plata lee esos avisos y los junta en una sola lista, **sin pedirte las claves de tus bancos**.

<p align="center"><img src="docs/correo.svg" alt="Avisos de BCP, Yape, Interbank y Sip que salen de Gmail y se juntan en una sola lista de compras" width="100%"></p>

| | Qué entra solo |
|---|---|
| **BCP** | Consumos con tarjeta, yapeos desde tu cuenta, pagos con QR y transferencias |
| **Yape** | Pagos de servicios y cobros automáticos. Los yapeos entre personas, solo si te llegan por correo |
| **Interbank** | Los Plin que envías |
| **Sip** | Consumos con la tarjeta |
| **BBVA, Scotiabank y otros** | La app los reconoce, y Claude escribe contigo el lector que falta |

- Revisa cada 10 minutos y solo lee: no envía, marca ni borra correos.
- Comprueba la firma de cada correo, para que nadie meta un gasto falso haciéndose pasar por tu banco.
- Los **saldos** no vienen en los avisos: se los dices tú, hablando.

## Háblale

**No llenas formularios: le hablas.** Jala la gota del micrófono y suéltala en uno de los dos círculos:

- **Corregir:** cambia tus datos, como saldos, pagos y categorías.
- **Bitácora:** cuenta qué haces o qué acabas de pagar. Queda con la hora y, si quieres, el lugar.

<p align="center"><img src="docs/hablar.webp" alt="Un dedo arrastra la gota del micrófono al círculo Corregir, la persona habla y la app muestra los cambios para confirmar" width="860"></p>

| En **Corregir** dices | Hace |
|---|---|
| «En Yape me quedan 80» | Actualiza tu saldo |
| «Ya pagué el alquiler» | Lo saca de lo que viene y lo resta de tu cuenta |
| «El 20 pago 150 de dentista» | Lo agrega a tu plan |
| «Lo de Rosa fue comida» | Clasifica esa compra |
| «Gasté 12 soles en pasaje» | Lo anota como efectivo |

| En **Bitácora** dices | Hace |
|---|---|
| «Pagué 12 en el Tambo con Yape» | Lo une al aviso del banco cuando llega |
| «Estoy en Larco almorzando» | Busca el gasto de esa hora |

Si te equivocas de lado, un botón pasa la misma frase al otro.

Siempre te muestra qué entendió antes de guardar, y todo se puede deshacer. También sirve para explicar una compra rara: «me lo depositaron y yo lo mandé».

Tu voz se pasa a texto en tu PC, sin internet; a Claude solo le llega la frase escrita. El micrófono se instala aparte (unos 850 MB): dile a Claude «quiero la voz». Sin eso, escribes la frase y funciona igual.

## Mapa y horas

Los avisos del banco traen la hora exacta, pero nunca el lugar. El lugar lo pones tú: al hablar, la app guarda dónde estás en ese momento, si le das permiso.

<p align="center"><img src="docs/donde.webp" alt="Una cuadrícula con las compras por día y hora, y un mapa de Lima con los lugares donde se habló" width="860"></p>

- **Horas:** qué días y a qué hora gastas más. Toca un cuadro para ver las compras.
- **Bitácora:** «Estoy en el Tambo comprando agua» queda con hora y lugar, y se une sola al gasto.
- **Mapa:** viene dentro de la app, con las calles de Lima. No pide nada a internet.

El lugar viene **apagado**. Es un punto cada vez que hablas, no un rastreo: se guarda solo en tu PC, no va en las copias y se borra desde Ajustes.

## Qué hace

| | |
|---|---|
| 🎙️ **Te escucha** | Jalas la gota, hablas y ella hace los cambios |
| 🔎 **Descubre tus bancos** | Mira en tu Gmail cuáles te escriben, si le das permiso |
| 📥 **Junta tus compras** | BCP, Yape, Plin y Sip en una sola lista, desde tu Gmail |
| 🏷️ **Las ordena** | Un toque por compra; lo que se repite se recuerda |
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

### Qué bancos lee solo
Los de [la tabla de arriba](#todo-parte-de-tu-gmail), y también los Excel que descargas de la web del BCP. Lo que ningún banco avisa, como el efectivo, lo anotas hablando o a mano.

## Qué sale de tu PC
- **Al instalar:** lo que le cuentes a Claude en la conversación.
- **Con «Hablar»:** la frase que dices y los nombres de tus cuentas y pagos. Nunca tus saldos guardados, tus movimientos ni tu ubicación.
- **Tu ubicación, si la activas:** la calcula tu celular con su propio servicio (el de Google o Apple), como en cualquier app. Mi plata solo la guarda en tu PC.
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
Las calles del mapa son © colaboradores de [OpenStreetMap](https://www.openstreetmap.org/copyright), con licencia ODbL.

Probada en Linux y, con pruebas automáticas, en Windows. En Mac debería funcionar, pero no se ha probado.
