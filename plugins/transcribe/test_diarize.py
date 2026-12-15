"""Prueba: una respuesta corta en medio de la frase de otro queda con su propio hablante."""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "skills" / "transcribe"))
import diarize

palabras = ["vamos", "a", "empezar", "claro", "con", "el", "tema"]
datos = {"wordTimings": [{"word": p, "startTime": i, "endTime": i + 0.9} for i, p in enumerate(palabras)]}
turnos = [{"start": 0, "end": 3, "speaker": "A"}, {"start": 3, "end": 4, "speaker": "B"},
          {"start": 4, "end": 7, "speaker": "A"}]
with tempfile.TemporaryDirectory() as carpeta:
    ruta = Path(carpeta) / "t.json"
    ruta.write_text(json.dumps(datos))
    filas = diarize.merge(diarize.load_segments(ruta), turnos)
assert [(f["speaker"], f["text"]) for f in filas] == [
    ("A", "vamos a empezar"), ("B", "claro"), ("A", "con el tema")], filas
print("OK diarize: hablante por palabra")
