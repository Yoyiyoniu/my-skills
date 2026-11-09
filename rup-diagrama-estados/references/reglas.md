# Reglas: diagrama de estados

Fuente: práctica "Diagrama de estados" de Requerimientos y Diseño de Software, UABC (P9). **Literal** = lo dice la práctica. **Adaptada** = traducción a PlantUML de este proyecto.

| ID | Regla | Fuente |
|---|---|---|
| E1 | No se usan para todas las clases: solo para las que transitan por varios estados. | P9 p. 1, literal |
| E2 | Un diagrama muestra la secuencia de estados de un objeto durante su ciclo de vida. | P9 p. 2, literal |
| E3 | Un estado es un punto de la vida del objeto en el que cumple una condición, actúa o espera. | P9 p. 2, literal |
| E4 | Hay un estado inicial y un estado final. | P9 p. 2, literal |
| E5 | Un evento ocurre en un momento y cambia los valores que describen al objeto. | P9 p. 2, literal |
| E6 | Se muestran los eventos que disparan las transiciones. | P9 p. 2, literal |
| E7 | Se muestran las acciones al entrar o salir de un estado. | P9 p. 2, literal |
| E8 | Una transición puede depender de una condición, como `creditos = total`. | P9 p. 2, ejemplo |
| E9 | Todo estado debe ser alcanzable desde el inicial. | Adaptada |

## Cómo identificar una clase con estados

Busca en los documentos clases con un atributo de estado o frases como "pasa a", "queda" o "cambia el estado". En SGI, por ejemplo, los UCS nombran los estados de la incidencia y del contrato.

Presenta la lista al usuario antes de escribir. Si una clase solo tiene un estado, no necesita diagrama.

## Notación

| Elemento | PlantUML |
|---|---|
| Estado | `state ConAdeudo` |
| Inicio | `[*] --> Activo : evento` |
| Final | `Devuelto --> [*]` |
| Transición | `A --> B : evento [condición] / acción` |
| Acción de entrada | `A : entry / acción` |
| Acción de salida | `A : exit / acción` |

## Contrato del JSON

`assets/ejemplo.json` es el modelo completo.

- `fuentes.dominio`: ruta al JSON del modelo de dominio. Úsalo si existe.
- `contenido.clase` y `contenido.descripcion`.
- `contenido.estados`: `{ "nombre", "entrada", "salida" }`. El nombre va en forma Pascal, según `reglas-escritura.md`.
- `contenido.inicial`, `contenido.evento_inicial` (opcional) y `contenido.finales`.
- `contenido.transiciones`: `{ "de", "a", "evento", "condicion", "accion" }`. `evento` es obligatorio entre dos estados y es un sustantivo; `accion` empieza por un infinitivo.
