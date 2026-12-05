# Plugin session-handoff

Skill `/session-handoff`: resumen de fin de sesión en un solo bloque de código, más la documentación de lo que debe sobrevivir (archivo de decisiones del proyecto y memoria). Sin dependencias.

## Verificar

Desde la raíz del repo: `./verificar.sh`. Prueba a mano: correr `/session-handoff` al final de una sesión corta y revisar que entrega un único bloque de código.

## Reglas

- Nada personal ni llaves (repo público). Las reglas propias del usuario (por ejemplo su `CLAUDE.md`) no se citan en la skill.
- Subir `version` en `.claude-plugin/plugin.json` en cada cambio que deba llegar a los usuarios.
- Este repo es el original; el autor mantiene una copia en su repo privado.
