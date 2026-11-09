# Reglas: realización de casos de uso

Fuente: práctica "Diagrama de secuencias" v1.1 de Requerimientos y Diseño de Software, UABC (P7). **Literal** = lo dice la práctica. **Deducida** = sale de un ejemplo. **Adaptada** = traducción a PlantUML de este proyecto.

## Pasos de la práctica

1. Identifica las clases de cada caso de uso por estereotipo: límite, control y entidad (P7 p. 5).
2. Describe su interacción en un diagrama de secuencia (P7 p. 5).
3. Elabora el diagrama de clases de la realización (P7 p. 6).

Los diagramas deben basarse en los flujos documentados en la especificación del caso de uso (P7 p. 14).

## Reglas

| ID | Regla | Fuente |
|---|---|---|
| S1 | Un diagrama de secuencia por subflujo: crear, eliminar, modificar. | P7 p. 5, literal |
| S2 | El actor que inicia va primero, a la izquierda; los subordinados a la derecha. | P7 p. 2, literal |
| S3 | Entidad: objetos que guardan información. | P7 p. 3, literal |
| S4 | Límite: la interfaz con el mundo externo. Sabe qué mostrar, no de dónde sale el dato. | P7 pp. 3 y 7, literal |
| S5 | Control: la lógica del caso de uso. | P7 p. 4, literal |
| S6 | Solo el límite interactúa con el actor. | P7 p. 7, literal |
| S7 | Solo la entidad interactúa con un sistema externo. | P7 p. 7, literal |
| S8 | El límite no llama a una entidad: pasa por el control. | P7 p. 6, deducida del ejemplo |
| S9 | El límite se nombra `GUI<Nombre>` y el control `Control<Nombre>`. | P7 pp. 7 y 12, deducida del ejemplo |
| S10 | Los mensajes van de arriba hacia abajo, en orden de tiempo. | P7 p. 4, literal |
| S11 | Las respuestas son opcionales y usan línea punteada. | P7 p. 4, literal |
| S12 | Un objeto puede enviarse un mensaje a sí mismo. | P7 p. 4, literal |
| S13 | La creación usa `<<create>>` y la destrucción `<<destroy>>`. | P7 p. 2, literal |
| S14 | Un solo diagrama de clases si las clases son las mismas en todos los flujos. | P7 p. 6, literal |
| S15 | `database` no es un estereotipo del modelo de análisis. | P7 p. 3, adaptada |

## Base de datos

La base de datos se dibuja como la entidad `BaseDeDatos`, detrás de las entidades del dominio: `Inmueble -> BaseDeDatos : guardar(inmueble)`. Es una indicación de la profesora del curso y no contradice S15, porque usa `entity` y no `database`. Es la única entidad que no se exige en el modelo de dominio, porque no es una clase del problema (P6, D13). El control no le habla directamente: pasa por la entidad que tiene los datos.

## Comunicación permitida

| Desde | Hacia |
|---|---|
| Actor | Límite |
| Límite | Actor, control, otro límite |
| Control | Límite, control, entidad |
| Entidad | Control, entidad, sistema externo |
| Sistema externo | Entidad |

## Contrato del JSON

`assets/ejemplo.json` es el modelo completo.

- `fuentes.caso_de_uso`: ruta al JSON del UCS, desde la raíz del repositorio. Úsalo si existe.
- `fuentes.dominio`: ruta al JSON del modelo de dominio. Úsalo si existe.
- `contenido.caso_de_uso`: nombre del caso de uso.
- `contenido.participantes`: `{ "nombre", "tipo", "objeto" }`, en orden de izquierda a derecha. `tipo` es `actor`, `boundary`, `control`, `entity` o `externo`. `objeto` es opcional y produce `objeto : Clase`.
- `contenido.subflujos`: `{ "nombre", "flujo", "mensajes" }`. `flujo` es `principal` o el nombre exacto de un flujo alterno del UCS.
- Mensaje: `{ "de", "a", "texto", "tipo" }`. `tipo` es `llamada`, `respuesta`, `crear` o `destruir`, y por defecto `llamada`. `texto` sigue `reglas-escritura.md`: prosa con un actor, firma entre objetos y nombre en las respuestas. En `crear` y `destruir` es solo la firma.
- `contenido.relaciones`: `{ "de", "a", "mult_de", "mult_a", "nombre" }`, para el diagrama de clases.

Cada diagrama muestra solo los participantes de sus mensajes.
