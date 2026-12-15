---
name: product-pick
description: >-
  Encuentra y compara productos y emite un top pick con score 0-100 de value-for-money sobre el costo puesto en tu casa en Costa Rica (precio + flete del casillero en Miami, o envío local). Dos modos: con 2-8 URLs compara esas; sin URLs, con solo una descripción ("quiero una freidora de aire"), busca candidatos en rankings independientes y en tiendas de EE. UU., China y Costa Rica. Trigger: "/product-pick", 2+ URLs de productos junto con una palabra de comparar o elegir ("cuál", "compará", "mejor"), "cuál me conviene", "compará estos", "buscame el mejor <producto>", "qué <producto> compro". NO usar para listings de Marketplace ni para links de producto pegados sin texto, aunque sean varios (eso es marketplace-listing).
allowed-tools:
  - Bash(~/.claude/skills/firecrawl/scripts/traer.sh *)
  - Bash(firecrawl scrape *)
  - Bash(firecrawl search *)
  - Bash(apify call *)
  - Bash(curl -s https://open.er-api.com/*)
  - Bash(curl -s -g "https://cr.epaenlinea.com/*)
  - Bash(curl -s -H "Origin: https://www.novex.cr" *)
  - Bash(grep *)
  - Bash(head *)
  - Bash(sed -n *)
  - Bash(ls *)
  - Bash(wait)
  - Bash(python3 -c *)
  - Bash(rm -f /tmp/pp-*)
  - Read
  - WebSearch
---

# product-pick

Encuentra y compara productos y emite un top pick con score 0-100 de value-for-money. El precio que se compara siempre es el **costo puesto en la casa del usuario en Costa Rica**, no el precio de la página.

## Pre-requisitos

- **Herramienta para traer páginas**: si existe `~/.claude/skills/firecrawl/scripts/traer.sh` (Jina gratis, Firecrawl de respaldo), es la ruta principal para todas las tiendas, Amazon incluido. Si no existe, usar la herramienta WebFetch (o un sub-agente que lea la página) y guardar el texto en el mismo archivo `/tmp/pp-<n>.md`.
- `apify` CLI autenticado (opcional), solo como respaldo para Amazon. Si no está instalado o no tiene sesión, saltar todo lo de Apify y avisar en una línea cuando haga falta. El token vive en el keychain del sistema: correr actors siempre con `apify call`. Los créditos gratis de Apify ($5/mes) se reservan para scrapers sin alternativa gratis (TikTok, LinkedIn, Google Maps). No usar Apify si `traer.sh` ya trajo los datos.
- Archivos adyacentes, cargar cuando el paso lo pida:
  - `buscar.md`: modo búsqueda (filtro anti-afiliados y mapa de tiendas).
  - `envio.md`: cálculo del costo puesto en casa con las tarifas del casillero.
  - `ajustes-ejemplo.md`: plantilla de los ajustes del usuario.
  - `rubric.md`: los 5 criterios de scoring.

## Ajustes

Lo que cambia por usuario (tarifas del casillero, certificado de sales tax, membresías con cashback, orden de tiendas, trato vos/tú/usted) vive en `~/.claude/product-pick-datos/ajustes.md`. Leerlo al empezar cada corrida.

- Si no existe: seguir con los valores de `ajustes-ejemplo.md`, decir en Flags `tarifas del casillero de ejemplo` y, al final del output, ofrecer en una línea crearlo con las tarifas reales del usuario (preguntar aéreo por libra, marítimo por pie cúbico, mínimos, si es todo incluido, y membresías con cashback).
- Hablarle al usuario con el trato de los ajustes (por defecto vos).

## Modos

| Entrada del usuario | Modo | Empieza en |
|---|---|---|
| 2-8 URLs de productos | Comparar | Paso 3 |
| 1 URL + "buscá alternativas" | Búsqueda, con esa URL como candidato fijo | Paso 1 |
| Descripción sin URLs ("quiero una freidora de aire para 2") | Búsqueda | Paso 1 |
| 1 URL sola, sin instrucción | Preguntar en una línea: "¿Busco alternativas o querés pasarme más links?" | — |

## Workflow

### Paso 1: Entender qué busca (solo modo búsqueda)

Sacar de la descripción: tipo de producto, uso, presupuesto, tamaño o capacidad, y si hay apuro (fecha en que lo necesita).

Preguntar con `AskUserQuestion` solo lo que cambia qué candidatos se buscan (presupuesto si el rango de la categoría es >3x, capacidad, uso casual vs intensivo, urgencia). Máximo 2 preguntas. Si la descripción alcanza: una línea `Busco: <resumen de lo entendido>.` y seguir.

### Paso 2: Encontrar candidatos (solo modo búsqueda)

Cargar `buscar.md` y seguirlo. Resultado del paso: 3-6 candidatos, cada uno con 1-3 URLs de tiendas donde se vende (la del mejor precio aparente de cada región que aplique). Total de URLs a scrapear: máximo 12.

Antes de scrapear, mostrar al usuario una línea por candidato con de dónde salió (ej. `Ninja AF101: RTINGS + 2 hilos de Reddit`). No esperar respuesta: seguir.

### Paso 3: Scrape paralelo

Todas las URLs en paralelo. Con `traer.sh`:

```bash
~/.claude/skills/firecrawl/scripts/traer.sh "<URL>" /tmp/pp-<n>.md pagina &
```

Después `wait`. Sin `traer.sh`: una llamada de WebFetch por URL, todas en el mismo turno, guardando lo útil en `/tmp/pp-<n>.md`. El script prueba cada herramienta una sola vez; **no reintentar un `FALLO`**.

La herramienta puede decir `OK` con una página de error. Revisar cada archivo antes de usarlo:

```bash
head -5 /tmp/pp-<n>.md | grep -i -E "not found|404|error|access denied|captcha|robot"
```

Si hay coincidencia, o el archivo no tiene ningún precio, tratar esa URL como `FALLO`.

Amazon entrega la página como si el comprador estuviera en otro estado de EE. UU. Las fechas de entrega de la página no son las de Miami: usar solo "FREE delivery" o el costo de envío.

Si una URL de Amazon da `FALLO` o le falta precio y `apify` está disponible, respaldo con Apify (todas las URLs de Amazon fallidas en una sola llamada):

```bash
python3 -c "
import json
urls = ['<url1>', '<url2>']
print(json.dumps({'categoryOrProductUrls': [{'url': u} for u in urls], 'maxItemsPerStartUrl': 1}))
" > /tmp/pp-input.json
apify call junglee/Amazon-crawler -f /tmp/pp-input.json -o -s -t 180 > /tmp/pp-apify.json 2> /tmp/pp-err.txt
```

Si Apify también falla (archivo vacío, JSON inválido, código ≠0, o sin créditos): avisar qué URL falló y seguir con las demás. En modo comparar, pedirle al usuario que pegue el contenido. En modo búsqueda, probar otra tienda del mismo modelo.

### Paso 4: Extraer datos por producto

**Desde markdown** (grep antes de Read; Read con offset+limit, nunca el archivo entero):

```bash
grep -in -E "price|precio|\\\$[0-9]|₡|rating|stars|reviews|brand|model|dimensions|weight|peso|warranty|garantía|in stock|disponible|envío|delivery|sold by|amazon's choice|best seller" /tmp/pp-<n>.md | head -80
```

En Amazon, el precio del producto aparece después de los planes de protección ("Protection Plan"). Ignorar esos precios y los de secciones de productos relacionados.

**Desde JSON de Apify** (respaldo): campos `title`, `brand`, `price.value`, `price.currency`, `stars`, `reviewsCount`, `features`, `productDetails`, `seller`, `availability`. Parsear con `python3 -c`, no leer crudo.

Campos a normalizar:
- Título, marca, modelo.
- Precio + moneda + tienda.
- Rating (X.X / 5) + número de reviews.
- Specs relevantes a la categoría.
- **Peso y dimensiones del paquete** (los necesita el cálculo de flete). Usar "Package Dimensions" / "Item Weight" o equivalentes.
- Vendedor ("sold by").
- Envío de la tienda (a Miami si es de EE. UU.; a domicilio si es de Costa Rica).
- Garantía y disponibilidad.

Si falta precio o rating: marcar `desconocido`, no inventar. Si falta el peso: estimarlo por categoría, marcarlo `peso estimado` y decirlo en Flags. Si faltan las dimensiones del paquete, seguir la regla de estimación de `envio.md`.

Ficha de tienda sin número de modelo o sin capacidad (común en tiendas de Costa Rica): restar 1 en Trust + risk y poner en Flags `confirmar que sea el modelo <X> antes de comprar`.

### Paso 5: Costo puesto en casa

Cargar `envio.md` y calcular, para cada producto, el costo final en USD y el tiempo de entrega. Este costo reemplaza al precio de página en todo lo que sigue. Convertir a ₡ solo si algún producto del set viene de una tienda de Costa Rica; si todos son de EE. UU. o China, todo queda en USD, sin consultar tipo de cambio.

### Paso 6: Hard filters

Descartar antes de scoring:

1. Agotado o no disponible.
2. Vendedor tercero muy sospechoso + <100 ratings en el listing.
3. Listing fantasma (<10 reviews Y marca sin presencia detectable).
4. No llega a Costa Rica por ninguna ruta (ej. batería de litio grande sin opción marítima ni local).

Producto descartado: se reporta al final con razón.

### Paso 7: Preguntas adaptativas

Solo preguntas que invierten el ranking, con `AskUserQuestion` y opciones concretas:
- Variación de capacidad/tamaño con precio proporcional → "¿Cuánto necesitás?"
- Feature que algunos tienen y otros no → "¿Usás <feature>?"
- Costo final >2x entre extremos → "¿Tope de presupuesto?"
- Opción local más cara pero inmediata vs importada más barata → "¿Te urge o podés esperar <N> semanas?"

No preguntar lo que ya se preguntó en el Paso 1. Si no aplica: una línea `Skip preguntas, ranking claro desde specs.`

### Paso 8: Scoring contra rúbrica

Cargar `rubric.md`. Pesos:

| # | Criterio | Peso |
|---|---|---|
| 1 | Value for money (sobre costo puesto en casa) | 35% |
| 2 | Use-case fit | 25% |
| 3 | Trust + risk | 15% |
| 4 | Quality signals | 15% |
| 5 | Practicality | 10% |

Cada criterio: 0-10. Score final = `round(sum(score_i × peso_i) × 10)` → 0-100. La rúbrica guía el razonamiento interno; el output no cita evidencia por criterio.

**Mismo modelo en varias tiendas:** se cuenta como UN producto. Scorear solo su mejor oferta (menor total en casa, o la local si cuesta casi lo mismo, ≤5% de diferencia). Las otras ofertas del mismo modelo van en una línea debajo de ese producto (`También en <tienda>: $<total>, llega en <tiempo>`), sin score propio. Excepción: si la oferta local y la importada cambian el ranking según la urgencia, mostrar las dos en la tabla y decirlo.

### Paso 9: Output

Markdown, español, sin emojis, sin em-dashes dentro de oraciones.

**Todo producto nombrado en el output lleva su URL**: top pick, runner-up, restantes, filas de la tabla, Flags y Descartados. Si un producto no tiene URL, escribir `sin link` en vez de omitirlo.

```
## <familia del producto> (<N> opciones)

**Top pick: <Marca Modelo>** · Score <X>/100
- Costo en tu casa: $<total> [(₡<total>), solo si hay tienda de CR en el set] por <aéreo / marítimo / tienda local con envío>, llega en ~<tiempo>.
- <2-3 bullets de por qué gana>
- Trade-off: <qué sacrifica vs runner-up>
- Dónde: <tienda> · <URL>

**Runner-up: <Marca Modelo>** · Score <Y>/100
- Considerá este si: <condición específica>
- Dónde: <tienda> · <URL>

[Si N>3: una línea por cada uno restante: <Marca Modelo> · Score <Z>/100 · <costo en casa> · <URL>]

### Tabla comparativa

| Producto | Tienda | Precio | Flete/envío | Total en casa | Llega | Rating (#rev) | Value | Fit | Trust | Quality | Pract. | Score |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| [<Marca Modelo>](<URL>) | ... |

### Flags
- [Solo si aplica] <Producto>: <43> reviews → incertidumbre.
- [Solo si aplica] <Producto>: peso estimado, el flete puede variar.
- [Solo si aplica] <Producto>: solo lo recomiendan listas con afiliados.
- [Solo si aplica] <Tienda> cobra sales tax: pedir exoneración con la carta del casillero.
- [Solo si no hay ajustes] Tarifas del casillero de ejemplo: el flete puede variar.

### Descartados
- <Producto>: <razón> · <URL>

[Solo si hay tienda de CR en el set] Tipo de cambio usado: ₡<X> por dólar.
```

### Paso 10: Research independiente (condicional)

Si algún producto del top 3 tiene <100 reviews, patrón sospechoso, o es de categoría nicho donde las reviews de tienda no miden confiabilidad (audio audiófilo, herramientas profesionales, equipo médico), cerrar con:

```
Notas de incertidumbre: <producto> tiene señales débiles (<razón>). ¿Busco opiniones de dueños en Reddit y YouTube? Toma 1-2 min más.
```

Si dice sí: `WebSearch` con `"<marca modelo> review reddit"` y `"<marca modelo> long term review"`. `firecrawl search` solo si WebSearch no trae nada útil. Sintetizar 3-5 bullets por producto y re-emitir el ranking si cambió.

### Paso 11: Cleanup

```bash
rm -f /tmp/pp-*
```

## Higiene de contexto

- Scrape SIEMPRE a `/tmp/pp-*`, nunca a stdout.
- Markdown: grep antes de Read. JSON: `python3 -c`.
- El output es la comparación, no el dump del scrape ni la rúbrica.
- Ningún reintento sin tope: la herramienta para traer páginas, `firecrawl` y `apify` se corren una sola vez por URL. Un `FALLO` no se reintenta: se avisa.

## Manejo de errores

- **Jina y Firecrawl fallan en Amazon**: respaldo Apify (Paso 3).
- **Sin créditos de Apify**: seguir sin esa URL y avisar en una línea.
- **<2 productos válidos después de filtros**: en modo búsqueda, buscar 2 candidatos más una sola vez; si siguen faltando, abortar con explicación.
- **Falta precio o rating**: el producto sigue con flag "datos incompletos", score capeado en 70.
- **Tienda sin reviews comparables** (tiendas locales, sitio del fabricante): usar las reviews del mismo modelo en Amazon u otra tienda grande; si no hay, scorear quality con reconocimiento de marca y decirlo.
- **Endpoint del tipo de cambio falla** (solo se consulta si hay tienda de CR en el set): pedirle al usuario el tipo de cambio del día, no asumir uno.

## Reglas de tono

- Español conversacional, peer-to-peer.
- Una recomendación clara. Si hay duda real entre top y runner-up, decirlo.
- Si un producto que el usuario parece preferir pierde, decirlo claro.
- No coaching, no padding.

## Sub-agentes

Todo sub-agente que lance esta skill usa el modelo más capaz disponible (la búsqueda inicial de tiendas puede ir con uno más barato; el hilo principal verifica el resultado). Si el usuario tiene reglas propias para sub-agentes en su configuración, seguirlas.
