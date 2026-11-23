# Negative prompt del Documento de Visión

Qué no escribir. Los ejemplos incorrectos son formas que aparecen en los documentos del proyecto o en la plantila; no se copian al documento nuevo.

| No escribas | Escribe |
|---|---|
| `X | Contratos`, `O | Pagos de rentas/recibos` | La capacidad como frase: "Consultar los contratos con filtros por fecha." |
| `[La introducción del documento Visión proporciona ...]` | El propósito real del documento, en una frase |
| `[Proporcione una declaración que resuma ...]` | La declaración con los hechos del proyecto |
| `<Nombre del Proyecto>`, `Versión <1.0>`, `<dd/mmm/yy>` | El nombre, la versión y la fecha confirmados |
| "debe de ser responsiva" | "debe ser responsiva" |
| "La plataforma debe ser fácil e intuitiva" | "La plataforma debe adaptarse a dispositivos móviles y escritorio" |
| "cabe destacar que el sistema centraliza la información" | "El sistema centraliza la información de inmuebles y contratos." |
| "en la medida de lo posible", "cuando sea necesario", "etc." | La condición, la lista completa o `[PENDIENTE: qué falta]` |
| "no solo administra contratos, sino también pagos" | "Administra contratos y pagos." |
| "La Encargada aprobará la cita" si el usuario dice otra cosa | La respuesta del usuario, guardada en `preguntas-respuestas.md` |
| "350 arrendatarios" en un sitio y "40 arrendatarios" en otro | Pregunta al usuario y usa una sola cifra confirmada |
| Texto en inglés: "Overview", "Scope", "Assumptions" | "Visión general", "Alcance", "Suposiciones" |

## Protegido

No cambies al humanizar: nombres de actores y casos de uso, cifras, fechas, identificadores, etiquetas de tabla, verbos normativos y marcadores `[PENDIENTE: ...]`.

## Plantila

No dejes texto entre corchetes de la plantila. No dejes campos `<...>`. No dejes líneas con `X |` u `O |`. Si una sección no tiene fuente, escribe `[PENDIENTE: qué falta]`, que sí es texto permitido.
