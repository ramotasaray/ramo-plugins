#!/usr/bin/env python3
"""Muestra en Finder, ya seleccionados, los adjuntos de un mensaje del borrador.

Lo corre Claude cuando la pagina manda el aviso "[versiones] adjuntos": el usuario apreto
Copiar y va a arrastrar los archivos a WhatsApp, Teams o un formulario. La pagina no puede
abrir Finder por su cuenta (claude.ai bloquea los links que no son web, probado el 2026-12-08),
por eso lo hace este lado.

Uso:
  python3 revelar.py <draft.json> [--msg <mid>] [--pedido <ts>] [--no-abrir]

Imprime una linea JSON que Claude escribe tal cual en el campo `finder` del doc del mensaje:
  {"pedido": "<ts>", "abierto": "<ahora>", "abiertos": [...], "faltan": [...]}
La pagina compara `pedido` con el suyo para saber que la respuesta es a su clic.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

SOLO = "__solo"

# Finder "reveal" con una lista deja todos seleccionados; `open -R a b` solo selecciona el
# ultimo (medido el 2026-12-08).
APPLESCRIPT = [
    "on run argv",
    "set l to {}",
    "repeat with p in argv",
    "set end of l to (POSIX file (contents of p)) as alias",
    "end repeat",
    'tell application "Finder"',
    "reveal l",
    "activate",
    "end tell",
    "end run",
]


def adjuntos_de(d, mid):
    """Lista de adjuntos del mensaje `mid`, con la misma herencia que contrato.py."""
    if mid and mid != SOLO:
        for m in d.get("mensajes") or []:
            if m.get("id") == mid:
                return m.get("adjuntos", d.get("adjuntos") or [])
        raise SystemExit("ERROR: el borrador no tiene un mensaje con id " + repr(mid) + ".")
    if d.get("mensajes") and not d.get("secciones"):
        return d["mensajes"][0].get("adjuntos", d.get("adjuntos") or [])
    return d.get("adjuntos") or []


def resolver(d, mid, draft_path):
    """Devuelve [(nombre, ruta_absoluta)]. `ruta` gana; si no, `cwd` del borrador + `nombre`."""
    base = d.get("cwd") or os.path.dirname(os.path.abspath(draft_path))
    out = []
    for a in adjuntos_de(d, mid):
        nombre = a.get("nombre", "")
        ruta = a.get("ruta") or os.path.join(base, nombre)
        out.append((nombre, os.path.abspath(os.path.expanduser(ruta))))
    return out


def revelar(rutas):
    try:
        subprocess.run(["osascript"] + sum([["-e", l] for l in APPLESCRIPT], []) + rutas,
                       check=True, capture_output=True, timeout=20)
    except (subprocess.SubprocessError, OSError):
        # Sin permiso de Automatizacion sobre Finder: al menos uno queda seleccionado.
        subprocess.run(["open", "-R", rutas[-1]], check=False)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("draft", help="ruta al draft.json")
    ap.add_argument("--msg", default=SOLO, help="id del mensaje (hilos)")
    ap.add_argument("--pedido", default="", help="el pedido=<ts> del aviso de la pagina")
    ap.add_argument("--no-abrir", action="store_true", help="solo resolver rutas, sin Finder")
    args = ap.parse_args()

    with open(args.draft, encoding="utf-8") as f:
        d = json.load(f)
    pares = resolver(d, args.msg, args.draft)
    abiertos = [(n, r) for n, r in pares if os.path.isfile(r)]
    faltan = [n for n, r in pares if not os.path.isfile(r)]

    if abiertos and not args.no_abrir:
        if sys.platform != "darwin":
            raise SystemExit("ERROR: revelar.py solo abre Finder en Mac.")
        revelar([r for _, r in abiertos])

    print(json.dumps({
        "pedido": args.pedido,
        "abierto": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "abiertos": [n for n, _ in abiertos],
        "faltan": faltan,
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
