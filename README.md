# ramo-plugins

Marketplace de Claude Code con cinco plugins:

- **transcribe**: audio o video a texto, con separación de hablantes. Local por defecto (Parakeet Ultra + pyannote); ElevenLabs Scribe v2 es opcional con tu propia llave. Guía: [plugins/transcribe/INSTALAR.md](plugins/transcribe/INSTALAR.md).
- **watch**: preguntarle cosas a un video. Es el plugin de [bradautomates/claude-video](https://github.com/bradautomates/claude-video), listado acá para instalar todo de una vez.
- **versiones**: arma un mensaje en tres largos y lo muestra en una página para elegir, editar y copiar; opcional, envío programado por Gmail. Guía: [plugins/versiones/INSTALAR.md](plugins/versiones/INSTALAR.md).

```bash
claude plugin marketplace add ramotasaray/ramo-plugins
claude plugin install transcribe@ramo-plugins
claude plugin install watch@ramo-plugins
claude plugin install versiones@ramo-plugins
claude plugin install session-handoff@ramo-plugins
claude plugin install product-pick@ramo-plugins
```
- **session-handoff**: al cerrar una sesión deja un resumen en un solo bloque para que un agente nuevo retome sin perder contexto. Guía: [plugins/session-handoff/INSTALAR.md](plugins/session-handoff/INSTALAR.md).
- **product-pick**: compara productos o los busca desde una descripción y elige el mejor por costo puesto en tu casa en Costa Rica (casillero en Miami o tienda local). Guía: [plugins/product-pick/INSTALAR.md](plugins/product-pick/INSTALAR.md).

## Recomendado: Cache Keeper

Mod de Nate Herk (MIT) que mantiene tibia la caché de las conversaciones largas y avisa antes de un reinicio caro. No vive en este repo; se instala desde el suyo:

```bash
claude plugin marketplace add nateherkai/claude-code-mods
claude plugin install cache-keeper@nateherk-mods
```
