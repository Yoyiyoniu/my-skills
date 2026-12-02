---
name: rup-diagrama-secuencias-diseno
description: Convierte la realización de análisis de un caso de uso en su realización de diseño (práctica 8) en PlantUML (.puml): los mensajes entre objetos se renombran como firmas Java (camelCase) y el diagrama de clases declara los métodos que recibe cada clase, con visibilidad, atributos y tipos. Usar cuando el usuario pida el diagrama de secuencias de diseño, la realización de diseño, o el diagrama de diseño a partir del de análisis.
---

# Realización de casos de uso de diseño

Convierte los `DS`/`DC` de análisis en `DDS`/`DDC` (práctica 8): conserva fragmentos y ramas del análisis y amplía los participantes con una línea de vida por cada entidad del modelo de dominio que el caso de uso manipula; cambia la forma de los mensajes a Java. Genera lo mismo que el análisis: el `DDS` del caso completo, con separadores por subflujo, y un `DDS` por cada subflujo. No genera imágenes; ver «Imágenes» en `rup-diagrama-secuencias`.

## Antes de escribir

Lee estos archivos, en este orden:

1. `preguntas-respuestas.md`, junto al JSON, si ya existe: lo que el usuario ya respondió. Es obligatorio.
2. `references/negative-prompt.md`: qué no hacer. Es obligatorio.
3. `references/reglas.md`: reglas de la práctica 8 y contrato del JSON de diseño.
4. `references/reglas-escritura.md`: cómo se escribe cada firma, método y atributo en Java.
5. `assets/referencia-DDS.puml` y `assets/referencia-DDC.puml`: el ejemplo «Prestar libros» terminado.
6. `../_rup-comun/registro-preguntas.md`: cómo guardar preguntas y respuestas.
7. `docs/diagramas/fuentes/Modelo clase dominio.json`, o la ruta en `fuentes.dominio` del JSON de análisis: las entidades del dominio. Es de solo lectura.

## Reglas que no se negocian

- **Nada se inventa.** Firmas, argumentos y tipos salen del análisis, del UCS o de una respuesta del usuario; lo que falte es `[PENDIENTE: qué falta]`.
- **Parte del análisis y no lo toca.** Los archivos `DS`/`DC` del análisis no se modifican: el diseño se escribe aparte.
- **Entre objetos, firma Java; con un actor y en las respuestas, prosa.** `registrarPrestamo(usuario, libros)`, nunca `registrar_prestamo()` ni «registrar préstamo» entre objetos.
- **Cada llamada recibida es un método.** Si una clase recibe una firma en el `DDS`, la declara en el `DDC`; la versión final no se genera si falta (DD4).
- **Cada pregunta y respuesta se guarda** en `preguntas-respuestas.md`, con la sección `## DDS <Caso de uso>`.
- **El Modelo existe en los dos diagramas.** Cada entidad del dominio que el caso de uso manipula se declara como `entity` en el `DDS` y como clase `<<entity>>` en el `DDC`, con atributos y relaciones del modelo. El `DDS` no lleva estereotipos: el `DDC` sí. La base de datos única va al final del `DDS` y es la clase `<<database>>` del `DDC`. El `DDS` declara los participantes en este orden: actores y sistemas externos, GUI, control, entidades y base de datos.
- **Sin estereotipos en el DDS.** Ni `<<entity>>` ni `<<sistema>>`. Un actor externo no lleva estereotipo: se reconoce porque va entre los actores, antes de la GUI, y nunca habla con la pantalla. El validador informa DD-ESTEREOTIPO.
- **Falta una entidad, no hay versión final.** El validador informa DD7 con línea, regla y motivo; solo se permite un borrador.
- **El usuario no instala nada.** Todo funciona con `python3`. No pidas Java, Graphviz, PlantUML ni imágenes.

## Flujo

1. **Lee el análisis y el modelo de dominio.** Necesitas su JSON (`docs/rup/fuentes/` o donde esté) y, si existen, los `.puml` de análisis ya generados. De `fuentes.dominio` salen las entidades del caso de uso. Si falta el JSON de análisis, usa `rup-diagrama-secuencias` primero.
2. **Prellena el diseño** desde el JSON de análisis, fuera de la carpeta de salida:
   ```bash
   python3 .claude/skills/rup-diagrama-secuencias-diseno/scripts/generar.py diseno.json --desde analisis.json
   ```
   Conserva las firmas Camel del análisis y deriva de la prosa firmas `camelCase` con `[PENDIENTE: argumentos]`. Con `--desde`, lee `fuentes.dominio` del JSON de análisis y prellena `contenido.entidades` con las clases del modelo: conserva solo las que el caso de uso manipula. No escribe los `.puml` de análisis ni el modelo.
3. **Completa lo derivado.** Revisa cada firma con las tres preguntas de `references/reglas-escritura.md`: qué hacía el mensaje del análisis, si sus argumentos ya existían y si llega a la clase que tiene los datos. Pregunta al usuario los argumentos `[PENDIENTE]` y guarda cada respuesta en el registro.
4. **Declara los métodos** en `contenido.clases`: por cada participante que no sea actor, los métodos que recibe y, si el usuario los dio, sus atributos con tipo. Las entidades del modelo van en `contenido.entidades` con sus atributos; el `DDC` las pinta como `<<entity>>` y la base como `<<database>>`. El cruce DD4 bloquea la versión final si una llamada recibida no está declarada, y DD7 si falta una entidad.
5. **Revisión manual.** Anota en el registro lo que cambiaste en el paso 3.
6. **Revisa** desde la raíz del repositorio:
   ```bash
   python3 .claude/skills/rup-diagrama-secuencias-diseno/scripts/generar.py diseno.json --solo-lint
   ```
7. **Texto:** Las etiquetas de los mensajes son firmas o prosa técnica: no pasan por `humanizer`.
8. **Genera:**
   ```bash
   python3 .claude/skills/rup-diagrama-secuencias-diseno/scripts/generar.py diseno.json
   ```
   Queda en `docs/diagramas-secuencia/`: `DDS <Caso de uso>.puml` (todo el caso, con separadores `== Subflujo ==`) y `DDS <Caso de uso> - <Subflujo>.puml` por subflujo; y en `docs/diagrama-clases/`: `DDC <Caso de uso>.puml`. Con `--salida CARPETA` van a otra carpeta; el generador no crea carpetas por caso de uso. Con `matricula` en el JSON, los archivos se llaman `123456-DDS Prestar libros.puml` y `123456-DDC Prestar libros.puml`, como pide la práctica.
9. **Informa** de los avisos que queden (métodos sin llamadas, DD5), de los bloqueos DD4 y DD7 y de lo que no se pudo comprobar.

Si aún hay pendientes, genera un borrador y dilo con claridad:

```bash
python3 .claude/skills/rup-diagrama-secuencias-diseno/scripts/generar.py diseno.json --borrador
```

## Imágenes

Igual que en `rup-diagrama-secuencias`: cada `.puml` tiene su imagen con el mismo nombre y se renderiza con `plantuml -tpng -pipe < "X.puml" > "X.png"`. No uses `plantuml -tpng archivo.puml`, porque el identificador de `@startuml` (`DDS01_...`) cambiaría el nombre.

## Revisar un `.puml` existente

Informa cada problema con su línea y no modifica el archivo:

```bash
python3 .claude/skills/_rup-comun/validar_puml.py "docs/ruta/DDS X.puml" "docs/ruta/DDC X.puml"
```

El validador detecta el tipo por el título (`DDS`, `DDC`) y, si le das los dos archivos de un caso de uso, cruza las llamadas del `DDS` con los métodos del `DDC` (DD4 y DD5) y las entidades del `DDS` con las clases `<<entity>>` del `DDC` (DD7).

## Opciones

| Opción | Efecto |
|---|---|
| `--desde ANALISIS.json` | Prellena el JSON de diseño desde el de análisis; no genera `.puml` |
| `--salida CARPETA` | Escribe en otra carpeta |
| `--borrador` | Admite pendientes y falta de registro; no es una versión final |
| `--sobrescribir` | Reemplaza los archivos existentes, que por defecto se protegen |
| `--registro RUTA` | Usa otro registro de preguntas y respuestas |
| `--solo-lint` | Revisa sin crear ningún archivo |

El validador comprueba reglas y estructura, pero no dibuja el diagrama. Un archivo válido aquí podría necesitar ajustes en PlantUML.
