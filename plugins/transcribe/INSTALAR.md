# Instalar /transcribe

`/transcribe` convierte audio o video en texto y dice quién habla. Por defecto corre en tu Mac, sin subir nada: Parakeet Ultra escribe el texto y pyannote separa a las personas. Si quieres, puedes activar la nube (ElevenLabs Scribe).

## 1. Instalar (2 minutos)

Abre Claude Code y pega esto tal cual:

```text
Instálame el plugin transcribe: corre `claude plugin marketplace add ramotasaray/ramo-plugins` y `claude plugin install transcribe@ramo-plugins`. Después, en ~/.claude/settings.json, dentro de extraKnownMarketplaces, deja la entrada "ramo-plugins" con su "source" de GitHub (repo ramotasaray/ramo-plugins) y "autoUpdate": true. Muéstrame cómo quedó.
```

Cierra Claude Code y vuelve a abrirlo.

## 2. Programas que necesita

Solo Mac con chip Apple (M1 o más nuevo). Cada uno lo instala Claude cuando se lo pides, uno por uno:

| Qué | Para qué | Cómo conseguirlo | Tiempo | Costo |
|---|---|---|---|---|
| uv | Instalar pyannote y Whisper | `brew install uv` | 1 min | Gratis |
| ffmpeg y yt-dlp | Leer audio y bajar videos de una URL | `brew install ffmpeg yt-dlp` (necesitas [Homebrew](https://brew.sh)) | 3 min | Gratis |
| Herramientas de Apple (Xcode Command Line Tools) | Compilar Parakeet | `xcode-select --install` y aceptar la ventana | 10 min | Gratis |
| Parakeet Ultra (`fluidaudiocli`) | Escribir el texto | Pídele a Claude: "instala Parakeet para transcribe". Se compila una vez; los modelos se bajan solos | 5 min | Gratis |
| pyannote | Separar quién habla | Pídele a Claude: "instala pyannote para transcribe". Necesita un token gratis de [Hugging Face](https://huggingface.co/settings/tokens) y aceptar las condiciones del modelo `pyannote/speaker-diarization-community-1`. El audio no se sube | 10 min | Gratis |
| Whisper (`mlx_whisper`), opcional | Respaldo si Parakeet no sirve para tu idioma | Pídele a Claude: "instala Whisper para transcribe" | 5 min, 1,6 GB | Gratis |

Sin token de Hugging Face igual hay hablantes, con un motor más rápido y algo menos preciso (FluidAudio).

## 3. Usarlo

Escribe `/transcribe` y pasa un archivo o un link. Ejemplo: "transcribe esta reunión y dime quién dice qué".

## 4. Ajustes (opcional)

El archivo `~/.config/transcribe/config` guarda tus ajustes, una línea `clave=valor`. Si no existe, todo es local.

| Clave | Valores | Sin clave |
|---|---|---|
| `motor` | `local`, `scribe` | `local` |
| `transcripcion_local` | `parakeet`, `whisper` | `parakeet` |
| `hablantes_local` | `pyannote`, `fluidaudio` | `pyannote` |
| `aviso_reuniones` | `si`, `no` | `si` |

### Activar la nube (ElevenLabs Scribe)

Más limpio en audio con ruido, pero **el audio se sube a ElevenLabs**. Para activarlo:

1. Crea una cuenta en elevenlabs.io y una API key (cuesta unos $0,09 por 13 minutos de audio).
2. Guarda la key en `~/.config/elevenlabs/config` (Claude no la pide ni la escribe: tú la pones).
3. Agrega `motor=scribe` a `~/.config/transcribe/config`.

Si es una reunión de trabajo, revisa antes si tu empresa permite grabarla o transcribirla.

## 5. Actualizaciones

Llegan solas: con `autoUpdate: true`, Claude Code trae la versión nueva cuando está publicada en GitHub. Reinicia Claude Code para usarla.
