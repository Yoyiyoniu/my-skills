# Negative prompt: realización de casos de uso de diseño

Carga este archivo antes de escribir. **Error** = el script no genera. **Bloquea** = impide la versión final. **Manual** = lo revisas tú.

```text
NO inventes métodos, firmas, argumentos ni tipos: salen del análisis, del caso de uso o de una respuesta del usuario.
NO quites participantes, fragmentos ni ramas del análisis: el diseño conserva sus lifelines y flujos y añade una línea de vida por cada entidad del dominio que el caso de uso manipula.
NO dejes fuera ningún mensaje del análisis: cada uno aparece en el diseño, en el mismo lugar de su fragmento.
NO escribas firmas en los mensajes con un actor: Confirmar préstamo, no confirmarPrestamo().
NO escribas prosa en las llamadas entre objetos: consultarPrestamos(), no consultar préstamos. En el diseño la base de datos también recibe firmas.
NO escribas firmas en las respuestas: lista de préstamos u OK, no obtenerPrestamos().
NO uses snake_case ni guion bajo en las firmas del diseño: obtenerPrestamos(), no obtener_prestamos().
NO uses notación de corchetes de C: String, Integer; no String[].
NO pongas un método en el DDC que ninguna secuencia de diseño invoque sin avisar.
NO pongas un atributo sin tipo: `- titulo : String` o `[PENDIENTE: tipo de titulo]`.
NO uses `*` solo en una multiplicidad: 0..*, 1..*, 0..1.
NO modifiques los archivos DS y DC de análisis: el diseño se escribe aparte y parte de ellos.
NO uses participant, collections ni queue, ni conectes lo que la matriz del análisis prohíbe.
NO borres los fragmentos alt, opt ni loop: la cobertura de flujos es la misma.
NO pongas estereotipos en el DDS: ni `<<entity>>` ni `<<sistema>>`. El DDC sí los lleva.
NO pongas más de una base de datos: el sistema usa una, al final del DDS.
NO dejes fuera del DDS ni del DDC una entidad del dominio que el caso de uso manipula: el validador lo bloquea con DD7.
NO supongas datos del caso de uso: lee el UCS y su modelo de dominio, y pregunta lo que falte.
NO pidas instalar nada: Java, Graphviz, PlantUML ni imágenes. Todo con python3.
```

| Prohibición | Control | Regla |
|---|---|---|
| Firmas, métodos o tipos inventados | Bloquea | P8 p. 8, «nada se inventa» |
| Participantes, fragmentos o ramas del análisis cambiados | Manual | D6 |
| Entidad del dominio ausente en el DDS o el DDC | Bloquea | DD7 |
| Estereotipo en el DDS | Error | D13 |
| Más de una base de datos | Error | P7-BD-UNICA |
| Base de datos que no va al final | Error | P7-BD-ULTIMA |
| Participantes fuera de la jerarquía (actores y sistemas externos, GUI, control, entidades, BD) | Error | P7-ORDEN |
| Mensaje del análisis que falta en el diseño | Error | D6 |
| Firma con un actor | Error | M2, M6 |
| Prosa entre objetos o a la base | Error | DD1 |
| Firma en una respuesta | Error | M5 |
| snake_case o `_` en las firmas del diseño | Error | DD1 |
| Notación de corchetes de C | Error | D9 |
| Método sin llamadas | Aviso | DD5 |
| Llamada recibida sin método | Error | DD4 |
| Atributo sin tipo | Error | DD3 |
| Multiplicidad `*` sola | Error | DD6 |
| Archivos de análisis modificados | Manual | D6 |
| Comunicación o participantes fuera del análisis | Error | P7 |
| Fragmento perdido | Error | D6 |
| Datos supuestos del UCS o del dominio | Bloquea | P7 p. 14 |
| Pedir instalar algo | Error | rup-diagramas |

Las reglas DD están en `reglas-escritura.md`; las M y N del análisis, en `../../_rup-comun/reglas-diagramas.md`.

Los mensajes del diseño son firmas Java entre objetos y prosa con los actores y en las respuestas. No pasan por `humanizer`.
