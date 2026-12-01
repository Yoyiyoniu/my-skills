---
name: rup-diagrama-despliegue
description: Crea el diagrama de despliegue de la práctica 11 de Requerimientos y Diseño de Software en PlantUML (.puml) dentro de docs/diagrama-despliegue/, con nodos procesador, dispositivo o nodo, artefactos anidados y conectores etiquetados con el protocolo. Lo valida con scripts de Python sin instalar nada. Usar cuando el usuario pida un diagrama de despliegue, la topología física del sistema, nodos y artefactos, o revisar uno en .puml, aunque no diga la palabra "deployment".
---

# Diagrama de despliegue

Produce un `.puml` por sistema en `docs/diagrama-despliegue/` y no genera imágenes. El PDF de la práctica pide Visual Paradigm; aquí se entrega el fuente PlantUML y el usuario arma esa versión a mano, igual que con `DP` y `DS`.

## Antes de escribir

Lee estos archivos en este orden:

1. `preguntas-respuestas.md`, junto al JSON, si ya existe. Es obligatorio: contiene lo que el usuario ya respondió.
2. `references/negative-prompt.md`, obligatorio: qué no hacer.
3. `references/reglas.md`: las reglas con su fuente de la práctica 11, la notación y lo que no se pudo confirmar.
4. `../_rup-comun/registro-preguntas.md`: cómo guardar las preguntas y respuestas.

## Reglas que no se negocian

- **Nada se inventa.** Los nodos, artefactos y conectores salen del usuario o de sus documentos. Lo que falte se escribe como `[PENDIENTE: qué falta]`.
- **La clasificación la aprueba el usuario.** Un nodo es procesador si ejecuta software escrito para iniciar el sistema, y dispositivo si solo controla su propia funcionalidad. Si el usuario no quiere esa distinción, el nodo es `nodo` (`<<node>>`). Presenta la clasificación antes de generar.
- **Cada conector lleva protocolo** o tipo de conexión. Un conector sin etiqueta impide la generación.
- **Todo artefacto vive dentro de un nodo.** Un artefacto sin nodo impide la generación.
- **Cada pregunta y su respuesta se guardan** en `preguntas-respuestas.md`, en la sección `DD <Sistema>`. Esas respuestas mandan y no se vuelven a preguntar.
- **El usuario no instala nada.** Todo funciona con `python3`. No pidas Java, Graphviz, PlantUML ni imágenes.
- **Un CTA, un archivo.** Solo `.puml`, siempre en `docs/diagrama-despliegue/`, con nombre `DD <Sistema>.puml` o `Matrícula-DD <Sistema>.puml` si el JSON trae matrícula.

## Flujo

Cada vez que el usuario responda, guarda la pregunta y su respuesta textual antes de seguir.

1. **Reúne la topología.** Pregunta qué nodos tiene el sistema y qué software ejecuta cada uno para clasificarlos como procesador, dispositivo o nodo.
2. **Identifica artefactos** y asígnelos al nodo que los ejecuta. Si el dato no viene de una fuente, márcalo como pendiente.
3. **Define los conectores** entre nodos y pregunta el protocolo o tipo de conexión de cada uno. Si un componente ofrece una interfaz, declárala en `puertos` y únela con `enlaces` desde quien la usa; son líneas punteadas, no conectores de red.
4. **Escribe el JSON** fuera de la carpeta de salida, con `assets/ejemplo.json` como modelo. Incluye `fuentes` para que se sepa de dónde salen los nodos. Si el sistema tiene muchos elementos, usa `vista: "general"` para la topología y `vista: "componentes"` para las interfaces: son dos `.puml` complementarios y evita que las líneas se crucen.
5. **Revisa** desde la raíz del proyecto consumidor:
   ```bash
   python3 /home/yoyoz/dev/my-skills/rup-diagrama-despliegue/scripts/generar.py entrada.json --solo-lint
   ```
   Si el JSON está en `docs/rup/fuentes/` y el registro en la carpeta del diagrama, añade `--registro docs/diagrama-despliegue/preguntas-respuestas.md`.
6. **Texto:** pasa las descripciones por la skill `humanizer` y pon `redaccion.humanizer_aplicado: true`. Los nombres de nodos y artefactos son etiquetas y no pasan por ella.
7. **Genera:**
   ```bash
   python3 /home/yoyoz/dev/my-skills/rup-diagrama-despliegue/scripts/generar.py entrada.json
   ```
   El diagrama queda en `docs/diagrama-despliegue/DD <Sistema>.puml`. Si el JSON trae `matricula`, el nombre es `Matrícula-DD <Sistema>.puml`, como pide la práctica.
8. **Informa** de los avisos que queden y de lo que no se pudo comprobar. Recuerda que los parámetros de la página 2 — rendimiento, mantenibilidad, escalabilidad, portabilidad y comprensibilidad — son revisión manual, no errores.

Si quedan pendientes, genera un borrador y dilo con claridad:

```bash
python3 /home/yoyoz/dev/my-skills/rup-diagrama-despliegue/scripts/generar.py entrada.json --borrador
```

## Revisar un `.puml` existente

Informa cada problema con su línea y no modifica el archivo:

```bash
python3 /home/yoyoz/dev/my-skills/_rup-comun/validar_puml.py "docs/diagrama-despliegue/DD <Sistema>.puml"
```

El validador detecta el tipo por las líneas `node`, así que no hace falta `--tipo despliegue`.

## Opciones

| Opción | Efecto |
|---|---|
| `--salida CARPETA` | Escribe en otra carpeta |
| `--borrador` | Admite pendientes y falta de registro; no es una versión final |
| `--sobrescribir` | Reemplaza los archivos existentes, que por defecto se protegen |
| `--registro RUTA` | Usa otro registro de preguntas y respuestas |
| `--solo-lint` | Revisa sin crear ningún archivo |

## Alcance

Las instrucciones de Visual Paradigm de las páginas 6 a 9 del pdf copian otras prácticas y no se usan como reglas. Los ejemplos en imagen de las páginas 4 a 8 no se reproducen. La entrega final en Blackboard lleva fuente e imagen con el nombre `Matrícula-DD Sistema bibliotecario`; esta skill entrega el fuente `.puml` y deja la imagen al usuario.
