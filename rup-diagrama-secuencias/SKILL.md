---
name: rup-diagrama-secuencias
description: Crea la realización de un caso de uso en PlantUML (.puml): un diagrama de secuencia por subflujo y su diagrama de clases, con estereotipos límite, control y entidad según la práctica de la materia, validados con scripts de Python sin instalar nada. Usar cuando el usuario pida un diagrama de secuencias, la realización de un caso de uso, o revisar uno en .puml.
---

# Realización de casos de uso

Produce un `.puml` por subflujo y un `.puml` de clases del caso de uso. No genera imágenes.

## Antes de escribir

Lee estos archivos, en este orden:

1. `preguntas-respuestas.md`, junto al JSON, si ya existe: lo que el usuario ya respondió. Es obligatorio.
2. `references/negative-prompt.md`: qué no hacer. Es obligatorio.
3. `references/reglas.md`: reglas con su fuente y contrato del JSON.
4. `references/reglas-escritura.md`: cómo se escribe cada mensaje y cada respuesta.
5. `../_rup-comun/registro-preguntas.md`: cómo guardar preguntas y respuestas.

## Reglas que no se negocian

- **Nada se inventa.** Lo que no salga del usuario o de sus documentos es `[PENDIENTE: qué falta]`.
- **Los `.puml` numerados de `docs/diagramas-secuencia/` no son modelo.** No siguen la práctica.
- **Cada pregunta y respuesta se guarda** en `preguntas-respuestas.md`, con la sección `## DS <Caso de uso>`. Sus respuestas prevalecen y no se vuelven a preguntar.
- **El usuario no instala nada.** Todo funciona con `python3`. No pidas Java, Graphviz, PlantUML ni imágenes.

## Leer los documentos existentes

Si el proyecto tiene el JSON del documento, léelo directamente. Los `.docx` se leen con Python, sin LibreOffice:

```bash
uv run .claude/skills/_rup-comun/leer_docx.py "docs/<documento>.docx"
```

## Flujo

Cada vez que el usuario responda, guarda la pregunta y su respuesta textual en el registro antes de seguir.

1. **Lee el caso de uso.** Usa su JSON en `docs/rup/fuentes/` si existe. Identifica las clases por estereotipo y los subflujos. Presenta la lista al usuario antes de escribir.
2. **Escribe el JSON** fuera de la carpeta de salida, con `assets/ejemplo.json` como modelo. El primer mensaje lo envía el actor. Con un actor, prosa corta como `Registrar inmueble`; entre objetos, firmas como `registrarInmueble(datos)`; las respuestas, nombres como `inmueble`.
3. **Revisión manual.** Revisa cada subflujo con las tres preguntas de `references/reglas-escritura.md` y anota los cambios en el registro.
4. **Revisa** desde la raíz del repositorio:
   ```bash
   python3 .claude/skills/rup-diagrama-secuencias/scripts/generar.py entrada.json --solo-lint
   ```
5. **Texto:** Los mensajes son etiquetas: no pasan por `humanizer`.
6. **Genera:**
   ```bash
   python3 .claude/skills/rup-diagrama-secuencias/scripts/generar.py entrada.json
   ```
   Queda en `docs/diagramas-secuencia/DS <Caso de uso> - <Subflujo>.puml` y `docs/diagrama-clases/DC <Caso de uso>.puml`. El `DC` incluye como operaciones las llamadas que recibe cada clase.
7. **Informa** de los avisos que queden y de lo que no se pudo comprobar.

Si aún hay pendientes, genera un borrador y dilo con claridad:

```bash
python3 .claude/skills/rup-diagrama-secuencias/scripts/generar.py entrada.json --borrador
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
