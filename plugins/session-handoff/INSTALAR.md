# Instalar /session-handoff

`/session-handoff` cierra una sesión de Claude Code: anota las decisiones que no deben perderse y te entrega un bloque de texto para pegar en una sesión nueva, que retoma justo donde quedaste.

## 1. Instalar (2 minutos)

Abre Claude Code y pega esto tal cual:

```text
Instálame el plugin session-handoff: corre `claude plugin marketplace add ramotasaray/ramo-plugins` y `claude plugin install session-handoff@ramo-plugins`. Después, en ~/.claude/settings.json, dentro de extraKnownMarketplaces, deja la entrada "ramo-plugins" con su "source" de GitHub (repo ramotasaray/ramo-plugins) y "autoUpdate": true. Muéstrame cómo quedó.
```

Cierra Claude Code y vuelve a abrirlo.

## 2. Requisitos

Ninguno: no necesita programas, cuentas ni llaves. Costo: gratis.

## 3. Usarlo

Al final de una sesión escribe `/session-handoff`. Opcional: dile para qué vas a usar la próxima sesión ("/session-handoff seguir con el informe"). Copia el bloque que te entrega y pégalo en la sesión nueva.

## 4. Actualizaciones

Llegan solas con `autoUpdate: true`: Claude Code trae la versión nueva cuando está publicada en GitHub. Reinicia Claude Code para usarla.

Nota: si ya tienes otra skill llamada `session-handoff` (por ejemplo de otro plugin), la tuya o la del plugin puede quedar tapada. Desinstala una de las dos.
