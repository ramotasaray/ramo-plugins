# product-pick: modo búsqueda

Objetivo: pasar de una descripción ("quiero una freidora de aire para 2") a 3-6 candidatos con URLs de tiendas donde se venden. Herramienta de búsqueda: `WebSearch`. `firecrawl search` solo si WebSearch no trae nada útil para esa consulta. Páginas de reviews y rankings: bajarlas a `/tmp/pp-r-<n>.md` con la herramienta para traer páginas del Paso 3 del SKILL.md, después grep. Máximo 6 páginas de reviews por búsqueda.

## Paso A: decidir la ruta

Hacer una búsqueda de prueba: `best <producto> <año actual>` y `<producto> review site:rtings.com OR site:consumerreports.org OR site:reddit.com`.

- **Ruta Rankings**: si aparecen al menos 2 fuentes que cumplen el filtro anti-afiliados de abajo. Categorías típicas: electrodomésticos, audio, electrónica, herramientas, colchones, aspiradoras, monitores, cafeteras.
- **Ruta Tiendas**: si no aparecen. Categorías típicas: repuestos, accesorios genéricos, artículos de nicho, ropa, decoración, productos sin marca dominante.

Decir en una línea qué ruta se tomó y por qué.

## Paso B (ruta Rankings): sacar candidatos de fuentes confiables

### Filtro anti-afiliados

Muchas listas de "los mejores" se escriben para cobrar comisión por cada compra, no porque el producto sea el mejor. Clasificar cada fuente antes de usarla:

| Tipo | Ejemplos | Uso |
|---|---|---|
| **Prueba medida** | RTINGS, Consumer Reports, Wirecutter, Tom's Guide con pruebas, OutdoorGearLab, Project Farm (YouTube), revistas con laboratorio | Cuenta como fuente. Vale más si publica mediciones y método. |
| **Dueños reales** | Hilos de Reddit (r/BuyItForLife, subreddit de la categoría), foros especializados, reviews de largo plazo | Cuenta como fuente. Buscar quejas repetidas (fallas a los meses, soporte malo). |
| **Lista de afiliados** | "Top 10 best X", sitios sin método de prueba, cada producto con botón "Check price on Amazon", textos que repiten los specs del fabricante | NO cuenta como fuente. Solo sirve para conocer nombres de modelos. |
| **Contenido del fabricante o patrocinado** | Sitio de la marca, "sponsored", "in partnership with", reviews regaladas | NO cuenta. |

Señales de lista de afiliados: no dice cómo probó, no tiene fotos propias del producto, todos los productos tienen 4.5+ estrellas, el texto es igual para todos, aparece un modelo de marca desconocida en primer lugar.

### Cómo encontrar dueños reales

Reddit está bloqueado por todas las vías gratis (probado 2026-10-31): WebSearch no devuelve reddit.com (con `allowed_domains` da error 400), el JSON de www.reddit.com da 403, old.reddit.com redirige a login, `traer.sh` da `FALLO`, y Claude in Chrome rechaza reddit.com por restricción de seguridad. No volver a probar esas vías.

Usar en este orden:
1. **Apify `trudax/reddit-scraper-lite`** (la única vía que funciona para Reddit; solo si el CLI `apify` está instalado y con sesión, si no saltar al punto 2). Una llamada por modelo, con 1-2 búsquedas (`<marca modelo>`), máximo 10 posts y 20 comentarios por post, y `-t 400` (con 3 búsquedas y `-t 240` se cortó antes de la última). Costo medido (2026-10-31): $0,63-0,69 por corrida de 2-3 búsquedas; con `-t 400` y 2 búsquedas terminó en 3,5 min. Gasta de los créditos gratis del mes: usarlo solo para el top 2 del ranking, una corrida por modelo, sin reintentos. Si se corta por tiempo, usar los resultados que alcanzó a guardar (`apify call ... -o` igual los escribe).
   ```bash
   apify call trudax/reddit-scraper-lite -f /tmp/pp-rd-input.json -o -s -t 400 > /tmp/pp-rd-apify.json 2> /tmp/pp-rd-err.txt
   ```
   Parsear con `python3 -c`: posts (título, subreddit, URL) y comentarios (body recortado a 400 caracteres). Ojo con hilos patrocinados: si un comentario acusa al autor de ser pagado, bajarle peso.
2. Reviews de 1-3 estrellas de Amazon del modelo, en la página del producto: buscar fallas repetidas.
3. YouTube: `<marca modelo> long term review`, leer solo títulos y descripciones del resultado de búsqueda.

Si ninguna da resultado, seguir sin fuente de dueños y poner en Flags `sin opiniones de dueños, solo pruebas de laboratorio`.

### Qué cuenta como fuente

- Página bajada y leída: cuenta.
- Solo el resumen del resultado de WebSearch: cuenta si nombra el modelo exacto como recomendado ("best budget", "top pick"). No cuenta si solo lo menciona.
- Fuente con paywall (Consumer Reports): cuenta si el resumen público dice que lo recomienda.

### Regla de consenso

- Un modelo entra como candidato si lo recomiendan **al menos 2 fuentes que cuentan** (prueba medida o dueños reales).
- Si con esa regla quedan menos de 3 candidatos: completar hasta 3 con modelos que tienen 1 fuente de prueba medida, y marcarlos en Flags `una sola fuente`. Si siguen siendo menos de 2, cambiar a la ruta Tiendas.
- Un modelo que solo aparece en listas de afiliados no entra, salvo que el usuario lo haya nombrado. Si entra, se marca en Flags: `solo lo recomiendan listas con afiliados`.
- Si un modelo tiene quejas repetidas de dueños (falla a los meses, piezas que se rompen), anotarlo para Trust + risk de la rúbrica.

Resultado: 3-5 modelos concretos (marca + modelo exacto), pasando al Paso D.

## Paso C (ruta Tiendas): sacar candidatos de las tiendas

Buscar directo en 2-3 tiendas de la región que aplique (ver mapa abajo), ordenando por más vendidos o mejor valorados. Elegir 3-6 productos con rating ≥4.2 y ≥100 reviews (≥30 en tiendas locales). Evitar el mismo producto genérico con distinta marca: tomar uno solo.

Resultado: 3-6 productos con su URL, pasando al Paso E.

## Paso D: encontrar dónde se vende cada modelo

Para cada modelo de la ruta Rankings, buscar el precio en las tiendas que apliquen según el mapa. Consulta típica: `"<marca modelo exacto>" precio` y `"<marca modelo exacto>" price`. Quedarse con 1-3 URLs por modelo: la más barata de EE. UU. y la más barata de Costa Rica si existe. La tienda del propio fabricante cuenta como tienda.

Verificar que la URL sea del modelo exacto (misma generación, misma capacidad), no de un modelo parecido.

## Paso E: mapa de tiendas por región

Elegir regiones según el producto. No buscar en todas siempre.

| Región | Tiendas | Cuándo buscar ahí |
|---|---|---|
| **EE. UU.** (va al casillero de Miami) | Amazon, Walmart, Best Buy, Target, B&H (foto y electrónica), Home Depot (herramientas), tienda oficial del fabricante, eBay (solo nuevo y vendedor con ≥98% positivo) | Casi siempre. Es la referencia de precio. |
| **China** (va al casillero de Miami) | AliExpress (vendedor con ≥95% positivo y ≥1.000 ventas), Temu | Accesorios, repuestos, cables, genéricos y gadgets baratos, donde el ahorro compensa la espera. Nunca para electrónica de marca (riesgo de falsificación) ni para lo que se usa en el cuerpo o con comida si no tiene certificación. |
| **Costa Rica** (envío a domicilio o retiro) | Las tiendas generales del orden de preferencia de los ajustes del usuario (sección Tiendas locales; si los ajustes no dan orden: PriceSmart, EPA, Novex, Automercado, Pequeño Mundo, Walmart CR), MÁS las tiendas especializadas del tipo de producto (tabla siguiente), MÁS la tienda oficial de la marca en CR. No usar las tiendas de `no_usar` en los ajustes. | Productos grandes o pesados (el flete los encarece), productos con garantía local importante (electrodomésticos grandes), y cuando el usuario tiene apuro. |

### Tiendas de Costa Rica según el tipo de producto

Las tiendas generales no cubren todo. Antes de buscar en Costa Rica, clasificar el producto y sumar las tiendas especializadas de su fila. Buscar en máximo 4 tiendas de Costa Rica por producto: primero las especializadas, después las generales en el orden de preferencia.

| Tipo de producto | Tiendas especializadas |
|---|---|
| Electrodomésticos grandes y pequeños (refrigeradoras, lavadoras, cocinas, aires, freidoras, licuadoras), TV y audio | Gollo, Importadora Monge, tienda oficial de la marca en CR |
| Computación, celulares, componentes, gaming | Extremetech, Intelec, Gollo, Importadora Monge |
| Herramientas, ferretería, construcción, jardín | EPA, Novex, El Lagar, Construplaza |
| Otro tipo (bebé, mascotas, deporte, belleza, oficina, autos, instrumentos...) | Ninguna fija: descubrirlas (abajo) |

**Descubrir tiendas para un tipo que no está en la tabla** (o cuando las de la fila no tienen el producto): una sola `WebSearch` con `tienda <tipo de producto> Costa Rica en línea` y otra con `"<marca modelo>" Costa Rica precio ₡` si ya hay modelo. Quedarse con 1-2 tiendas que tengan tienda en línea con precio en colones y dominio `.cr` o sección Costa Rica. Descartar marketplaces de usuarios (Facebook Marketplace, Encuentra24, Crautos) salvo que el usuario pida usados. Para buscar adentro de una tienda descubierta: traer `<dominio>/search?q={q}` o el buscador que muestre la página principal; si llega sin productos, buscar `site:<dominio> <modelo>` con WebSearch. Nombrar en Flags las tiendas descubiertas: `tienda local encontrada por búsqueda: <tienda>`.

### Buscar en tiendas de Costa Rica

WebSearch casi nunca devuelve tiendas de Costa Rica. Buscar directo en el buscador de cada tienda con la herramienta para traer páginas, reemplazando `{q}` por el término en español:

| Tienda | URL de búsqueda | Espacios en `{q}` | Probado 2026-10-24 |
|---|---|---|---|
| Walmart CR | `https://www.walmart.co.cr/{q}?_q={q}&map=ft` (`{q}` va dos veces) | `%20` | Jina, con precio |
| PriceSmart CR | JSON con `curl` (ver abajo). La página de búsqueda llega sin productos con Jina, Firecrawl y curl | texto plano | curl, probado 2026-10-31 |
| Pequeño Mundo | `https://tienda.pequenomundo.com/catalogsearch/result/?q={q}` | `%20` | Jina, con precio. El precio trae espacio de miles: `₡16 500,00` = ₡16.500 |
| Automercado | `https://automercado.cr/buscar?q={q}` | `%20` | Jina, con precio. Supermercado: no vende electrodomésticos |
| EPA | JSON con `curl` (ver abajo) | `%20` | curl, con precio |
| Novex | JSON con `curl` (ver abajo) | `%20` | curl, con precio |

PriceSmart, EPA y Novex arman sus resultados con JavaScript, así que su página de búsqueda llega vacía con `traer.sh`. Consultar los datos directo:

```bash
# PriceSmart CR (buscador Bloomreach; account_id y auth_key son públicos, vienen en la página; sin cookies ni sesión).
# price_CR_6401 viene en céntimos (10499500 = ₡104.995). 6401 es el club seleccionado por defecto (probablemente Zapote, sin confirmar).
# inventory_CR = stock en todo el país. Ficha: https://www.pricesmart.com/es-cr/<slug>. Para una categoría: "search_type":"category","q":"<código>" (ej. S20D23020 = Aspiradoras y cuidado de pisos).
Q="robot aspiradora"
curl -s -X POST 'https://www.pricesmart.com/api/br_discovery/getProductsByKeyword' -H 'Content-Type: application/json' -H 'Accept: application/json' \
  -d "[{\"url\":\"https://www.pricesmart.com/es-cr/busqueda\",\"ref_url\":\"https://www.pricesmart.com/es-cr/busqueda\",\"start\":0,\"rows\":48,\"q\":\"$Q\",\"fq\":[],\"search_type\":\"keyword\",\"account_id\":\"7024\",\"auth_key\":\"ev7libhybjg5h1d1\",\"domain_key\":\"pricesmart_bloomreach_io_es\",\"request_id\":1,\"view_id\":\"CR\",\"fl\":\"pid,title,brand,slug,price_CR_6401,inventory_CR,promoid_CR\"}]" \
  | python3 -c "import json,sys;d=json.load(sys.stdin)['response'];print('resultados:',d['numFound']);[print(x.get('title'),'| ₡',int(x.get('price_CR_6401',0))//100,'|',x.get('inventory_CR'),'|',x.get('promoid_CR'),'| https://www.pricesmart.com/es-cr/'+x.get('slug','')) for x in d['docs']]"

# EPA (tienda en línea: cr.epaenlinea.com). El precio del JSON viene SIN IVA: multiplicar por 1,13.
curl -s -g "https://cr.epaenlinea.com/es-cr/search/suggest.json?q={q}&resources[type]=product&resources[limit]=10" \
  | python3 -c "import json,sys;[print(p['title'],'| ₡',round(float(p['price'])*1.13),'|','https://cr.epaenlinea.com'+p['url']) for p in json.load(sys.stdin)['resources']['results']['products']]"

# Novex (buscador Doofinder). Sin el encabezado Origin responde 403.
curl -s -H "Origin: https://www.novex.cr" "https://us1-search.doofinder.com/5/search?hashid=291a512ede7496e55e7af479d788384c&query={q}&rpp=20" \
  | python3 -c "import json,sys;[print(r.get('title'),'| ₡',r.get('price'),'|',r.get('link')) for r in json.load(sys.stdin)['results']]"
```

Si el comando de Novex falla o devuelve vacío, el `hashid` pudo cambiar: saltar Novex y decirlo en una línea, sin reintentar.

Buscar primero en la tienda que va primero en el orden de preferencia. Si dos tiendas tienen el mismo modelo a precio parecido (≤5%), preferir la que está más arriba en el orden de preferencia de los ajustes.

Para cada resultado de Costa Rica, anotar si la tienda envía a domicilio y cuánto cobra. Buscarlo en la página del producto o en la página de envíos de la tienda. Si no se encuentra, anotar `envío a domicilio: sin confirmar`.

## Salida del modo búsqueda

Lista de candidatos para el Paso 3 del SKILL.md:

```
<Marca Modelo> | fuentes: <RTINGS, Reddit r/...> | URLs: <tienda1 url>, <tienda2 url>
```

Máximo 12 URLs en total.
