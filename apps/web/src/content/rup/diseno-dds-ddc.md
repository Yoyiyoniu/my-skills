---
titulo: Secuencias y clases de diseño
subtitulo: el análisis llevado a una solución
resumen: Convierte la realización de análisis en secuencias con firmas concretas, entidades y base de datos, sin perder la trazabilidad con el análisis.
papel: "Diagramas de referencia rup-diagrama-secuencias-diseno/assets/referencia-DDS.puml y referencia-DDC.puml, junto con las reglas de rup-diagrama-secuencias-diseno/references/, usados como ejemplo de forma para la realización de diseño."
ejemplo:
  titulo: "DDS Consultar recibos — realización de diseño"
  archivo: /ejemplos-sgpm/dds-consultar-recibos.puml
  origen: ../SGPM/docs/Diagramas de diseño de secuencias y clases/DDS/DDS Consultar recibos.puml
  diagrama: /ejemplos-sgpm/dds-consultar-recibos.puml
  porQue:
    - "El DDS conserva los dos alt del análisis y añade una línea de vida Recibo como entidad; la entidad no es nueva: sale del modelo de dominio y de los campos que el UCS pide mostrar."
    - "El control llama a la entidad y a la base de datos con mensajes que ya existían en el análisis (obtenerRecibos, obtenerRecibo), de modo que la trazabilidad se puede comprobar mensaje por mensaje."
    - "En el DDC los atributos del Recibo aparecen tipados —Dinero, Fecha, Texto— y la multiplicidad Control Recibos 1 a 0..* Recibo explica que una consulta puede devolver ninguno o varios recibos, tal como el flujo alterno 'Sin recibos' anticipaba."
fuentes: []
diagramas: []
adjuntos:
  - archivo: /ejemplos-sgpm/dds-consultar-recibos.puml
    nombre: DDS Consultar recibos del SGI
    origen: ../SGPM/docs/Diagramas de diseño de secuencias y clases/DDS/DDS Consultar recibos.puml
    fuente: Realización de diseño del proyecto SGI, a partir del DS de análisis
    aviso: Los nombres y mensajes son del proyecto SGI; se muestran como ejemplo de forma.
  - archivo: /ejemplos-sgpm/ddc-consultar-recibos.puml
    nombre: DDC Consultar recibos del SGI
    origen: ../SGPM/docs/Diagramas de diseño de secuencias y clases/DDC/DDC Consultar recibos.puml
    fuente: Diagrama de clases de diseño del proyecto SGI
    aviso: Los tipos y visibilidades son del proyecto SGI; se muestran como ejemplo de forma.
---

## Metodología

1. Parte de la realización de análisis y del modelo de dominio; las entidades del diseño salen de ahí, no de la imaginación.
2. Sustituye el control genérico por un control con nombre y firma concretos.
3. Representa las entidades como líneas de vida estereotipadas y la persistencia como una base de datos.
4. Conserva los fragmentos del análisis, incluidos los flujos alternos, y añade las operaciones de lectura y escritura necesarias.
5. Derive el diagrama de clases de diseño de los mensajes enviados, con sus tipos y visibilidades.

## Cómo queda el resultado

En el ejemplo terminado, el control de Consultar recibos pasa a tener una firma con el identificador del usuario. La entidad Recibo aparece como línea de vida estereotipada y la base de datos recibe las operaciones de consulta. El fragmento del flujo sin resultados se mantiene con su condición original.

El diagrama de clases resultante recoge Recibo con sus atributos y la operación de consulta, y al control con la operación que antes era solo un mensaje de análisis. Cada elemento nuevo se comprueba contra el análisis: si no aparece allí, se documenta como una decisión de diseño o se deja pendiente.

## Lo que no debes hacer

No inventaría entidades porque el diseño "queda más completo". Si una entidad no estaba en el análisis, tengo que poder explicar qué decisión de diseño la introduce; si no puedo, la dejo fuera.

No borraría los fragmentos del análisis al pasar a diseño. El flujo alterno sigue existiendo y quitarlo convierte un caso de uso con excepciones en un cuento de éxito garantizado.

No escribiría firmas con tipos inventados. Si el análisis no dice qué tipo devuelve una operación, te recomiendo dejar la decisión explícita como pendiente en vez de rellenarla con un tipo cualquiera.

## Lo que te recomiendo escribir

Te recomiendo mantener el nombre del control ligado al caso de uso. Yo escribiría el mensaje de análisis como una petición legible y solo después le daría una firma concreta; el orden importa porque así se puede comparar con el análisis.

Para la base de datos yo escribiría las operaciones con el mismo vocabulario del dominio: consultar recibo, guardar recibo. Evito nombres de tabla o de sentencia en este nivel.

Al cerrar, te recomiendo una frase de trazabilidad por diagrama: "Esta operación viene del mensaje X del análisis de Consultar recibos." Es la forma más barata de demostrar que el diseño no se separó del análisis.
