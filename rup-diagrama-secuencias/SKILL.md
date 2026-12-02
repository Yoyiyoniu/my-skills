---
name: rup-diagrama-secuencias
description: Crea la realización de un caso de uso en PlantUML (.puml): un diagrama de secuencia por subflujo del UCS, uno completo que los une con separadores, y su diagrama de clases, con pantalla, control y una sola base de datos como la referencia de la profesora, validados con scripts de Python sin instalar nada. Usar cuando el usuario pida un diagrama de secuencias, la realización de un caso de uso, o revisar uno en .puml.
---

# Realización de casos de uso

Produce por caso de uso un `.puml` de secuencia con todo el caso, uno por cada subflujo del UCS y un `.puml` de clases. Sigue la forma del código de referencia de la profesora (`DS01_Administrar_Inmuebles`). El generador no dibuja imágenes; ver «Imágenes».

## Antes de escribir

Lee estos archivos, en este orden:

1. `preguntas-respuestas.md`, junto al JSON, si ya existe: lo que el usuario ya respondió. Es obligatorio.
2. `references/negative-prompt.md`: qué no hacer. Es obligatorio.
3. `assets/referencia.puml`: el diagrama de referencia de la profesora. Es obligatorio.
4. `references/reglas.md`: reglas con su fuente y contrato del JSON.
5. `references/reglas-escritura.md`: cómo se escribe cada mensaje y cada respuesta.
6. `../_rup-comun/registro-preguntas.md`: cómo guardar preguntas y respuestas.

## Reglas que no se negocian

- **Nada se inventa.** Lo que no salga del usuario o de sus documentos es `[PENDIENTE: qué falta]`.
- **El modelo es `assets/referencia.puml`.** Es el código de referencia de la profesora: todo diagrama de secuencia sigue esa forma.
- **Cada pregunta y respuesta se guarda** en `preguntas-respuestas.md`, con la sección `## DS <Caso de uso>`. Sus respuestas prevalecen y no se vuelven a preguntar.
- **Ningún flujo queda fuera.** Cada flujo alterno del UCS es una rama; si falta uno, la versión final no se genera.
- **Una sola base de datos para todo el sistema.** Su nombre sale de una respuesta del usuario, una vez, y se registra en `## Bases de datos`. Se dibuja al final de cada diagrama. Los participantes van en este orden: actores y sistemas externos, GUI, control, entidades y base de datos. `BaseDeDatos`, `BD` y otros nombres genéricos no generan.
- **Los subflujos no son alternos.** Las operaciones que terminan bien (Registrar, Consultar, Modificar…) son subflujos del UCS, cada uno en su diagrama. Solo los fallos son ramas `alt`.
- **El usuario no instala nada para generar el `.puml`.** Todo funciona con `python3`. Las imágenes sí necesitan PlantUML; ver «Imágenes».

## Leer los documentos existentes

Si el proyecto tiene el JSON del documento, léelo directamente. Los `.docx` se leen con Python, sin LibreOffice:

```bash
uv run .claude/skills/_rup-comun/leer_docx.py "docs/<documento>.docx"
```

## Flujo

Cada vez que el usuario responda, guarda la pregunta y su respuesta textual en el registro antes de seguir.

1. **Lee el caso de uso.** Usa su JSON en `docs/rup/fuentes/` si existe. Identifica la pantalla (`Pantalla <Nombre>`), el control (`Control <Nombre>`), las bases de datos y todos los flujos, básico y alternos. Decide en qué paso empieza cada flujo alterno y qué fragmento usa (`alt`, `opt` o `loop`). Presenta la lista al usuario antes de escribir.
2. **Pregunta cómo se llama la base de datos del sistema.** Es una sola para todas las clases. Si el registro ya tiene la respuesta en `## Bases de datos`, úsala y no vuelvas a preguntar. Si no, propón la forma Pascal `BD<Sistema>`, como `BDSGI`, y guarda la respuesta textual en `## Bases de datos`. No supongas un nombre.
3. **Escribe el JSON** fuera de la carpeta de salida, con `assets/ejemplo.json` como modelo. Un subflujo por cada subflujo del UCS, más el flujo básico, que llama a cada uno con un `ref`. Cada flujo alterno es una rama de un `alt` dentro de su subflujo, con su `flujo`. El primer mensaje lo envía el actor. Con el actor, prosa como `Ingresar a sección de inmuebles` o `"Propiedad registrada correctamente"`; de la pantalla al control, firmas como `obtenerInmuebles()`; a la base, prosa como `consultar inmuebles`; las respuestas, prosa como `lista de inmuebles` u `OK`.
4. **Revisión manual.** Revisa cada subflujo con las tres preguntas de `references/reglas-escritura.md` y anota los cambios en el registro.
5. **Revisa** desde la raíz del repositorio:
   ```bash
   python3 .claude/skills/rup-diagrama-secuencias/scripts/generar.py entrada.json --solo-lint
   ```
6. **Texto:** Los mensajes son etiquetas: no pasan por `humanizer`.
7. **Genera:**
   ```bash
   python3 .claude/skills/rup-diagrama-secuencias/scripts/generar.py entrada.json
   ```
   Queda en `docs/diagramas-secuencia/`: `DS <Caso de uso>.puml`, con el caso completo (el flujo básico y cada subflujo tras un separador `== Subflujo ==`, sin los `ref`), y `DS <Caso de uso> - <Subflujo>.puml` por cada subflujo. Y en `docs/diagrama-clases/`: `DC <Caso de uso>.puml`, con como operaciones las llamadas que recibe cada clase.
8. **Informa** de los avisos que queden y de lo que no se pudo comprobar.

Si aún hay pendientes, genera un borrador y dilo con claridad:

```bash
python3 .claude/skills/rup-diagrama-secuencias/scripts/generar.py entrada.json --borrador
```

## Imágenes

Cada `.puml` tiene su imagen con el mismo nombre; solo cambia la extensión: `DS Consultar recibos.puml` → `DS Consultar recibos.png`. Con PlantUML instalado:

```bash
plantuml -tpng -pipe < "docs/diagramas-secuencia/DS Consultar recibos.puml" > "docs/diagramas-secuencia/DS Consultar recibos.png"
```

No uses `plantuml -tpng archivo.puml`: `DS` y `DDS` llevan un identificador en `@startuml` (`DS05_...`), y PlantUML nombra la imagen con él.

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
