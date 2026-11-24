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
| S1 | Un diagrama por caso de uso con todos sus flujos en fragmentos `alt`, `opt` o `loop`. La práctica pide uno por subflujo; manda la referencia. | R1; P7 p. 5 |
| S2 | El actor que inicia va primero, a la izquierda; los subordinados a la derecha. | P7 p. 2, literal |
| S3 | Entidad: objetos que guardan información. | P7 p. 3, literal |
| S4 | Límite: la interfaz con el mundo externo. Sabe qué mostrar, no de dónde sale el dato. | P7 pp. 3 y 7, literal |
| S5 | Control: la lógica del caso de uso. | P7 p. 4, literal |
| S6 | Solo el límite interactúa con el actor. | P7 p. 7, literal |
| S7 | El control o una entidad interactúan con un sistema externo. | R1 y diagrama de pago anterior; P7 p. 7 |
| S8 | El límite no llama a una entidad: pasa por el control. | P7 p. 6, deducida del ejemplo |
| S9 | El límite se nombra `Pantalla <Nombre>` y el control `Control <Nombre>`, con alias `UI` y `CTRL`. `GUI<Nombre>` también vale. | R1; P7 pp. 7 y 12 |
| S10 | Los mensajes van de arriba hacia abajo, en orden de tiempo. | P7 p. 4, literal |
| S11 | Las respuestas son opcionales y usan línea punteada. | P7 p. 4, literal |
| S12 | Un objeto puede enviarse un mensaje a sí mismo. | P7 p. 4, literal |
| S13 | La creación usa `<<create>>` y la destrucción `<<destroy>>`. | P7 p. 2, literal |
| S14 | Un solo diagrama de clases si las clases son las mismas en todos los flujos. | P7 p. 6, literal |
| S15 | La base de datos se dibuja con `database` (cilindro), alias `BD`. | R1 |

## Fragmentos

Un diagrama por caso de uso, como la referencia R1. El flujo básico va primero; cada flujo alterno es una rama de un fragmento en el paso donde empieza.

| Fragmento | Uso |
|---|---|
| `alt` | Opciones o resultados excluyentes: Registrar / Consultar / Modificar / Eliminar, o Datos inválidos / Datos válidos. |
| `opt` | Un paso que puede no ocurrir. Una sola rama. |
| `loop` | Un paso que se repite hasta un resultado, como reintentar un pago. Una sola rama. |

Cada rama lleva su condición, que se escribe como el nombre del flujo. Si representa un flujo alterno del UCS, se pone ese nombre exacto en `flujo`. La versión final se bloquea si un flujo alterno no aparece en ninguna rama (`P7-COBERTURA`).

## Bases de datos

Cada cosa tiene su propia base, con nombre propio, y se dibuja con el cilindro: `database "BD Inmuebles" as BD`.

| Regla | Control |
|---|---|
| Antes de escribir, se pregunta en qué base se guarda cada clase que el caso de uso guarda o consulta. | Manual |
| La base se declara con `"tipo": "basedatos"` y `"guarda": [clases del dominio]`. | Error |
| El nombre es específico y en forma Pascal en el JSON: `BDInmuebles`. Se muestra como `BD Inmuebles`. `BaseDeDatos`, `BD`, `DB` o `Database` no valen. | Error |
| Solo el control, o una entidad que la base guarda, le envía mensajes. La pantalla nunca. | Error |
| Una clase se guarda en una sola base. | Error |
| El nombre aparece en `## DS <Caso de uso>` o en `## Bases de datos` del registro. | Bloquea |
| Las clases de `guarda` existen en el modelo de dominio; la base no. | Cruce |

Ejemplo: `CTRL -> BD : insertar inmueble` y `BD --> CTRL : OK`.

## Comunicación permitida

| Desde | Hacia |
|---|---|
| Actor | Límite |
| Límite | Actor, control, otro límite |
| Control | Límite, control, entidad, base de datos, sistema externo |
| Entidad | Control, entidad, base de datos, sistema externo |
| Base de datos | Control, entidad |
| Sistema externo | Control, entidad |

## Contrato del JSON

`assets/ejemplo.json` es el modelo completo.

- `fuentes.caso_de_uso`: ruta al JSON del UCS, desde la raíz del repositorio. Úsalo si existe.
- `fuentes.dominio`: ruta al JSON del modelo de dominio. Úsalo si existe.
- `proyecto.siglas`: opcional. El título es `<siglas> - <Caso de uso>`.
- `contenido.caso_de_uso`: nombre del caso de uso.
- `contenido.numero`: opcional. `@startuml DS<NN>_<Caso_de_uso>`.
- `contenido.participantes`: `{ "nombre", "tipo", "objeto" }`, en orden de izquierda a derecha. `tipo` es `actor`, `boundary`, `control`, `entity`, `basedatos` o `externo`. Una `basedatos` lleva `guarda` con las clases del dominio que guarda. `objeto` es opcional y produce `objeto : Clase`.
- `contenido.subflujos`: `{ "nombre", "flujo", "mensajes" }`. Lo normal es uno solo, con `flujo: principal`, y genera `DS <Caso de uso>.puml`. Con varios se genera un archivo por subflujo.
- Fragmento, dentro de `mensajes`: `{ "fragmento": "alt"|"opt"|"loop", "ramas": [{ "condicion", "flujo", "mensajes" }] }`. Se anidan.
- Mensaje: `{ "de", "a", "texto", "tipo" }`. `tipo` es `llamada`, `respuesta`, `crear` o `destruir`, y por defecto `llamada`. `texto` sigue `reglas-escritura.md`: prosa con un actor, firma de la pantalla al control, prosa a la base y en las respuestas. En `crear` y `destruir` es solo la firma.
- `contenido.relaciones`: `{ "de", "a", "mult_de", "mult_a", "nombre" }`, para el diagrama de clases.

Cada diagrama muestra solo los participantes de sus mensajes. Los alias son `UI`, `CTRL` y `BD` cuando hay uno de su tipo; si no, el nombre sin espacios.
