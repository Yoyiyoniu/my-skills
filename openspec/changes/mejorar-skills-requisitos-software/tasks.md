# Tasks

## 1. Material compartido y fuentes

- [x] 1.1 Crear `_rup-comun/material-unidad-1-5.md` con los ejemplos del PDF (UCS Autenticar usuario, CRUD Mantener información del docente, `[SUE-SRS-01..06]`, `PBI-US-01`, enunciado del problema, cadena de trazabilidad y FURPS) y la nota de que son ejemplos de forma, no datos del SGI; verificar que cada fragmento aparece con su procedencia y que no se transcribió el PDF completo.
- [x] 1.2 Añadir `F18..F22` a la tabla de fuentes de `_rup-comun/reglas-comunes.md` (IEEE 610.12-1990, ISO/IEC/IEEE 29148:2018, SWEBOK v4 beta 2022, Grady & Caswell 1987, Subahi 2023) con nivel de evidencia A/B; verificar que los IDs no colisionan con `F1..F17` y que la nota sobre normas de pago sigue vigente.

## 2. rup-caso-de-uso

- [x] 2.1 Añadir `_rup-comun/material-unidad-1-5.md` al orden de lectura de `rup-caso-de-uso/SKILL.md` después de `references/negative-prompt.md`; verificar que el orden sigue siendo obligatorio y numerado.
- [x] 2.2 Añadir las reglas `U25..U29` a `rup-caso-de-uso/references/reglas-redaccion.md`: subflujos CRUD con datos de la fuente, flujos alternos con desenlace explícito, postcondición con éxito y sin cambios, separación de requerimientos especiales y extensiones, y trazabilidad del requisito numerado al caso de uso; verificar que cada regla nueva tiene ID, forma y fuente `F18/F19`.
- [x] 2.3 Ampliar `rup-caso-de-uso/references/guia-secciones.md` con la representación de los subflujos como pasos de `flujo_basico` con `subpasos` y la frase fija para extensiones vacías; verificar que el contrato del JSON no gana campos nuevos.
- [x] 2.4 Ejecutar `uv run rup-caso-de-uso/scripts/generar.py rup-caso-de-uso/assets/ejemplo.json --solo-lint` y verificar que no aparecen bloqueos nuevos respecto a la línea base.

## 3. rup-glosario

- [x] 3.1 Añadir `_rup-comun/material-unidad-1-5.md` al orden de lectura de `rup-glosario/SKILL.md` después de `references/negative-prompt.md`; verificar que el orden sigue siendo obligatorio y numerado.
- [x] 3.2 Añadir las reglas `G7..G9` a `rup-glosario/references/reglas-redaccion.md`: candidatos desde las cinco partes del enunciado del problema, definición de "requisito de software" con sus dos normas, y definición por categoría y rasgos sin circularidad; verificar que cada regla nueva cita una fuente aplicable (`F18`/`F19` en el glosario; `F21` pertenece a FURPS) y no inventa una tercera fuente.
- [x] 3.3 Ampliar `rup-glosario/references/guia-secciones.md` con la extracción de candidatos desde el enunciado del problema y la confirmación previa del usuario; verificar que el paso 1 del flujo de `SKILL.md` sigue presentando la lista antes de redactar.
- [x] 3.4 Ejecutar `uv run rup-glosario/scripts/generar.py rup-glosario/assets/ejemplo.json --solo-lint` y verificar que no aparecen bloqueos nuevos respecto a la línea base.

## 4. rup-especificacion-suplementaria

- [x] 4.1 Añadir `_rup-comun/material-unidad-1-5.md` al orden de lectura de `rup-especificacion-suplementaria/SKILL.md` después de `references/negative-prompt.md`; verificar que el orden sigue siendo obligatorio y numerado.
- [x] 4.2 Añadir las reglas `S11..S14` a `rup-especificacion-suplementaria/references/reglas-redaccion.md`: clasificación FURPS con subatributos, políticas funcionales transversales, trazabilidad necesidad → característica → requisito → actor → caso de prueba y fuentes del material; verificar que cada regla nueva cita `F19/F21/F22` y que FURPS se atribuye a Grady & Caswell.
- [x] 4.3 Ampliar `rup-especificacion-suplementaria/references/guia-secciones.md` con los subatributos FURPS por sección y la cadena de trazabilidad, sin convertir los ejemplos bancarios o TCP/IP en requisitos del proyecto; verificar que la sección de comprobaciones sigue exigiendo umbrales dados por el usuario.
- [x] 4.4 Ejecutar `uv run rup-especificacion-suplementaria/scripts/generar.py rup-especificacion-suplementaria/assets/ejemplo.json --solo-lint` y verificar que no aparecen bloqueos nuevos respecto a la línea base.

## 5. README

- [x] 5.1 Añadir una fila de "Especificación de requisitos de software" a la tabla "Documentación" de `README.md` que remita a las tres skills; verificar que no se crea una fila para `srs-ieee` ni para una skill inexistente.
- [x] 5.2 Marcar `[x]` en "Meta 1.5: Especificación de requisitos de software" y "Meta T1.5 Especificación de Requisitos de software"; verificar que el resto de casillas de "Metas y laboratorios" conserva su estado anterior.

## 6. Verificación integrada

- [x] 6.1 Comprobar que las cuatro specs del change se satisfacen con los archivos entregados y que `openspec validate mejorar-skills-requisitos-software` pasa sin errores de formato; verificar el resultado del comando.
- [x] 6.2 Comprobar que no se modificaron los globales `~/.config/opencode/skill/srs-ieee` ni `~/.claude/skills/srs-ieee`, ni los archivos `assets/plantilla.*` o `assets/ejemplo.json`; verificar con `git status` que el diff toca solo archivos previstos en este change.
