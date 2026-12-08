# product-pick: costo puesto en casa (Costa Rica)

El precio que se compara en la rúbrica es el **total que paga el usuario hasta que el producto llega a su casa**. Calcularlo para cada producto con estas reglas y con los valores del archivo de ajustes del usuario (`~/.claude/product-pick-datos/ajustes.md`, ver "Ajustes" en el SKILL.md).

## Casillero (freight forwarder en Miami)

Los valores salen de la sección **Casillero** de los ajustes: tarifa aérea por libra, tarifa marítima por pie cúbico, mínimos, tiempos desde la bodega de Miami, y si la tarifa es todo incluido.

- **Tarifa todo incluido** (`todo_incluido: sí`): cubre transporte, trámites de importación, impuestos de Costa Rica y entrega en casa. No se suma nada más después de Miami.
- **Tarifa sin impuestos** (`todo_incluido: no`): sumar los impuestos de importación de Costa Rica que indiquen los ajustes, o decir en Flags `impuestos de importación no incluidos en el total`.
- **Sin ajustes de casillero**: usar los valores de ejemplo de `ajustes-ejemplo.md` y poner en Flags `tarifas del casillero de ejemplo: confirmá las tuyas`.

Redondeo (salvo que los ajustes digan otra cosa):
- **Aéreo**: por libra entera. Cualquier fracción sobre una libra se cobra como la libra siguiente (1,1 lb = 2 lb; 2,01 lb = 3 lb).
- **Marítimo**: en medios pies cúbicos. El volumen sube al siguiente 0,5 pie³ (0,31 = 0,5; 0,51 = 1; 1,01 = 1,5).

### Sales tax de Florida

Leer `exoneracion_sales_tax` en los ajustes.

- **Con certificado vigente** (la bodega del casillero es una dirección de forwarding agent certificada por Florida, formulario DR-14 FAA, y hoy es antes de la fecha de vencimiento de los ajustes): calcular los totales importados SIN sales tax. El certificado le permite a la tienda no cobrar el tax, pero la tienda decide si lo acepta. Si una tienda cobra sales tax en el checkout, decir en Flags: `<tienda> cobra sales tax: pedir exoneración con la carta del casillero (<archivo según los ajustes>).` Si los ajustes no nombran una carta: `<tienda> cobra sales tax: pedirle al casillero su certificado de exoneración.`
- **Certificado vencido**: preguntarle al usuario si el casillero lo renovó antes de seguir calculando sin tax.
- **Sin certificado o sin dato**: calcular sin sales tax (Amazon y la mayoría de tiendas no lo cobran al enviar a una bodega de exportación) y, si la página muestra tax, sumarlo y decirlo en Flags.

## Cálculo para productos importados (EE. UU. y China)

```
peso_lb       = peso del paquete en libras (si solo hay peso del artículo, sumarle 10% por empaque)
peso_cobrado  = max(min_aereo_lb, ceil(round(peso_lb, 2)))   # redondear a 2 decimales ANTES del ceil: 3,0000004 lb cuenta como 3 lb, no 4
pies_cubicos  = (largo × ancho × alto del paquete en pulgadas) / 1728
pies_cobrados = max(min_maritimo_pie3, ceil(round(pies_cubicos, 3) × 2) / 2)   # al siguiente 0,5 pie³; el round evita que 1,0000004 cuente como 1,5
aereo         = peso_cobrado × tarifa_aerea_por_lb
maritimo      = pies_cobrados × tarifa_maritima_por_pie3
envio_a_miami = lo que cobra la tienda por enviar a Miami (Amazon: $0 con Prime o pedido ≥$35; si no se sabe, $0 y decirlo)
total_aereo    = precio + envio_a_miami + aereo
total_maritimo = precio + envio_a_miami + maritimo
```

Si el casillero no tiene ruta marítima (los ajustes no traen tarifa marítima), usar solo aéreo.

Elegir la ruta para el total que entra a la rúbrica:
- Usar la más barata de las dos.
- Si la diferencia es <$10, usar aéreo (llega antes).
- Si el producto tiene batería de litio grande (power banks >100 Wh, baterías de herramientas, scooters), muchos casilleros no la mandan por aire: usar marítimo y decirlo en Flags.
- Mostrar en el output las dos opciones cuando el marítimo ahorre ≥$20.

Si la página solo trae dimensiones del artículo (Amazon vía Jina casi nunca trae "Package Dimensions"): estimar el paquete como artículo + 1 pulgada por lado y decir en Flags que el marítimo es estimado.

Conversión de unidades: 1 kg = 2,2046 lb. 1 cm = 0,3937 pulgadas.

### Tiempo total de entrega

```
EE. UU.: envío de la tienda a Miami (2-5 días típico; usar el que diga la página) + tiempo aéreo o marítimo del casillero
China:   envío de AliExpress/Temu a Miami (usar el que diga la página; típico 1-3 semanas) + tiempo del casillero
```

## Cálculo para productos de tiendas en Costa Rica

```
total = precio × (1 − cashback de esa tienda según los ajustes) + envío a domicilio
```

- **Cashback o descuento de membresía** (sección Tiendas locales de los ajustes, ej. `PriceSmart: cashback 5%`): restarlo siempre del precio de esa tienda. En la columna Precio, mostrar el precio de página; en Flete/envío o en una línea debajo del producto, poner `incluye <N>% cashback <tienda>`. Sin dato en los ajustes: no restar nada.
- **Garantía local** (sección Tiendas locales, ej. `PriceSmart: garantía 1 año en tienda`): usarla en Practicality de la rúbrica. Si la ficha no dice otra cosa, asumir la de los ajustes.
- Si la tienda envía a domicilio: usar ese costo y el tiempo que indique.
- Si no envía o no se encontró: total = precio, y anotar `retiro en tienda` o `envío sin confirmar` en la columna Flete/envío.
- Precios en colones: convertir a USD con el tipo de cambio del día para comparar.

## Tipo de cambio

Solo se necesita si el set de comparación incluye al menos un producto de una tienda de Costa Rica (su precio viene en colones, y hay que mostrar el total en ambas monedas). Si todos los productos son de EE. UU. o China, trabajar solo en USD: no consultar el tipo de cambio, no mostrar columnas ni totales en ₡ y no poner la línea de tipo de cambio al final.

Nunca hardcodear. Consultarlo una vez por corrida:

```bash
curl -s https://open.er-api.com/v6/latest/USD | python3 -c "import json,sys;print(round(json.load(sys.stdin)['rates']['CRC']))"
```

Si falla, pedirle al usuario el tipo de cambio del día. Mostrar el usado al final del output.
