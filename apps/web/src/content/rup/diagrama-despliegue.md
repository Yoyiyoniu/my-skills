---
titulo: Diagrama de despliegue
subtitulo: dónde corre cada pieza
resumen: Muestra los nodos de ejecución y los componentes que se despliegan en cada uno, junto con los protocolos que los comunican.
papel: "Práctica 11 de RDYS: Diagrama de despliegue (2026-2 Practica11 RDYS Diagrama despliegue.pdf), adjunta íntegramente en esta página."
ejemplo:
  titulo: "DD Sistema de Gestión de Inmuebles"
  archivo: /ejemplos-sgpm/dd-sgi.png
  origen: ../SGPM/docs/diagrama-despliegue/DD Sistema de Gestión de Inmuebles.png
  imagen: /ejemplos-sgpm/dd-sgi.png
  ancho: 2637
  alto: 996
  porQue:
    - "Los nodos son lugares de ejecución: un servidor de aplicaciones con la web, la móvil, la API y el servicio de notificaciones, y un servidor de bases de datos con las trece bases nombradas por el proyecto."
    - "Las bases están listadas una por una (BDInmuebles, BDUsuarios, BDContratos, BDRecibos...) porque cada nombre fue acordado en el registro de preguntas; inventar un nombre genérico habría roto la trazabilidad con el modelo de dominio."
    - "El fuente .puml lleva un comentario con el 99,50 % de disponibilidad y el modo degradado; el PNG renderizado no lo muestra. La cifra está en el registro de preguntas del proyecto y el PDF de la práctica se mantiene como adjunto íntegro."
fuentes: []
diagramas: []
adjuntos:
  - archivo: /ejemplos-sgpm/dd-sgi.puml
    nombre: Fuente del diagrama de despliegue del SGI
    origen: ../SGPM/docs/diagrama-despliegue/DD Sistema de Gestión de Inmuebles.puml
    fuente: Diagrama de despliegue del proyecto SGI
    aviso: Es el fuente del PNG mostrado; los nodos y bases son del proyecto SGI.
  - archivo: /adjuntos/practica11-diagrama-despliegue.pdf
    nombre: Práctica 11 — Diagrama de despliegue
    origen: 2026-2 Practica11 RDYS Diagrama despliegue.pdf
    fuente: Práctica 11 de RDYS, usada como ejemplo de forma para nodos y protocolos
    aviso: Los nombres y la configuración del PDF son de ejemplo; no son datos del proyecto SGI.
---

## Metodología

1. Identifica los nodos físicos o lógicos donde se ejecuta el sistema: cliente, servidor de aplicación y servidor de datos.
2. Coloca en cada nodo los componentes que realmente se despliegan allí, no los paquetes del modelo lógico.
3. Nombra los protocolos de comunicación entre nodos con el vocabulario de la infraestructura disponible.
4. Comprueba que cada componente desplegado corresponda a una clase o a un conjunto de clases del diseño.
5. Marca como pendiente cualquier nodo o protocolo que no aparezca en una fuente del proyecto.

## Cómo queda el resultado

La práctica 11 adjunta muestra un despliegue con un navegador en el nodo del cliente, la aplicación en el servidor y la base de datos en su propio nodo. La comunicación entre el cliente y la aplicación se nombra con el protocolo web acordado, y la comunicación entre la aplicación y la base de datos con el conector de acceso a datos.

El diagrama terminado del SGI se muestra y se descarga más abajo; el PDF de la práctica se mantiene como adjunto íntegro para contrastar el resultado.

## Lo que no debes hacer

No copiaría los paquetes del modelo lógico como si fueran nodos. Un paquete agrupa código; un nodo es un lugar donde algo se ejecuta. Si confundo los dos, el diagrama describe una carpeta y no una infraestructura.

No inventaría un protocolo porque "debe haber uno". Si la práctica o el proyecto no nombran cómo se comunican dos nodos, yo dejo la etiqueta pendiente.

No dibujaría un servidor por cada componente. Varios componentes pueden vivir en el mismo nodo; separarlos sin una razón documentada crea una infraestructura que nadie va a montar.

## Lo que te recomiendo escribir

Te recomiendo nombrar cada nodo con lo que realmente hace. Yo escribiría "Navegador del cliente", "Servidor de aplicación" y "Servidor de datos", no "Nodo 1", "Nodo 2" y "Nodo 3".

Para cada conexión yo añadiría una frase corta: "La aplicación consulta la base de datos mediante el conector acordado." Si aún no hay acuerdo, la frase termina en pendiente.

Al terminar, te recomiendo leer el diagrama como un recorrido: dónde empieza la petición, dónde se procesa y dónde se guarda. Si ese recorrido no se puede contar en voz alta, al diagrama le falta información.
