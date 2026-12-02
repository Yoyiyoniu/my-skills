# Reglas: realización de casos de uso de diseño

Fuente: práctica «Diagrama de secuencias de diseño» (P8), 2026-2 de Requerimientos y Diseño de Software, UABC (`/home/yoyoz/Downloads/2026-2Practica8 RDYS Diagrama secuencias diseño.pdf`). **Literal** = lo dice la práctica. **Deducida** = sale de su ejemplo (Sistema Universitario Escolar). **Adaptada** = traducción a PlantUML y a Java de este proyecto.

## Qué cambia del análisis al diseño

La práctica 8 parte del diagrama de secuencias de análisis y lo convierte en el de diseño (P8 pp. 3-4):

| Análisis | Diseño |
|---|---|
| Entiende el problema | Entiende la solución |
| Mensajes en lenguaje natural | Mensajes con la sintaxis del lenguaje de programación |
| Clases con estereotipos, sin operaciones | Clases con métodos, visibilidad, atributos y tipos |
| La forma manda la referencia de la profesora (R1) | El lenguaje manda: Java, como la práctica 8 |

Fragmentos, ramas y flujos no cambian. Los participantes del análisis se conservan y se amplían con una línea de vida por cada entidad del modelo de dominio que el caso de uso manipule: la regla D6 de participantes idénticos queda sustituida para la realización de diseño.

## Reglas

| ID | Regla | Fuente |
|---|---|---|
| D1 | Una clase de diseño se especifica con la sintaxis del lenguaje de programación: operaciones, parámetros, atributos y tipos. Aquí el lenguaje es Java. | P8 p. 3, literal |
| D2 | Por cada clase, sus métodos son los que corresponden a la invocación que recibe mediante los mensajes de las secuencias de diseño. | P8 p. 8, literal |
| D3 | La visibilidad de los atributos y de las operaciones se especifica: `+` público, `-` privado. | P8 pp. 3 y 9, literal |
| D4 | Los parámetros y los atributos llevan multiplicidad: `1`, `0..1`, `0..*`, `1..*`, `n` o `min..max`. | P8 pp. 10-11, literal |
| D5 | Cada línea de vida del diseño corresponde a la clase de la realización: los lifelines del `DDS` son las clases del `DDC`. | P8 p. 12, literal |
| D6 | Los fragmentos `alt`/`opt`/`loop`, las ramas y los flujos son los del análisis; los participantes se amplían con entidades del dominio (D6 de participantes idénticos queda sustituida aquí). | P8 pp. 7-8 y 12, adaptada |
| D11 | Cada entidad del dominio que el caso de uso manipula se declara como `entity` en el `DDS`, sin estereotipo, y como clase `<<entity>>` en el `DDC`, con atributos y relaciones del modelo. La base de datos única va al final del `DDS` y es la clase `<<database>>` del `DDC`. | P8 p. 12, adaptada; decisión del usuario |
| D12 | Los mensajes del control a una entidad son firmas Java dentro del mismo fragmento y rama; la entidad responde en prosa con línea punteada. | P8 p. 8, deducida |
| DD7 | Si una entidad del modelo no aparece como línea de vida y clase en el diseño, el validador informa línea, regla y motivo y solo se permite un borrador. | Adaptada de DD4 |
| D7 | Los mensajes con un actor siguen en prosa: el actor no es código. | Deducida: el diseño renombra mensajes entre clases |
| D8 | Java: métodos y atributos en `camelCase`, sin guion bajo; los tipos solo cuando el usuario los da; sin ellos, `[PENDIENTE: tipo de X]`. | P8 p. 282, literal Java |
| D9 | Los tipos son clases de Java (`String`, `Integer`, `Float`) o del dominio (`Prestamo`, `Libro`). No se escribe notación de corchetes de C. | P8 p. 3, adaptada |
| D13 | El `DDS` no lleva estereotipos (`<<entity>>`, `<<sistema>>`); el `DDC` sí. Un actor externo se reconoce porque va después del control y nunca habla con la pantalla. | Decisión del usuario; DD-ESTEREOTIPO |
| D14 | Los subflujos son los del análisis: el `DDS` del caso lleva todo, con separadores `== Subflujo ==`, y cada subflujo tiene además su `DDS`. | Decisión del usuario |
| D10 | Los mensajes a la base de datos también son firmas Java en el diseño: la base es un objeto más que el control invoca. Cambia respecto al análisis (prosa, M14). | P8 p. 8, deducida: se renombran todos los mensajes entre clases |

## Lo que la práctica exige entregar

- El diagrama de secuencia de diseño y el de clases de diseño de cada caso de uso (P8 p. 15).
- Formato de nombre: `Matrícula-DDS <Caso de uso>` y `Matrícula-DDC <Caso de uso>` (P8 p. 15). Aquí: `DDS <Caso de uso>.puml` y `DDC <Caso de uso>.puml`, que con `matricula` en el JSON se convierten en `123456-DDS Prestar libros.puml`.

## Contrato del JSON

`assets/ejemplo.json` es el modelo completo. Es el mismo contrato del análisis (`rup-diagrama-secuencias`) con dos diferencias:

- **Mensaje entre objetos:** en `llamada`, `crear` y `destruir` la etiqueta va en `firma`, no en `texto`: `"firma": "registrarPrestamo(usuario, libros)"`. Con un actor y en las respuestas se usa `texto` en prosa, igual que en el análisis.
- **`contenido.clases`:** por cada clase participante que no sea actor:
  - `"metodos"`: `{ "firma", "visibilidad" }`. `firma` es la firma Java completa, como la del mensaje; `visibilidad` es `+` (por defecto), `-` o `#`.
  - `"atributos"`: opcional. `{ "nombre", "tipo", "multiplicidad" }`. `tipo` es obligatorio salvo que sea `[PENDIENTE: tipo de X]`; `multiplicidad` es opcional.
- `fuentes.caso_de_uso` y `fuentes.dominio`: igual que en el análisis, para los cruces.
- `matricula`: opcional. Cambia los nombres de archivo a `Matrícula-DDS/DDC`.
- `contenido.participantes` y `ref`: igual que en el análisis, con el mismo orden S2: actores y sistemas externos, GUI, control, entidades y base de datos. La base es única, va al final y no lleva `guarda`.

El `DDC` muestra cada clase como `class "Nombre del participante" as Id <<estereotipo>>`, con sus métodos y atributos dentro, y las mismas `relaciones` que el análisis.
