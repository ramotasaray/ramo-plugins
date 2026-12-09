# Ajustes de product-pick

Copiá este archivo a `~/.claude/product-pick-datos/ajustes.md` y cambiá los valores por los tuyos. La skill lo lee en cada corrida. Los valores de abajo son de ejemplo: no son las tarifas de ningún casillero en particular.

## Trato

- trato: vos            # vos, tú o usted: cómo te habla la skill

## Casillero

- nombre: (tu casillero)
- tarifa_aerea_por_lb: 4.50          # USD por libra
- min_aereo_lb: 1
- tiempo_aereo: ~1,5 semanas desde la bodega de Miami
- tarifa_maritima_por_pie3: 30       # USD por pie cúbico; borrá la línea si tu casillero no tiene marítimo
- min_maritimo_pie3: 1
- tiempo_maritimo: ~2,5 semanas desde la bodega de Miami
- todo_incluido: sí                  # sí = la tarifa ya trae impuestos de importación y entrega en casa

## Sales tax de Florida

- exoneracion_sales_tax: no          # sí si la bodega tiene certificado DR-14 FAA
- certificado_vence: (AAAA-MM-DD)
- carta: (opcional: nombre del PDF en ~/.claude/product-pick-datos/, para mandarle a la tienda)

## Tiendas locales

- orden_preferencia: PriceSmart, EPA, Novex, Automercado, Pequeño Mundo, Walmart CR
- no_usar: (tiendas que no querés ver; las especializadas por tipo de producto ya las busca la skill)
- PriceSmart: cashback 0%, garantía 1 año en tienda    # poné el cashback de tu membresía si tenés
