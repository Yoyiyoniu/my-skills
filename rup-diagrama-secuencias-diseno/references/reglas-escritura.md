# Reglas de escritura: realización de casos de uso de diseño

Cómo se escribe cada elemento del diseño. Las reglas del análisis están en `../../_rup-comun/reglas-diagramas.md` (M y N); aquí solo cambia lo que la práctica 8 (P8) convierte a Java. La forma general sigue al análisis; si una regla choca con él, manda P8.

**Error** = el script no genera. **Aviso** = el script lo señala. **Bloquea** = impide la versión final. **Generador** = lo hace el script. **Manual** = lo revisas tú.

| ID | Elemento | Se escribe así | Ejemplo | Fuente | Control |
|---|---|---|---|---|---|
| DD1 | Firma entre objetos | Java: verbo en `camelCase`, sin `_`, argumentos entre paréntesis | `registrarPrestamo(usuario, libros)` | P8 p. 3 | Error |
| DD2 | Firma de un método | Igual que DD1, con visibilidad delante | `+ registrarPrestamo(usuario, libros)` | P8 p. 9 | Error |
| DD3 | Atributo | `nombre : Tipo [mult]`, nombre en `camelCase`, tipo en Pascal | `- titulo : String` | P8 pp. 3 y 10 | Error |
| DD4 | Llamada recibida sin método | Toda llamada recibida por una clase es un método suyo en el `DDC` | | P8 p. 8 | Error |
| DD5 | Método sin llamadas | Un método que ninguna secuencia de diseño invoca se señala | | P8 p. 8, deducida | Aviso |
| DD6 | Multiplicidad | Rango `min..max`, nunca `*` solo | `prestamos : Prestamo [0..*]` | P8 p. 10 | Error |
| DD7 | Entidad del modelo ausente | Toda entidad del dominio que el caso de uso manipula aparece como `entity` en el `DDS` (sin estereotipo) y como clase `<<entity>>` en el `DDC` | | P8 p. 12, adaptada | Bloquea |

Mantienen su forma del análisis: M1 (el primer mensaje lo envía el actor), M2 y M6 (prosa con un actor), M5 (respuesta entre objetos en prosa), M7 (la respuesta vuelve a quien hizo la llamada), M8 (respuesta obvia no se modela), M10 (no se usa un argumento antes de existir), M13 (cada mensaje llega a quien tiene los datos) y la matriz de comunicación P7.

## Cómo se aplican

- **Entre objetos** (DD1): la etiqueta del mensaje es una firma Java. Cambia la forma, no el orden: el mismo mensaje del análisis con la misma posición en su fragmento. «obtenerPrestamos()» del análisis se deja `obtenerPrestamos()`; «consultar préstamos» a la base se escribe `consultarPrestamos()` (M14 del análisis cambia: en el diseño la base también recibe firmas).
- **Con un actor** (M2, M6): prosa corta con mayúscula o texto entre comillas: `Confirmar préstamo`. Nunca una firma.
- **Respuestas** (M5): prosa sin paréntesis: `lista de préstamos`, `OK`, `usuario vigente`.
- **Métodos del `DDC`** (DD2 y DD4): el generador los toma de `contenido.clases`; el cruce bloquea la versión final si una llamada recibida no está declarada (DD4) y avisa si un método no recibe llamadas (DD5).
- **Atributos** (DD3): `- titulo : String`. El tipo va en Pascal: clases de Java (`String`, `Integer`, `Float`) o del dominio (`Prestamo`, `Libro`). Sin tipo, `[PENDIENTE: tipo de X]`.
- **Entidades del dominio** (D11, D12, DD7): las clases del modelo que el caso de uso manipula se declaran como `entity` en el `DDS` y como `<<entity>>` en el `DDC`, con sus atributos y relaciones. El control les envía firmas Java dentro del mismo fragmento y rama; la base de datos única va al final del `DDS`, sin estereotipo, y es la clase `<<database>>` del `DDC`. Falta una entidad y el validador bloquea la versión final con DD7.
- **Pendientes:** cualquier `[PENDIENTE: ...]` en firmas, tipos o argumentos impide la versión final; solo se genera un borrador con `--borrador`.

## Revisión manual

Antes de generar, revisa en cada subflujo (las tres preguntas del análisis, adaptadas):

1. ¿La firma Java dice lo que el mensaje del análisis hacía, sin inventar argumentos (M8, M10)?
2. ¿Cada argumento ya estaba disponible cuando se usa (M10)?
3. ¿Cada mensaje llega a la clase que tiene los datos, y esa clase declara el método (DD4, M13)?

Anota en `## DDS <Caso de uso>` del registro lo que cambiaste por esta revisión.
