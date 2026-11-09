---
name: rup-diagrama-estados
description: Crea diagramas de estados en PlantUML (.puml) para las clases que cambian de estado, con estados, eventos, condiciones y acciones según la práctica de la materia, validados con scripts de Python sin instalar nada. Usar cuando el usuario pida un diagrama de estados, el ciclo de vida de una clase, o revisar uno en .puml.
---

# Diagrama de estados

Produce un `.puml` por cada clase que transita por varios estados. No genera imágenes.

## Antes de escribir

Lee estos archivos, en este orden:

1. `preguntas-respuestas.md`, junto al JSON, si ya existe: lo que el usuario ya respondió. Es obligatorio.
2. `references/negative-prompt.md`: qué no hacer. Es obligatorio.
3. `references/reglas.md`: reglas con su fuente y contrato del JSON.
4. `references/reglas-escritura.md`: cómo se escribe cada estado, evento y acción.
5. `../_rup-comun/registro-preguntas.md`: cómo guardar preguntas y respuestas.

## Reglas que no se negocian

- **Nada se inventa.** Lo que no salga del usuario o de sus documentos es `[PENDIENTE: qué falta]`.
- **Los `.puml` numerados de `docs/diagramas-secuencia/` no son modelo.** No siguen la práctica.
- **Cada pregunta y respuesta se guarda** en `preguntas-respuestas.md`, con la sección `## DE <Clase>`. Sus respuestas prevalecen y no se vuelven a preguntar.
- **El usuario no instala nada.** Todo funciona con `python3`. No pidas Java, Graphviz, PlantUML ni imágenes.

## Leer los documentos existentes

Si el proyecto tiene el JSON del documento, léelo directamente. Los `.docx` se leen con Python, sin LibreOffice:

```bash
uv run .claude/skills/_rup-comun/leer_docx.py "docs/<documento>.docx"
```

## Flujo

Cada vez que el usuario responda, guarda la pregunta y su respuesta textual en el registro antes de seguir.

1. **Identifica las clases con estados.** Busca en los documentos y presenta la lista al usuario antes de escribir. Una clase sin cambios de estado no lleva diagrama.
2. **Escribe el JSON** fuera de la carpeta de salida, con `assets/ejemplo.json` como modelo. Estados en forma Pascal, eventos como sustantivos y acciones con un infinitivo.
3. **Verbaliza.** Escribe en el registro la frase patrón de cada estado, como indica `references/reglas-escritura.md`. Si una no tiene sentido, corrige el nombre o pregunta.
4. **Revisa** desde la raíz del repositorio:
   ```bash
   python3 .claude/skills/rup-diagrama-estados/scripts/generar.py entrada.json --solo-lint
   ```
5. **Texto:** Pasa la descripción de la clase por la skill `humanizer` y pon `redaccion.humanizer_aplicado: true`. Los estados y eventos son etiquetas.
6. **Genera:**
   ```bash
   python3 .claude/skills/rup-diagrama-estados/scripts/generar.py entrada.json
   ```
   Queda en `docs/diagramas-estados/DE <Clase>.puml`.
7. **Informa** de los avisos que queden y de lo que no se pudo comprobar.

Si aún hay pendientes, genera un borrador y dilo con claridad:

```bash
python3 .claude/skills/rup-diagrama-estados/scripts/generar.py entrada.json --borrador
```

## Revisar un `.puml` existente

Informa cada problema con su línea y no modifica el archivo:

```bash
python3 .claude/skills/_rup-comun/validar_puml.py "docs/ruta/diagrama.puml"
```

## Opciones

| Opción | Efecto |
|---|---|
| `--salida CARPETA` | Escribe en otra carpeta |
| `--borrador` | Admite pendientes y falta de registro; no es una versión final |
| `--sobrescribir` | Reemplaza los archivos existentes, que por defecto se protegen |
| `--registro RUTA` | Usa otro registro de preguntas y respuestas |
| `--solo-lint` | Revisa sin crear ningún archivo |

El validador comprueba reglas y estructura, pero no dibuja el diagrama. Un archivo válido aquí podría necesitar ajustes en PlantUML.
