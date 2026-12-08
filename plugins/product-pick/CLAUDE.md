# Plugin product-pick

Skill `/product-pick`: compara 2-8 productos o los busca desde una descripción, y elige por value-for-money sobre el costo puesto en casa en Costa Rica. Archivos: `SKILL.md` (flujo), `buscar.md` (modo búsqueda y tiendas de CR), `envio.md` (flete del casillero), `rubric.md` (scoring), `ajustes-ejemplo.md` (plantilla de los ajustes del usuario en `~/.claude/product-pick-datos/ajustes.md`).

## Verificar

Desde la raíz del repo: `./verificar.sh`. Prueba a mano: `/product-pick` con 2 links de Amazon y revisar que la tabla trae flete y total en casa.

## Reglas

- Nada personal ni llaves (repo público). Tarifas del casillero, certificados de sales tax, membresías y orden de tiendas van en los ajustes del usuario, nunca en la skill.
- Subir `version` en `.claude-plugin/plugin.json` en cada cambio que deba llegar a los usuarios.
- Este repo es el original; el autor mantiene una copia en su repo privado.
