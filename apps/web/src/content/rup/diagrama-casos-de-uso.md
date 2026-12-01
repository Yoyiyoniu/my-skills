---
titulo: Diagrama de casos de uso
subtitulo: los servicios vistos desde fuera
resumen: Muestra qué hace el sistema para cada actor, sin describir todavía cómo lo hace.
papel: "Material UABC de Ingeniería de Requisitos de Software, Unidad 1.5, diapositivas 3, 5 y 13, usado como ejemplo de forma para nombrar los servicios y los actores. Transcripción: _rup-comun/material-unidad-1-5.md."
ejemplo:
  titulo: "Modelo de casos de uso del SGI"
  archivo: /ejemplos-sgpm/caso-uso-sgi.puml
  origen: ../SGPM/docs/diagrama-casos-de-uso/Modelo de casos de uso SGI.puml
  diagrama: /ejemplos-sgpm/caso-uso-sgi.puml
  porQue:
    - "Los cinco actores salen de los UCS vigentes: Cliente potencial, Arrendatario, Encargada de contratos, Administrador y la Pasarela de pago como sistema externo. Ninguno se añadió por costumbre."
    - "Los doce casos de uso son los servicios que el SGI ofrece y están dentro de una frontera explícita; eso permite distinguir lo que hace el sistema de lo que hacen sus actores."
    - "Solo se dibuja un punto de extensión, en el paso 4 de Consultar catálogo de inmuebles con Solicitar cita, porque es el único declarado en los UCS. No se agregaron relaciones include/extend especulativas."
fuentes:
  - uabc-diapositivas-3-5-13
diagramas: []
adjuntos:
  - archivo: /adjuntos/material-unidad-1-5.md
    nombre: Material de la Unidad 1.5
    origen: _rup-comun/material-unidad-1-5.md
    fuente: UABC, diapositivas 3, 5 y 13
    aviso: Es un ejemplo de forma; no son datos del proyecto SGI.
---

## Metodología

1. Toma los requisitos funcionales ya acordados en el documento de visión; no inventes servicios nuevos.
2. Identifica cada actor externo y el papel que cumple frente al sistema.
3. Convierte cada servicio en un caso de uso con nombre verbo-en-infinitivo: autenticar, consultar, mantener.
4. Relaciona el caso de uso con el actor que lo inicia y con cualquier actor que participe.
5. Marca las relaciones de inclusión o extensión solo cuando el comportamiento compartido o condicional esté descrito en un caso de uso real.

## Cómo queda el resultado

Un caso de uso del material de la Unidad 1.5 se nombra "Autenticar usuario" y lo inicia cualquier usuario del Sistema de Inscripción. Otro, "Mantener información del docente", lo inicia el oficial de registro y reúne tres operaciones: agregar, modificar y borrar docente. Cada uno se convierte después en una especificación con flujo básico y flujos alternos.

El modelo terminado del SGI se muestra y se descarga más abajo: sus cinco actores y doce casos de uso son los que aparecen en los UCS vigentes del proyecto.

## Lo que no debes hacer

No dibujaría un caso de uso por cada pantalla. Una pantalla es una forma de interactuar; un caso de uso es un servicio que el actor reconoce como suyo. Si solo tengo pantallas, todavía no entendí el negocio.

No escribiría nombres como "Gestionar datos" ni "Procesar información". Son contenedores vacíos que caben en cualquier sistema. Yo descarto un nombre si no puedo terminar la frase con un objeto concreto: mantener información del docente, consultar recibos, autenticar usuario.

Tampoco pondría un actor llamado "Sistema" dentro del sistema. El actor es quien está fuera y llama; el sistema es lo que responde. Si el presunto actor no tiene nombre propio en una fuente, lo dejo pendiente.

## Lo que te recomiendo escribir

Te recomiendo nombrar el servicio con un verbo en infinitivo y un objeto directo. Yo escribiría: "Mantener información del docente", nunca "Admin docentes" ni "Pantalla de docentes".

Al lado de cada caso de uso yo añadiría una línea que cualquiera pueda leer sin conocer el modelo: "El oficial de registro da de alta, modifica y da de baja docentes." Esa línea aclara qué hace el oficial de registro.

Cuando dos servicios compartan un comportamiento, te recomiendo escribirlo primero en un caso de uso y después marcar la relación. Yo no dibujaría una flecha de inclusión "porque sí": la flecha solo aparece cuando el otro caso de uso existe y está descrito.
