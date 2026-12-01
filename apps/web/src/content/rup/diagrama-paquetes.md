---
titulo: Diagrama de paquetes
subtitulo: servicios, dependencias y límites
resumen: Agrupa los elementos del sistema por servicio y hace explícitas las dependencias entre esos grupos.
papel: "Reglas de redacción de rup-diagrama-paquetes/references/ y ejemplo de entrada de la skill rup-diagrama-paquetes, usados como ejemplo de forma para la agrupación por servicio y las dependencias."
ejemplo:
  titulo: "DP Sistema de Gestión de Inmuebles"
  archivo: /ejemplos-sgpm/dp-sgi.puml
  origen: ../SGPM/docs/diagrama-paquetes/DP Sistema de Gestión de Inmuebles.puml
  diagrama: /ejemplos-sgpm/dp-sgi.puml
  porQue:
    - "Los paquetes se nombran por servicios del negocio —Usuarios, Inmuebles, Contratos— y las clases se listan en notas adjuntas; así se pueden reorganizar los elementos sin inventar dependencias entre paquetes."
    - "En el fuente hay un comentario que dice que ControlInmuebles también lee BDContratos y que esa dependencia quedó sin dibujar y pendiente de revisar. El comentario no aparece al renderizar: hay que abrir el archivo para verlo."
    - "Las notas separan lo que se expone (+) de lo que queda oculto (-), como PantallaUsuarios o ControlUsuarios, para que el límite de cada servicio sea visible sin una maraña de flechas."
fuentes: []
diagramas: []
adjuntos: []
---

## Metodología

1. Toma la lista de servicios del documento de visión como candidatos a paquetes.
2. Coloca cada clase del modelo de dominio en el paquete del servicio que la usa; una clase no pertenece a dos paquetes sin una razón documentada.
3. Dibuja una dependencia solo cuando un paquete necesita elementos de otro para cumplir su servicio.
4. Clasifica cada dependencia como de acceso o de importación según los elementos que quedan visibles.
5. Busca ciclos y, si aparecen, vuelve a revisar los límites de los paquetes antes de aceptarlos.

## Cómo queda el resultado

El ejemplo terminado agrupa el sistema en servicios de Inscripción, Consulta y Seguridad. El paquete de Inscripción contiene las clases Docente, Curso y Asignación; el de Consulta contiene Recibo; el de Seguridad contiene Usuario y Rol. Consulta importa del paquete de Inscripción porque necesita los datos del docente para emitir el recibo. Inscripción accede a Seguridad para validar al oficial de registro, y Seguridad no depende de los otros dos.

Esa última comprobación es la que cierra el diagrama: si Seguridad necesitara una clase de Consulta, aparecería un ciclo y el límite entre servicios tendría que revisarse. El diagrama terminado del SGI se muestra y se descarga más abajo. La dependencia pendiente está como comentario en el fuente, no en la imagen renderizada.

## Lo que no debes hacer

No agruparía por capas técnicas tipo "interfaz", "lógica" y "datos" sin preguntar primero qué servicios tiene el negocio. Esa agrupación describe la arquitectura, no los servicios, y suele terminar en paquetes que nadie reconoce.

No dibujaría una dependencia porque dos paquetes "se parecen". Si no puedo decir qué elemento concreto necesita el otro, la flecha no tiene contenido.

No aceptaría un ciclo con la esperanza de que después se arregle. Un ciclo entre paquetes es una señal de que el límite está mal puesto; yo lo reviso antes de seguir.

## Lo que te recomiendo escribir

Te recomiendo nombrar los paquetes con servicios que el negocio reconozca. Yo escribiría Inscripción, Consulta y Seguridad, no "Módulo 1", "Módulo 2" y "Utilidades".

Para cada flecha yo añadiría una explicación corta: "Consulta importa de Inscripción porque necesita los datos del docente para emitir el recibo." Con esa frase se puede revisar el límite después.

Cuando haya un ciclo, te recomiendo escribir la contradicción antes de mover clases. Yo lo dejaría como: "Pendiente de revisar el límite entre Seguridad y Consulta; Seguridad necesita una clase de Consulta." Ese texto registra lo que se decidió y lo que sigue abierto.
