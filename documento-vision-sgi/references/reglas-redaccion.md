# Reglas de redacción del Documento de Visión

Estas reglas se apoyan en `../_rup-comun/reglas-comunes.md`. No inventan fuentes nuevas: cuando una regla no tiene fuente propia, remiten a las comunes.

| ID | Se escribe así | Fuente |
|---|---|---|
| V1 | Un mismo concepto se nombra siempre igual: un término, una forma. | C2 de las reglas comunes |
| V2 | Obligación con `deber` o `deberá` + infinitivo, sin "de". | C3 de las reglas comunes, RAE |
| V3 | Un dato desconocido se marca como `[PENDIENTE: qué falta]`. No se rellena. | C4 de las reglas comunes |
| V4 | Toda referencia se puede seguir: título, nombre o dirección exactos. | C5 de las reglas comunes |
| V5 | La tabla de casos de uso usa los nombres exactos de los casos de uso del proyecto, y cada actor debe ser el que declara su caso de uso. | Catálogo de UCS de `docs/rup/` |
| V6 | Las cifras y los hechos salen del documento vigente o de una respuesta del usuario. Una contradicción se pregunta. | Regla "Nada se inventa" de la skill |
| V7 | La redacción final pasa por `humanizer`; no se cambian nombres, cifras, fechas ni marcadores `[PENDIENTE: ...]`. | `../_rup-comun/redaccion-humanizada.md` |

## Forma de cada sección

- **Introducción:** di el propósito del documento y lo que cubre el sistema. Sin frases de relleno.
- **Posicionamiento:** rellena las tablas con frases cortas. No repitas las etiquetas de la plantila ("El problema de", "Para").
- **Partes interesadas y usuarios:** una fila por interesado y por usuario. "Representaciones" y "Responsabilidades" describen hechos, no adjetivos.
- **Visión general:** separa lo que el sistema es de lo que se supone o de lo que depende de un proveedor externo.
- **Características:** describe capacidades observables. No escribas diseño ni pantallas. El diagrama sin imagen queda como `[PENDIENTE: insertar el diagrama de casos de uso]`.
- **Restricciones y requerimientos no funcionales:** un requisito por entrada, con un criterio verificable o `[PENDIENTE: ...]`.
- **Requisitos de documentación:** enumera los documentos que acompañan al producto.

## Lint

El generador bloquea la versión final si aparece:

- `debe de` u otra forma de obligación con "de" (C3).
- `etc.`, `y/o`, `entre otros`, `según corresponda`.
- `en la medida de lo posible`, `cuando sea necesario`, `de ser posible`.
- Relleno de IA: `cabe destacar`, `es importante señalar`, `en resumen`, `en conclusión`, `sin duda`, `juega un papel`.
- Contraste `no solo ... sino` y raya `—` como conector.
- Notas de trabajo con la forma `X | ...` u `O | ...`.
- Texto guía de la plantila: párrafos entre corchetes propios de la plantila.
- Etiquetas en inglés o marcadores `<...>` sin sustituir.

Un aviso no bloquea: pide revisar el texto. Un bloqueo impide generar el documento.
