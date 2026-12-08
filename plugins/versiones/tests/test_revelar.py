"""revelar.py resuelve las rutas de los adjuntos sin abrir Finder (--no-abrir)."""
import json
import os
import subprocess
import sys

from base import SKILL, ConDatos


class TestRevelar(ConDatos):
    def correr(self, draft, *extra):
        path = os.path.join(self.tmp, "draft.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(draft, f, ensure_ascii=False)
        r = subprocess.run([sys.executable, os.path.join(SKILL, "revelar.py"), path, "--no-abrir", *extra],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_cwd_ruta_y_faltante(self):
        otro = os.path.join(self.tmp, "otra carpeta")
        os.makedirs(otro)
        open(os.path.join(self.tmp, "estudio (versión 2).pdf"), "w").close()
        open(os.path.join(otro, "foto.jpg"), "w").close()
        out = self.correr({"cwd": self.tmp, "adjuntos": [
            {"nombre": "estudio (versión 2).pdf"},
            {"nombre": "foto.jpg", "ruta": os.path.join(otro, "foto.jpg")},
            {"nombre": "no-existe.pdf"},
        ]}, "--pedido", "2026-12-08T16:00:00.000Z")
        self.assertEqual(out["abiertos"], ["estudio (versión 2).pdf", "foto.jpg"])
        self.assertEqual(out["faltan"], ["no-existe.pdf"])
        self.assertEqual(out["pedido"], "2026-12-08T16:00:00.000Z")

    def test_hilo_hereda_y_pisa(self):
        open(os.path.join(self.tmp, "a.pdf"), "w").close()
        draft = {"cwd": self.tmp, "adjuntos": [{"nombre": "a.pdf"}], "mensajes": [
            {"id": "m1"}, {"id": "m2", "adjuntos": []}]}
        self.assertEqual(self.correr(draft, "--msg", "m1")["abiertos"], ["a.pdf"])
        self.assertEqual(self.correr(draft, "--msg", "m2")["abiertos"], [])
