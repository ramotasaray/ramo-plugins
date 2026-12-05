#!/bin/bash
# Freno antes de cada push del repo público: secretos, palabras prohibidas, rutas de usuario y plugins completos.
# La lista de palabras vive fuera del repo, una por línea: PLUGINS_PROHIBIDAS=<ruta>
# (por defecto ~/.config/ramo-herramientas/prohibidas-publico.txt)
cd "$(dirname "$0")" || exit 2
mal=0
if command -v gitleaks >/dev/null; then
  gl="$(mktemp)"
  gitleaks dir . --no-banner --redact >/dev/null 2>"$gl" && gitleaks git . --no-banner --redact >/dev/null 2>>"$gl" && echo "OK gitleaks" || { echo "FALLA gitleaks"; tail -5 "$gl"; mal=1; }
  rm -f "$gl"
else echo "FALTA gitleaks"; mal=1; fi
if git grep -nIE --untracked '/Users/[A-Za-z0-9._-]+/' -- ':!verificar.sh'; then echo "FALLA rutas de usuario"; mal=1; else echo "OK rutas"; fi
lista="${PLUGINS_PROHIBIDAS:-$HOME/.config/ramo-herramientas/prohibidas-publico.txt}"
if [ -s "$lista" ]; then
  if grep -v '^#' "$lista" | grep -v '^$' | git grep -nIiwF --untracked -f /dev/stdin -- ':!verificar.sh'; then echo "FALLA palabras prohibidas"; mal=1; else echo "OK palabras"; fi
else echo "FALTA la lista de palabras ($lista)"; mal=1; fi
for d in plugins/*/; do
  n="$(basename "$d")"
  for f in .claude-plugin/plugin.json INSTALAR.md CLAUDE.md; do
    [ -f "$d$f" ] || { echo "FALTA $n/$f"; mal=1; }
  done
done
python3 -c "import json;json.load(open('.claude-plugin/marketplace.json'))" || { echo "FALLA marketplace.json"; mal=1; }
exit $mal
