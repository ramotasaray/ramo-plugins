# Instalar /product-pick

`/product-pick` compara productos (o los busca si solo le dices qué quieres) y te dice cuál conviene más según lo que te cuesta puesto en tu casa en Costa Rica: precio, flete del casillero en Miami o envío de la tienda local.

## 1. Instalar (2 minutos)

Abre Claude Code y pega esto tal cual:

```text
Instálame el plugin product-pick: corre `claude plugin marketplace add ramotasaray/ramo-plugins` y `claude plugin install product-pick@ramo-plugins`. Después, en ~/.claude/settings.json, dentro de extraKnownMarketplaces, deja la entrada "ramo-plugins" con su "source" de GitHub (repo ramotasaray/ramo-plugins) y "autoUpdate": true. Muéstrame cómo quedó.
```

Cierra Claude Code y vuelve a abrirlo.

## 2. Tus tarifas (5 minutos, una vez)

La primera vez que lo uses, va a calcular el flete con tarifas de ejemplo y te va a ofrecer guardar las tuyas. Ten a mano las tarifas de tu casillero (precio por libra aérea, precio por pie cúbico marítimo y mínimos) y el cashback de tu membresía de PriceSmart si tienes. Quedan en `~/.claude/product-pick-datos/ajustes.md`, solo en tu computadora.

## 3. Requisitos

- Ninguno obligatorio. Lee las páginas con las herramientas de Claude Code. Costo: gratis.
- Opcional, Apify (para Amazon cuando la página no carga y para opiniones de Reddit): cuenta en apify.com a tu nombre (5 minutos, plan gratis con $5 de créditos al mes) y su programa de terminal con sesión iniciada (`apify login`).

## 4. Usarlo

- Comparar: `/product-pick` y pega 2 a 8 links de productos.
- Buscar: `/product-pick quiero una freidora de aire para 2 personas`.

## 5. Actualizaciones

Llegan solas con `autoUpdate: true`: Claude Code trae la versión nueva cuando está publicada en GitHub. Reinicia Claude Code para usarla.
