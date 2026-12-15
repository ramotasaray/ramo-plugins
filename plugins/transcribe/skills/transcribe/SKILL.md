---
name: transcribe
allowed-tools:
  - Bash(yt-dlp *)
  - Bash(python3 ${CLAUDE_SKILL_DIR}/*)
  - Bash(python3 */transcribe/*)
  - Bash(mlx_whisper *)
  - Bash(fluidaudiocli *)
  - Bash(ffprobe *)
  - Bash(ffmpeg *)
  - Bash(command -v *)
  - Bash(cat ~/.config/transcribe/config)
  - Bash(~/.local/share/transcribe/pyannote-env/bin/python *)
  - Read
description: >-
  Transcribe audio o video a texto, con separación de hablantes. El motor sale de los ajustes de la máquina (~/.config/transcribe/config): sin ajustes es local (Parakeet Ultra para el texto y pyannote para los hablantes, Whisper de respaldo) y el audio no sale de la máquina; ElevenLabs Scribe v2 solo corre si los ajustes lo piden y hay llave. Acepta archivos y URLs (YouTube y demás, usando los subtítulos del sitio cuando alcanzan). Ruta por defecto para CUALQUIER pedido de transcripción, en español o inglés: "/transcribe", "transcribime esto", "pasá esto a texto", "quién dice qué", "transcribe this audio", un archivo de audio o video pegado, o una URL de video de la que se quiere el texto.
---

# Transcribe

Dos motores: **local** (Parakeet Ultra + pyannote, con Whisper de respaldo; el audio no sale de la máquina) y **Scribe** (ElevenLabs, en la nube, necesita llave). Cuál es el default depende de la máquina.

## Elegir motor

Primero leer los ajustes de esta máquina:

```bash
cat ~/.config/transcribe/config 2>/dev/null
```

Formato `clave=valor`, una por línea. Si el archivo no existe o falta una clave, vale el valor de la columna "Sin clave".

| Clave | Valores | Sin clave | Qué controla |
|---|---|---|---|
| `motor` | `local`, `scribe` | `local` | Motor por defecto |
| `transcripcion_local` | `parakeet`, `whisper` | `parakeet` | Qué transcribe el texto en el camino local |
| `hablantes_local` | `pyannote`, `fluidaudio` | `pyannote` | Qué separa los hablantes en el camino local |
| `aviso_reuniones` | `si`, `no` | `si` | Si se recuerda el tema del consentimiento antes de transcribir una reunión |

### Con `motor=local` (o sin ajustes)

| Situación | Motor |
|---|---|
| Cualquier pedido normal | **Local** (Camino B) |
| El usuario pide Scribe, dice que corresponde para ese material y ya puso la llave | Scribe (Camino A) |
| El local falla o sale mal | Decir qué falló y parar. **Nunca pasar a Scribe por cuenta propia** |

### Con `motor=scribe`

| Situación | Motor |
|---|---|
| Cualquier pedido normal | **Scribe** (Camino A) |
| El usuario dice "local", "offline", "sin subirlo" | Local (Camino B) |
| El audio no puede salir de la máquina (médico, legal, cliente bajo NDA) | Local (Camino B) |
| No hay internet | Local (Camino B) |
| Scribe devuelve error de llave o de cuota | Local (Camino B), avisando por qué se cambió |

**Nunca caer al local en silencio.** Si Scribe falla, decir qué falló antes de correr el local: el resultado va a ser peor y el usuario tiene que saberlo.

### Siempre

**Llave.** `scribe.py` sin llave termina con un mensaje y no llama a ningún servicio. El agente nunca pide, escribe ni copia una llave. Una llave personal no se usa para material de una empresa.

**Aviso de reuniones.** Con `aviso_reuniones=si`, antes de transcribir una reunión o llamada con otras personas, una sola vez por archivo: recordarle al usuario en una línea que grabar o transcribir reuniones de trabajo puede exigir autorización de la empresa y consentimiento de los participantes, incluso con un modelo local, y que Teams tiene su propia transcripción. Después hacer lo que el usuario decida. Videos propios, públicos, cursos y notas de voz: sin aviso. Con `aviso_reuniones=no`, no decir nada.

**Calidad.** Medido sobre un mismo audio real de 13 min en español (Whisper turbo + pyannote contra Scribe; el camino con Parakeet Ultra está medido en `local.md`, B.6):

| | Local (whisper + pyannote) | Scribe v2 |
|---|---|---|
| Tiempo total con hablantes | 2 min 14 s | 34 s |
| Costo | $0 | ~$0,09 |
| Calidad del texto | se degrada con ruido: inventa palabras y entra en bucles (desde el minuto 11 repitió una pregunta sin parar) | limpia, puntuada |
| Corte de turnos | mete dos voces en el mismo turno | correcto |

Medido el 2026-12-14 sobre 5 tramos (37 min: una conversación informal en español, un podcast y un panel con partes en spanglish), Parakeet Ultra + pyannote contra Scribe:

| | Local (Parakeet + pyannote) | Scribe v2 |
|---|---|---|
| Tiempo total con hablantes | 8 min 12 s (solo texto: 32 s) | 2 min 14 s |
| Palabras mal contra subtítulos humanos (podcast, 10 min) | 4,7% | 5,5% |
| Lo mismo, sin contar muletillas, tildes ni cifras | 3,2% | 2,1% |
| Tiempo atribuido a la persona correcta (podcast) | 98,7% | 99,0% |
| Voto a ciegas de una persona en los 13 tramos con más diferencia de la conversación informal | 2 | 10 (1 empate) |

Scribe gana en conversación informal. En audio claro las palabras quedan casi empatadas.

**Scribe puede juntar a dos personas en una etiqueta cuando hay muchas voces**: en las preguntas del público de un panel (7 hablantes) unió a dos mujeres que pyannote separó. Con 5 o más voces, revisar si una etiqueta cambia de identidad (otro nombre, otro oficio) antes de ponerle nombre.

El local es menos preciso en audio con ruido. Revisar la señal de bucle (paso B.4) antes de entregar.

## Cuándo NO usar este skill

- **Cuando importa lo que se VE** (una demo de producto, un tutorial con pantalla, alguien señalando un gráfico, "¿qué muestra en el minuto 12?") → `watch`. Ese skill extrae cuadros de imagen y los mira. Este solo produce texto.
- **Cuando piden una respuesta o un resumen de un video** ("¿qué dice de X?", "resumime este video", "de qué trata") → `watch`. Devuelve la respuesta sin meter la transcripción entera a la conversación. Este skill es para cuando se quiere el texto literal, o separar hablantes.

Este skill es para: quiero el texto de esto. El "esto" puede ser un archivo local o una URL.

## Paso 1 (compartido) — si lo que te dieron es una URL

Aplica cuando el input empieza con `http`. Si es un archivo local, saltar directo al camino que elegiste.

Requiere `yt-dlp`. Solo material público o propio.

### Primero: preguntar qué subtítulos tiene, sin bajar nada

```bash
yt-dlp --list-subs "URL"
```

Sale una lista de idiomas disponibles. Los automáticos aparecen bajo un encabezado aparte que dice `automatic captions`; los escritos por una persona, bajo `Available subtitles`.

### Ruteo

| Qué hay | Qué hacer |
|---|---|
| Subtítulos de cualquier tipo, manuales o automáticos | Bajar el archivo de subtítulos y usarlo como transcripción. Segundos, cero cómputo. **No bajar el audio.** |
| Sin subtítulos en ningún idioma | Bajar solo el audio y seguir con el camino que elegiste. |
| el usuario pidió separar hablantes | Bajar el audio **siempre**, aunque haya subtítulos. Ningún subtítulo de YouTube trae hablantes, ni los automáticos ni los manuales. |

### Bajar subtítulos

```bash
yt-dlp --skip-download --write-subs --write-auto-subs \
  --sub-langs "es.*,en.*" --sub-format "vtt" \
  -o "~/Downloads/%(title)s.%(ext)s" "URL"
```

- `--skip-download` — no baja el video ni el audio, solo el archivo de texto.
- `--sub-langs "es.*,en.*"` — español e inglés y sus variantes (`es-419`, `en-US`). Ajustar si el video está en otro idioma.
- Sale un `.vtt`: texto con marcas de tiempo. Leerlo directo.

Los automáticos de YouTube vienen sin puntuación y sin mayúsculas, en una tira corrida. Eso es normal, no es un error de la descarga. Si el usuario necesita el texto limpio para leer, avisarle que se puede arreglar en un segundo paso, o rehacerlo con Whisper bajando el audio.

### Bajar solo el audio

```bash
yt-dlp -x --audio-format m4a -o "~/Downloads/%(title)s.%(ext)s" "URL"
```

`-x` extrae la pista de audio y descarta el video. Una hora de video pesa unos 30 MB así, contra unos 700 MB bajándolo entero.

**El archivo se queda en `~/Downloads/` con el título del video como nombre.** No borrarlo al terminar: si después el usuario pide separar hablantes, ya está bajado y no hay que repetir la descarga.

### Cuando la descarga falla

`yt-dlp` escribe el motivo en stderr. Los casos frecuentes, y qué decirle al usuario:

- **Pide login o es privado** → no hay vuelta sin las credenciales. Decirlo y parar, no reintentar.
- **Bloqueado por región** → igual, parar.
- **`Unable to extract` o similar** → suele ser que YouTube cambió algo y `yt-dlp` quedó viejo. Correr `brew upgrade yt-dlp` y reintentar una vez.

## Camino A — Scribe v2 (solo con `motor=scribe` o pedido explícito con llave)

El motor vive en `${CLAUDE_SKILL_DIR}/scribe.py`. Es stdlib pura, no hay que instalar nada. La llave, si corresponde usarla, la escribe el usuario en `~/.config/elevenlabs/config`.

### A.1 — transcribir

Sin separar hablantes:

```bash
python3 ${CLAUDE_SKILL_DIR}/scribe.py "ARCHIVO" \
  --language spa --format txt -o "ARCHIVO.txt"
```

Separando hablantes, que es lo normal cuando hay más de una persona:

```bash
python3 ${CLAUDE_SKILL_DIR}/scribe.py "ARCHIVO" \
  --diarize --language spa -o "ARCHIVO-hablantes.md"
```

Transcribir y separar pasan en la misma llamada. **No hay un paso de diarización aparte como en el camino local.**

### A.2 — los flags

| Flag | Cuándo |
|---|---|
| `--diarize` | Hay más de una persona. Sale un `.md` con turnos etiquetados. |
| `--speakers N` | Ver la regla de abajo. Implica `--diarize`. |
| `--language` | Código ISO-639-3: `spa`, `eng`. Omitir si es spanglish. |
| `--keyterms "a,b,c"` | Nombres propios y jerga que el modelo no va a adivinar. Cuesta 20% más. |
| `--format` | `md` (turnos, default), `txt` (texto corrido), `json` (respuesta cruda), `segments` (para el pipeline de `watch`). |

### A.3 — la regla de `--speakers`

**Pasarlo solo cuando el número es un hecho, no una corazonada. Si hay duda, omitirlo.**

Esto es al revés que en el camino local, donde forzar el número casi siempre ayuda. Medido sobre el mismo audio de 13 minutos:

| | Turnos | Turno más largo | Resultado |
|---|---|---|---|
| Sin `--speakers` | 134 | 624 chars | parte a cada persona en dos etiquetas, pero corta bien |
| `--speakers 2` | 41 | **3.278 chars** | **desastre**: metió 5 minutos de diálogo en un solo turno |
| `--speakers 3` | 131 | 423 chars | **el mejor** |

Quedarse corto con el número es el peor error posible: Scribe fusiona personas y el turno deja de servir. Pasarse no hace daño, solo parte a alguien en dos etiquetas que después se fusionan leyendo.

Si el número se puede deducir del contenido: **una primera corrida sin el flag, leer quién es quién, y recién ahí volver a correr con el número exacto.** Son 34 segundos y nueve centavos, sale barato hacerlo dos veces.

### A.4 — ponerle nombre a los hablantes

La salida trae etiquetas anónimas (`speaker_0`, `speaker_1`). Leer los primeros turnos, deducir quién es quién por el contenido, y reemplazar. Si dos etiquetas son obviamente la misma persona, fusionarlas en el reemplazo.

**Confirmar el mapeo con el usuario antes de reescribir el archivo.**

### A.5 — entregar

El archivo queda junto al original, y se le pasa al usuario como link markdown (o con `SendUserFile` si la herramienta existe). Nunca pegar la transcripción entera en el chat.

### A.6 — cuando falla

- **`Scribe rechazó la petición: HTTP 401`** → la llave no sirve. Revisar `~/.config/elevenlabs/config`.
- **`HTTP 422`** → algún parámetro está mal armado, casi siempre el `language_code`. Usa ISO-639-3 (`spa`), no `es`.
- **`HTTP 429`** → cuota o límite de ritmo. El script reintenta solo. Si insiste, avisar (y con `motor=scribe`, ofrecer el camino local).
- **Sin internet** → con `motor=scribe`, camino local avisando; con `motor=local`, parar.

Archivos de más de 40 MB: el script extrae audio mono 16 kHz antes de subir. Pasa solo, no hay que hacer nada.

## Camino B — local: Parakeet Ultra + pyannote (default sin ajustes)

Gratis, offline, el audio nunca sale de la máquina. Texto con Parakeet Ultra (`fluidaudiocli`), hablantes con pyannote, y Whisper (mlx_whisper) de respaldo.

**El camino local requiere instalación previa**: `fluidaudiocli` (Parakeet, se compila una vez), pyannote con token de Hugging Face para hablantes y, de respaldo, mlx_whisper. Si `command -v fluidaudiocli` no encuentra nada, decirle al usuario que no está instalado y ofrecer instalarlo (los pasos de B.6 en `local.md`); mientras tanto, si el audio está en un solo idioma, usar Whisper (`uv tool install mlx-whisper --python 3.12`). No instalar sin que lo pida.

Respaldos, siempre avisando en una línea qué se cambió y por qué:

- Sin `fluidaudiocli`, o `transcripcion_local=whisper`, o un idioma que Parakeet no cubre (25 idiomas europeos, español e inglés incluidos), o un resultado que sale mal → Whisper turbo, solo si el audio está en un único idioma.
- Sin token de Hugging Face, o `hablantes_local=fluidaudio` → `diarize.py --engine fluidaudio` (no pide token, menos preciso).
- Spanglish: Parakeet. **No usar Whisper para audio que mezcla idiomas**: traduce un idioma al otro y se salta frases (medido, ver B.6). Si Parakeet sale flojo, decirlo y parar.

**Antes de correr nada, leer `local.md` completo** (mismo folder): instalación, elección de idioma, comando, diarización con pyannote, Parakeet Ultra (B.6) y los errores ya diagnosticados.

## Archivos de este skill

| Archivo | Qué es |
|---|---|
| `scribe.py` | Motor de Scribe. Lo usa este skill. |
| `local.md` | Camino B completo (Parakeet Ultra, pyannote y Whisper de respaldo). Se lee solo si toca el camino local. |
| `diarize.py` | Diarización local y fusión con la transcripción. Solo Camino B. |
