---
titulo: Glosario
subtitulo: una definición por término, en orden alfabético
resumen: Fija el significado de los términos del dominio para que documentos y modelos usen siempre la misma palabra.
papel: "IEEE Std 610.12-1990 e ISO/IEC/IEEE 29148:2018, citadas en el material UABC de la Unidad 1.5 (diapositiva 2) para definir requisito de software. Plantilla: rup-glosario/assets/plantilla.odt."
ejemplo:
  titulo: "Glosario SGI — trazabilidad y estereotipos UML"
  archivo: /ejemplos-sgpm/glosario-sgi.docx
  origen: ../SGPM/docs/Glosario SGI.docx
  imagen: /ejemplos-sgpm/anotada-glosario.png
  ancho: 1200
  alto: 442
  porQue:
    - "La entrada 'Trazabilidad' define la capacidad de relacionar una necesidad con el caso de uso, la especificación, la interfaz y los modelos UML; por eso el glosario es la pieza que permite verificar que ningún diagrama se salió de la fuente."
    - "El glosario resuelve la duplicidad conceptual: Propiedad se conserva como término histórico, pero para clases, casos de uso y diagramas pide usar Inmueble. El modelo de dominio del SGI todavía llama Propiedad a la clase; aquí se muestran ambos para que la diferencia se pueda revisar."
    - "Los estereotipos entity, boundary, control y service se definen aquí una sola vez y luego se reutilizan en los diagramas de secuencias y clases; así un mismo símbolo significa lo mismo en todo el proyecto."
fuentes:
  - ieee-610
  - iso-29148
diagramas: []
adjuntos:
  - archivo: /adjuntos/plantilla-glosario.odt
    nombre: Plantilla del Glosario
    origen: rup-glosario/assets/plantilla.odt
    fuente: Plantilla de la skill rup-glosario, con definiciones respaldadas por IEEE Std 610.12-1990 e ISO/IEC/IEEE 29148:2018
    aviso: La plantilla está en blanco; las definiciones de ejemplo no son datos del proyecto SGI.
---

## Metodología

1. Extrae los candidatos del enunciado del problema: el problema, los afectados, los resultados y las características.
2. Añade los términos que aparecen en los casos de uso y en el modelo de dominio con el mismo nombre.
3. Escribe una definición breve por término, sin repetir la palabra que se define y sin usar ejemplos como definición.
4. Ordena alfabéticamente en español y agrupa por categoría cuando el proyecto lo requiera.
5. Marca como pendiente todo término cuya definición no aparezca en una fuente o en una respuesta del usuario.

## Cómo queda el resultado

El ejemplo terminado define "requisito de software" con dos fuentes verificables: es una condición o capacidad que necesita un usuario para resolver un problema o lograr un objetivo, y es la declaración que traduce una necesidad, sus restricciones y sus condiciones asociadas.

Otros términos del ejemplo, ordenados alfabéticamente, son asignación, curso, docente, oficial de registro y planta docente. Cada uno recibe una definición propia y una categoría. Los nombres del ejemplo son de forma y no deben incorporarse al SGI sin una fuente que los respalde.

## Lo que no debes hacer

No definiría un término con el propio término. "Docente es alguien que docencia" no aporta nada; yo busco una frase que lo distinga de otros papeles.

No usaría un ejemplo como definición. "Recibo es como el de la luz" depende de que el lector conozca otro recibo; la definición debe bastarse sola.

No añadiría términos porque suenan técnicos. Si el enunciado del problema y los casos de uso no lo mencionan, no entra al glosario sin una fuente.

## Lo que te recomiendo escribir

Te recomiendo definir con la categoría primero y el rasgo distintivo después. Yo escribiría: "Oficial de registro: usuario responsable de mantener la información del docente en el sistema." La definición dice quién es y qué hace.

Para los términos con más de una fuente, te recomiendo citarlas en la misma definición. Yo dejaría: "Requisito de software: condición o capacidad necesaria para resolver un problema, y declaración que traduce una necesidad con sus restricciones. Fuentes: IEEE Std 610.12-1990 e ISO/IEC/IEEE 29148:2018."

Cuando no haya definición disponible, yo escribiría: "Pendiente de definir con el usuario: categoría." Una definición improvisada suele quedarse sin corregir.
