# Negative prompt: realización de casos de uso

Carga este archivo antes de escribir. **Error** = el script no genera. **Bloquea** = impide la versión final. **Manual** = lo revisas tú.

```text
NO inventes mensajes ni flujos: salen de la especificación del caso de uso.
NO dejes fuera ningún flujo alterno: cada uno es una rama de un alt, opt o loop.
NO metas un subflujo del UCS como rama de un alt del flujo básico: cada subflujo va en su diagrama y el básico lo llama con `ref`.
NO uses participant, collections ni queue.
NO dibujes la base de datos con entity: usa database "BD X" as BD.
NO supongas el nombre de la base de datos: pregúntalo una vez y regístralo en `## Bases de datos`.
NO pongas más de una base de datos: el sistema usa una, al final del diagrama.
NO uses nombres genéricos como BaseDeDatos, BD o Database.
NO conectes la pantalla con la base de datos: pasa por el control.
NO conectes un actor con un control, una entidad o una base.
NO conectes dos actores: lo que ocurre entre personas queda fuera del diagrama.
NO pongas lógica de negocio en la pantalla.
NO escribas SQL, nombres de tablas ni rutas de API en los mensajes.
NO uses una entidad que no esté en el modelo de dominio.
NO olvides el diagrama de clases de la realización.
NO empieces un diagrama con un mensaje que no envíe el actor.
NO escribas firmas en los mensajes con un actor: Registrar inmueble, no registrarInmueble().
NO escribas frases de la pantalla al control: obtenerInmuebles(), no Obtener inmuebles.
NO escribas firmas a la base: consultar inmuebles, no consultarInmuebles().
NO respondas con firmas: lista de inmuebles u OK, no registrar().
NO devuelvas una respuesta a un objeto que no hizo la llamada.
NO escribas a mano las operaciones del DC: salen de los mensajes.
```

| Prohibición | Control | Regla |
|---|---|---|
| `participant`, `collections` o `queue` | Error | S3 |
| Pantalla o control mal nombrados | Error | S9 |
| Participantes fuera de la jerarquía (actores, GUI, control, entidades, BD) | Error | S2 |
| Comunicación no permitida | Error | S6, S7, S8, Bases de datos |
| Participante sin declarar | Error | Contrato |
| Rama sin condición o fragmento inválido | Error | Fragmentos |
| Flujo o actor que no existe en el UCS | Bloquea | P7 p. 14 |
| Flujo alterno sin rama | Bloquea | P7-COBERTURA |
| Entidad que no existe en el dominio | Bloquea | S3 |
| Lógica de negocio en la pantalla | Manual | S4 |
| SQL, tablas o API en mensajes | Manual | S3 |
| Primer mensaje que no sale del actor | Error | M1 |
| Mensaje con actor que no es prosa ni texto entre comillas | Error | M2, M6 |
| Llamada entre objetos que no es firma | Error | M3, M4 |
| Respuesta con firma o vacía | Error | M5 |
| Mensaje a la base que no es prosa en minúsculas | Error | M14 |
| Respuesta a quien no llamó | Error | M7 |
| Respuesta sin llamada pendiente | Aviso | M7 |
| Respuesta obvia, argumento no disponible o mensaje mal asignado | Manual | M8, M10, M13 |
| Base de datos con nombre genérico, con `guarda` o más de una base | Error | P7-BD-UNICA |
| Base de datos que no va al final | Error | P7-BD-ULTIMA |
| `ref` a un subflujo que no existe | Error | Subflujos |
| Subflujo del UCS como rama `alt` del flujo básico | Manual | S1 |
| Nombre de base que no sale del registro | Bloquea | Bases de datos |
| Nombre de base supuesto sin preguntar | Manual | Bases de datos |

Las reglas M están en `reglas-escritura.md`.

Los mensajes son firmas de la pantalla al control y prosa con los actores, con la base y en las respuestas. No pasan por `humanizer`.
