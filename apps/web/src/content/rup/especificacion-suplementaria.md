---
titulo: Especificación suplementaria
subtitulo: requisitos no funcionales con criterios verificables
resumen: Documenta calidad, rendimiento, seguridad y restricciones usando la clasificación FURPS y criterios que se puedan comprobar.
papel: "Material UABC de Ingeniería de Requisitos de Software, Unidad 1.5, diapositivas 3, 5 y 13 (cadena de trazabilidad y clasificación FURPS). Plantilla: rup-especificacion-suplementaria/assets/plantilla.docx."
ejemplo:
  titulo: "Especificación Suplementaria SGI — descripción general"
  archivo: /ejemplos-sgpm/suplementaria-sgi.docx
  origen: ../SGPM/docs/Especificaciones Suplementarias SGI.docx
  imagen: /ejemplos-sgpm/anotada-suplementaria.png
  ancho: 1200
  alto: 456
  porQue:
    - "La sección 1.5 anuncia los trece apartados del documento y explica que la cuarta cubre confiabilidad, la quinta rendimiento y la sexta soporte; el lector sabe dónde buscar antes de leer cien páginas."
    - "El documento nombra sus fuentes dentro del propio texto: Documento de Visión v2.2, modelo de casos de uso, entrevista de seguimiento, glosario y la ley de protección de datos. Ningún requisito aparece sin una fuente identificable."
    - "Objetivo y alcance se separan: el objetivo dice que los atributos de calidad son transversales y complementan los casos de uso, y el alcance enumera acceso, conectividad, pago, firma, almacenamiento e interfaz. Esa separación evita mezclar metas con límites."
fuentes:
  - uabc-diapositivas-3-5-13
diagramas: []
adjuntos:
  - archivo: /adjuntos/plantilla-especificacion-suplementaria.docx
    nombre: Plantilla de Especificación Suplementaria
    origen: rup-especificacion-suplementaria/assets/plantilla.docx
    fuente: Plantilla de la skill rup-especificacion-suplementaria, basada en la clasificación FURPS del material UABC de la Unidad 1.5
    aviso: La plantilla está en blanco; las cifras del ejemplo son de forma y no son datos del proyecto SGI.
---

## Metodología

1. Toma las características del documento de visión y conviértelas en atributos de calidad.
2. Clasifica cada atributo con FURPS: funcionalidad, usabilidad, confiabilidad, rendimiento y soporte.
3. Escribe el requisito con un criterio verificable: una cifra, un tiempo, un estándar o una condición observable.
4. Traza cada requisito hasta la necesidad que lo origina, el actor que lo experimenta y el caso de prueba que lo comprueba.
5. Deja pendiente toda cifra que no venga de una fuente o de una respuesta del usuario.

## Cómo queda el resultado

El ejemplo terminado usa atributos concretos dentro de cada categoría. En confiabilidad aparecen disponibilidad, tiempo medio entre fallas y tiempo medio de reparación. En rendimiento aparecen el tiempo de respuesta promedio y máximo, la capacidad y el consumo de recursos. En usabilidad aparecen el tiempo de capacitación y el estándar de interfaz. En soporte aparecen las convenciones de código y las librerías permitidas.

La trazabilidad del ejemplo sigue la cadena necesidad, característica, requisito, actor y caso de prueba. Así, una queja por datos inexactos produce una característica de captura ágil, un requisito de precisión verificable y un caso de prueba que comprueba el dato almacenado. Las cifras del ejemplo son de forma y no son datos del proyecto SGI.

## Lo que no debes hacer

No escribiría "el sistema debe ser confiable" y lo daría por terminado. Sin una medida o una condición observable, nadie puede decir si se cumplió. Yo necesito poder responder sí o no.

No pondría una cifra porque suena razonable. Un "99,9 % de disponibilidad" que nadie acordó es un dato inventado con apariencia de requisito. Si no viene de una fuente, lo dejo pendiente.

No mezclaría la clasificación con la trazabilidad en el mismo párrafo. Son dos revisiones distintas: primero qué tipo de calidad es, y después de dónde viene y quién la comprueba.

## Lo que te recomiendo escribir

Te recomiendo escribir cada requisito con su criterio en la misma frase. Yo lo escribiría así: "El tiempo de respuesta máximo de la consulta de recibos se mide en el caso de prueba de consulta y debe registrarse." Si aún no hay cifra acordada, termino con: "Pendiente de confirmar el tiempo máximo."

Para la trazabilidad yo usaría una línea por requisito: "Necesidad de datos confiables → característica de captura ágil → requisito de precisión → oficial de registro → caso de prueba de alta de docente." Esa línea se puede revisar de un vistazo.

Al cerrar, te recomiendo leer cada requisito en voz alta y preguntar quién lo comprueba. Si no aparece un actor y un caso de prueba, yo no lo daría por cerrado.
