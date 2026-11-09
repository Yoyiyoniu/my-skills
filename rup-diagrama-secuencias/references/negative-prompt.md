# Negative prompt: realización de casos de uso

Carga este archivo antes de escribir. **Error** = el script no genera. **Bloquea** = impide la versión final. **Manual** = lo revisas tú.

```text
NO copies los diagramas de docs/diagramas-secuencia/: no siguen la práctica.
NO inventes mensajes ni flujos: salen de la especificación del caso de uso.
NO juntes subflujos en un diagrama con alt: haz un diagrama por subflujo.
NO uses database, participant, collections ni queue.
NO dibujes la base de datos con database: es la entidad BaseDeDatos, detrás de las entidades del dominio.
NO llames a un límite "Pantalla" ni a un control "Control X" con espacio.
NO conectes un actor con un control ni con una entidad.
NO conectes un límite con una entidad.
NO conectes un control con un sistema externo.
NO conectes dos actores: lo que ocurre entre personas queda fuera del diagrama.
NO pongas lógica de negocio en el límite.
NO escribas SQL, nombres de tablas ni rutas de API en los mensajes.
NO uses una entidad que no esté en el modelo de dominio.
NO olvides el diagrama de clases de la realización.
NO empieces un diagrama con un mensaje que no envíe el actor.
NO escribas firmas en los mensajes con un actor: Registrar inmueble, no registrarInmueble().
NO escribas frases entre objetos: registrarInmueble(datos), no Registrar el inmueble.
NO respondas con frases: inmueble, no inmueble registrado.
NO devuelvas una respuesta a un objeto que no hizo la llamada.
NO escribas a mano las operaciones del DC: salen de los mensajes.
```

| Prohibición | Control | Regla |
|---|---|---|
| `database` y otros estereotipos | Error | S3, S15 |
| Límite o control mal nombrado | Error | S9 |
| Actor que no va primero | Error | S2 |
| Comunicación no permitida | Error | S6, S7, S8 |
| Participante sin declarar | Error | Contrato |
| Flujo o actor que no existe en el UCS | Bloquea | P7 p. 14 |
| Entidad que no existe en el dominio | Bloquea | S3 |
| Subflujos juntos en un diagrama | Manual | S1 |
| Lógica de negocio en el límite | Manual | S4 |
| SQL, tablas o API en mensajes | Manual | S3 |
| Primer mensaje que no sale del actor | Error | M1 |
| Mensaje con actor que no es prosa | Error | M2, M6 |
| Mensaje entre objetos que no es firma | Error | M3, M4 |
| Respuesta que no es un nombre | Error | M5 |
| Respuesta a quien no llamó | Error | M7 |
| Respuesta sin llamada pendiente | Aviso | M7 |
| Respuesta obvia, argumento no disponible o mensaje mal asignado | Manual | M8, M10, M13 |

Las reglas M están en `reglas-escritura.md`.

Los mensajes son firmas entre objetos y prosa corta con los actores. No pasan por `humanizer`.
