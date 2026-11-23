---
name: documento-vision-sgi
description: Redacta y genera el Documento de Visión de SGI en .docx sobre la plantilla guardada en la skill, con la estructura del documento v2.1 del proyecto, hechos del documento vigente y entrevista, sin inventar datos. Usar cuando el usuario pida crear, redactar, rehacer o revisar el Documento de Visión de SGI o el documento de visión del proyecto, aunque no mencione RUP.
---

# Documento de Visión SGI

Produce el Documento de Visión sobre la plantila `assets/plantila.docx`, con siete secciones y sus subsecciones, y un historial de revisiones.

## Antes de redactar

Lee estos archivos, en este orden:

0. `preguntas-respuestas.md`, junto al JSON, si ya existe: lo que el usuario ya respondió. Es obligatorio.
1. `references/negative-prompt.md`: qué no escribir. Es obligatorio.
2. `references/reglas-redaccion.md`: cómo se escribe cada sentencia.
3. `references/guia-secciones.md`: qué va en cada sección y el contrato del JSON.
4. `../_rup-comun/redaccion-humanizada.md`: cómo usar `humanizer`.
5. `../_rup-comun/reglas-comunes.md`: fuentes y conflictos, cuando dudes de una regla.
6. `../_rup-comun/registro-preguntas.md`: cómo guardar preguntas, respuestas y datos de la edición.

## Reglas que no se negocian

- **El documento de `docs/` es fuente de hechos y de formato.** No es modelo de redacción: si contiene notas de trabajo o texto guía de la plantila, se descartan.
- **Nada se inventa.** Actores, cifras, fechas, autores y hechos vienen del documento vigente o del usuario. Lo demás es `[PENDIENTE: qué falta]`.
- **Si dos fuentes se contradicen, pregunta.** No elijas por tu cuenta.
- **Cada pregunta y respuesta se guarda.** Usa `preguntas-respuestas.md`, con la sección `## Documento de Visión`, como indica `../_rup-comun/registro-preguntas.md`. Sus respuestas prevalecen sobre el documento y no se vuelven a preguntar.
- **Cada edición se confirma.** Antes de generar, sugiere la fecha, la versión, la descripción y el autor de esta edición, y pide su confirmación. Una sugerencia sin confirmar no vale. La versión sigue siendo 2.1.
- **`humanizer` es obligatorio** antes de una versión final.

## Leer los documentos existentes

Lee los `.docx` con Python. No uses LibreOffice ni `soffice` para leer su contenido (el generador sí usa `soffice` al comprobar el PDF). Desde la raíz del repositorio:

```bash
uv run ../my-skills/_rup-comun/leer_docx.py "docs/ Documento de Visión SGI v2.1.docx"
```

## Flujo

Cada vez que el usuario responda, guarda la pregunta y su respuesta textual en el registro antes de seguir.

1. **Reúne los hechos.** Lee `docs/ Documento de Visión SGI v2.1.docx` para sacar lo que ya dice y pregunta lo que falte o sea dudoso. No copies notas de trabajo ni texto guía.
2. **Redacta el JSON** en un archivo fuera de `docs/`, con `assets/ejemplo.json` como modelo y `references/guia-secciones.md` como contrato.
3. **Revisa** desde la raíz del repositorio:
   ```bash
   uv run ../my-skills/documento-vision-sgi/scripts/generar.py entrada.json --solo-lint
   ```
   Corrige los bloqueos y revisa cada aviso.
4. **Invoca la skill `humanizer`** como indica `../_rup-comun/redaccion-humanizada.md`. Después pon `redaccion.humanizer_aplicado: true`.
5. **Vuelve a revisar** con `--solo-lint`: `humanizer` no debe haber cambiado nada protegido.
6. **Confirma la edición.** Presenta una sugerencia para la fecha, la descripción y el autor, como indica `../_rup-comun/registro-preguntas.md`, y pide confirmarlas o cambiarlas. Mantén la versión 2.1. Guarda las respuestas en el registro, añade la revisión al `historial` y pon `redaccion.revision_confirmada: true`.
7. **Genera:**
   ```bash
   uv run ../my-skills/documento-vision-sgi/scripts/generar.py entrada.json --sobrescribir
   ```
   El documento queda en `docs/ Documento de Visión SGI v2.1.docx`. El generador rellena la plantila y solo reemplaza el archivo si pasan el lint y la comprobación de PDF.
8. **Informa** de los avisos que queden y de los datos que confirmaste. El índice se actualiza con F9 si el equipo abre el documento en Word.

Si aún hay pendientes, genera un borrador y dilo con claridad:

```bash
uv run ../my-skills/documento-vision-sgi/scripts/generar.py entrada.json --borrador --salida ruta.docx
```

## Opciones

| Opción | Efecto |
|---|---|
| `--salida RUTA` | Escribe en otra ruta |
| `--borrador` | Admite pendientes, bloqueos del lint y falta de registro; no es una versión final |
| `--sobrescribir` | Reemplaza el archivo existente, que por defecto se protege |
| `--pdf` | Deja también una copia en PDF |
| `--registro RUTA` | Usa otro registro de preguntas y respuestas |
| `--solo-lint` | Revisa sin crear ningún documento |

Requiere `uv`, LibreOffice (`soffice`) y `pdftotext`, igual que las skills hermanas.
