---
name: rup-diagrama-paquetes
description: Crea el diagrama de paquetes de un sistema en PlantUML (.puml) según la práctica 10 de la materia. Agrupa por servicio las clases de dominio y de análisis, pone en cada paquete una nota con sus clases y une los paquetes con dependencias «import» o «access» sin ciclos. Lo valida con scripts de Python sin instalar nada. Usar cuando el usuario pida un diagrama de paquetes, agrupar clases en paquetes, o revisar uno en .puml.
---

# Diagrama de paquetes

Produce un `.puml` por sistema y no genera imágenes.

## Antes de escribir

Lee estos archivos en este orden:

1. `preguntas-respuestas.md`, junto al JSON, si ya existe. Es obligatorio, porque contiene lo que el usuario ya respondió.
2. `references/negative-prompt.md`, obligatorio: qué no hacer.
3. `references/reglas.md`: las reglas con su fuente, el criterio para elegir «import» o «access» y el contrato del JSON.
4. `../_rup-comun/registro-preguntas.md`: cómo guardar las preguntas y respuestas.

## Reglas que no se negocian

- **Nada se inventa.** Las clases salen del modelo de dominio y de los `DC`. Lo que falte se escribe como `[PENDIENTE: qué falta]`.
- **La agrupación la aprueba el usuario.** Preséntala antes de generar. Si hay ciclos, pregunta cómo romperlos.
- **Cada pregunta y su respuesta se guardan** en `preguntas-respuestas.md`, en la sección `## DP <Sistema>`. Esas respuestas mandan y no se vuelven a preguntar.
- **El usuario no instala nada.** Todo funciona con `python3`. No pidas Java, Graphviz, PlantUML ni imágenes.

## Flujo

Cada vez que el usuario responda, guarda en el registro la pregunta y su respuesta textual antes de seguir.

1. **Reúne las clases.** Lee el modelo de dominio y los `DC` de cada caso de uso. Pregunta si en las notas van solo las clases de dominio, solo las de análisis o las dos.
2. **Propón la agrupación por servicio** con una tabla de paquete y clases, y señala los sistemas externos. Espera la aprobación del usuario.
3. **Deduce las dependencias** de las asociaciones del dominio y de las BD que usa cada Control. Decide «import» o «access» con la tabla de `references/reglas.md`. Si aparece un ciclo, presenta opciones y pregunta.
4. **Escribe el JSON** fuera de la carpeta de salida, con `assets/ejemplo.json` como modelo. Incluye `fuentes.dominio` y `fuentes.clases` para que se compruebe que están todas las clases.
5. **Revisa** desde la raíz del repositorio:
   ```bash
   python3 .claude/skills/rup-diagrama-paquetes/scripts/generar.py entrada.json --solo-lint
   ```
6. **Texto:** pasa las descripciones del sistema y de los paquetes por la skill `humanizer` y pon `redaccion.humanizer_aplicado: true`. Los nombres de paquete son etiquetas y no pasan por ella.
7. **Genera:**
   ```bash
   python3 .claude/skills/rup-diagrama-paquetes/scripts/generar.py entrada.json
   ```
   El diagrama queda en `docs/diagrama-paquetes/DP <Sistema>.puml`. Si el JSON trae `matricula`, el nombre es `Matrícula-DP <Sistema>.puml`, como pide la práctica.
8. **Informa** de los avisos que queden y de lo que no se pudo comprobar.

Si quedan pendientes, genera un borrador y dilo con claridad:

```bash
python3 .claude/skills/rup-diagrama-paquetes/scripts/generar.py entrada.json --borrador
```

## Revisar un `.puml` existente

Informa cada problema con su línea y no modifica el archivo:

```bash
python3 .claude/skills/_rup-comun/validar_puml.py "docs/diagrama-paquetes/DP <Sistema>.puml"
```

## Opciones

| Opción | Efecto |
|---|---|
| `--salida CARPETA` | Escribe en otra carpeta |
| `--borrador` | Admite pendientes y falta de registro; no es una versión final |
| `--sobrescribir` | Reemplaza los archivos existentes, que por defecto se protegen |
| `--registro RUTA` | Usa otro registro de preguntas y respuestas |
| `--solo-lint` | Revisa sin crear ningún archivo |

El validador comprueba reglas y estructura, pero no dibuja el diagrama. Para entregarlo en Visual Paradigm, el usuario lo arma a mano a partir del `.puml`.
