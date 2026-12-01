---
titulo: Secuencias de análisis
subtitulo: la realización sin decidir tecnología
resumen: Muestra cómo los objetos del dominio se intercambian mensajes para realizar un caso de uso completo, con todos sus flujos.
papel: "Diagrama de referencia rup-diagrama-secuencias/assets/referencia.puml y reglas de redacción de rup-diagrama-secuencias/references/, usados como ejemplo de forma para la realización de análisis."
ejemplo:
  titulo: "DS Consultar recibos — realización de análisis"
  archivo: /ejemplos-sgpm/ds-consultar-recibos.puml
  origen: ../SGPM/docs/diagramas-secuencia/DS Consultar recibos.puml
  diagrama: /ejemplos-sgpm/ds-consultar-recibos.puml
  porQue:
    - "El diagrama mantiene límite, control y base de datos con nombres del dominio —Pantalla Recibos, Control Recibos, BD Recibos— en lugar de clases técnicas, porque todavía estamos en análisis."
    - "Se dibujaron dos ramas alt: la consulta como Arrendatario y la consulta como Administrador. Dentro de la primera hay un alt anidado 'Sin recibos / Hay recibos'; así se conservan los flujos alternos del UCS en lugar de perderlos en una línea recta."
    - "Los mensajes obtienen recibos y consultar recibo usan el mismo vocabulario del UCS, lo que permite revisar el diagrama contra el caso de uso sin traducir términos."
fuentes: []
diagramas: []
adjuntos:
  - archivo: /adjuntos/referencia-secuencias.puml
    nombre: Diagrama de secuencias de referencia
    origen: rup-diagrama-secuencias/assets/referencia.puml
    fuente: Reglas de la skill rup-diagrama-secuencias, basadas en el material RUP del proyecto SGI
    aviso: Los nombres del diagrama son de ejemplo; no se trasladan al SGI sin fuente.
---

## Metodología

1. Parte del caso de uso y del modelo de dominio validados; cada línea de vida del análisis debe aparecer en alguno de los dos.
2. Coloca un límite para el actor, un objeto de control para la coordinación y los objetos de entidad que guardan la información.
3. Recorre el flujo básico mensaje por mensaje y después incorpora cada flujo alterno como un fragmento con su condición.
4. Mantén el vocabulario del caso de uso: el nombre del mensaje debe entenderse sin conocer lenguajes de programación.
5. Revisa que el diagrama de clases resultante use las mismas entidades y que ningún mensaje introduzca un dato nuevo sin fuente.

## Cómo queda el resultado

La realización de análisis de "Consultar recibos" muestra al actor frente a un límite, un control que coordina la consulta y la base de datos Recibos que devuelve los datos. La entidad Recibo aparece en la realización de diseño, no en esta. El flujo básico termina con la presentación de los recibos; el flujo alterno de "no existen recibos" se representa en un fragmento con su condición y su desenlace.

El diagrama de clases de análisis se obtiene de los mensajes: cada entidad que participa pasa a ser una clase con las operaciones que recibió. El resultado se considera cerrado solo cuando el caso de uso y el modelo de dominio siguen siendo coherentes con él.

## Lo que no debes hacer

No hablaría de Java, de SQL ni de buffers en el análisis. Esas decisiones pertenecen al diseño; si las adelanto, el diagrama deja de explicar el negocio y empieza a explicar una implementación.

No metería todos los flujos en una sola línea recta. Un flujo alterno sin fragmento se pierde entre los mensajes y luego nadie recuerda que existía. Yo separo cada alterno con su condición.

No introduciría una entidad nueva porque el mensaje "suena bien". Si la entidad no está en el modelo de dominio, vuelvo al caso de uso y pregunto de dónde sale.

## Lo que te recomiendo escribir

Te recomiendo nombrar los mensajes con el mismo lenguaje del caso de uso. Yo escribiría "solicitar recibos del usuario", no un nombre de método de programación. El análisis lo lee alguien que no programa.

Para los fragmentos yo usaría la condición tal cual aparece en el flujo alterno: "no existen recibos". Así el diagrama y el documento se revisan el uno contra el otro sin traducción.

Al terminar, te recomiendo leer el diagrama de clases en voz alta con los mensajes delante. Yo compruebo que cada entidad recibió al menos un mensaje y que cada mensaje tiene una entidad que lo atiende; si algo sobra, lo marco pendiente en lugar de borrarlo sin explicación.
