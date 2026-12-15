# Plugin transcribe

Skill `/transcribe`: audio o video a texto con hablantes. Camino local por defecto (Parakeet Ultra vía `fluidaudiocli` + pyannote, Whisper de respaldo); ElevenLabs Scribe solo si `~/.config/transcribe/config` dice `motor=scribe` y hay llave. Este repo es el original de la skill; el autor mantiene una copia en su repo privado.

## Verificar

Desde la raíz del repo:

```bash
python3 -m py_compile plugins/transcribe/skills/transcribe/diarize.py plugins/transcribe/skills/transcribe/scribe.py && python3 plugins/transcribe/test_diarize.py && ./verificar.sh
```

Con `fluidaudiocli` instalado, prueba real: `fluidaudiocli transcribe AUDIO.wav --model-version ultra --output-json out.json` y después `diarize.py --transcript-json out.json --engine fluidaudio`.

## Reglas

- Nada personal ni llaves (repo público). Lo personal va en `~/.config/transcribe/config` de cada máquina.
- Todo servicio en la nube queda apagado hasta que el usuario lo pida en sus ajustes y ponga su llave. Nunca pasar de local a nube solo.
- Subir `version` en `.claude-plugin/plugin.json` en cada cambio que deba llegar a los usuarios.
- Mediciones (B.6 de `local.md`): un solo audio por categoría, no es benchmark. Los audios de prueba son personales: no citar su contenido.
