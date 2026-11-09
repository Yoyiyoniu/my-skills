# Reglas: modelo de clases de dominio

Fuente: práctica "Modelo de clases de dominio" de Requerimientos y Diseño de Software, UABC (P6). **Literal** = lo dice la práctica. **Adaptada** = traducción a PlantUML de este proyecto.

## Identificar clases

| ID | Regla | Fuente |
|---|---|---|
| D1 | Los sustantivos de la descripción del problema son las clases candidatas. | P6 p. 2, literal |
| D2 | Prepara la lista inicial antes de pensar en relaciones o herencia. | P6 p. 2, literal |
| D3 | Cada clase debe tener sentido en el área de aplicación. | P6 p. 2, literal |
| D4 | Nombres no ambiguos, con formato consistente y en singular. | P6 p. 2, literal |
| D5 | Ante la duda, conserva la clase. | P6 p. 2, literal |
| D6 | Agrega las clases implícitas que no aparezcan en la descripción. | P6 p. 3, literal |

## Descartar clases

| ID | Se elimina | Fuente |
|---|---|---|
| D7 | La clase redundante: se guarda la más descriptiva. | P6 p. 2, literal |
| D8 | La clase irrelevante para el problema. | P6 p. 2, literal |
| D9 | La que debería ser un atributo. | P6 p. 2, literal |
| D10 | La que debería ser un rol. | P6 p. 2, literal |
| D11 | La que debería ser una operación. | P6 p. 2, literal |
| D12 | La de interfaz de usuario. | P6 p. 2, literal |
| D13 | La que representa todo un sistema. | P6 p. 3, literal |

Anota cada descarte y su motivo en el registro de preguntas y respuestas.

## Relaciones

| Tipo | Significado | `tipo` en el JSON | PlantUML | Fuente |
|---|---|---|---|---|
| Asociación | Posibles ligas entre objetos | `asociacion` | `A "1" -- "0..*" B` | P6 p. 3 |
| Agregación débil | "Es parte de"; las partes sobreviven al contenedor | `agregacion` | `A "0..*" o-- "0..4" B` | P6 p. 3 |
| Agregación fuerte | Las partes se destruyen con el contenedor | `composicion` | `A "1" *-- "1..*" B` | P6 p. 4 |
| Generalización | "Es un tipo de" | `generalizacion` | `Padre <|-- Hija` | P6 p. 4 |
| Dependencia | La práctica la nombra sin detallarla | `dependencia` | `A ..> B` | P6 p. 3 |

En una agregación, `de` es la clase que contiene a la otra (P6 p. 9).

## Multiplicidad

Hay que decidirla en los dos extremos de cada asociación (P6 p. 4).

| Instancias | Valor |
|---|---|
| Exactamente una | `1` |
| Cero o más | `0..*` |
| Uno o más | `1..*` |
| Cero o uno | `0..1` |
| Rango específico | `2..4` |
| Múltiples rangos | `1..3, 5` |

## Contrato del JSON

`assets/ejemplo.json` es el modelo completo.

- `proyecto.nombre`: va en el título `Clases dominio <Sistema>`.
- `matricula`: opcional. El archivo pasa a ser `Matrícula-Modelo clase dominio.puml`.
- `contenido.clases`: `{ "nombre", "descripcion", "atributos": [...], "operaciones": [...] }`. El nombre va en forma Pascal. Cada atributo es `nombre : Tipo` o `nombre : Tipo [min..max]` y cada operación `nombre(parametros)`, según `reglas-escritura.md`.
- `contenido.relaciones`: `{ "de", "a", "tipo", "mult_de", "mult_a", "nombre" }`. `nombre` es un verbo en forma Pascal y se omite en agregaciones y composiciones.

La descripción sale como comentario `'`: en la práctica es una propiedad de la clase y no se dibuja.
