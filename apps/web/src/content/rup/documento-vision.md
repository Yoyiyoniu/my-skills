---
titulo: Documento de Visión
subtitulo: el acuerdo que ordena todo lo demás
resumen: Define el problema, quién lo sufre y qué cambios justifican el proyecto antes de modelar ningún caso de uso.
papel: "Material UABC de Ingeniería de Requisitos de Software, Unidad 1.5, diapositivas 4 y 6; cadena de trazabilidad en diapositivas 3, 5 y 13. Transcripción: _rup-comun/material-unidad-1-5.md."
ejemplo:
  titulo: "Documento de Visión SGI v2.2 — objetivo y alcance"
  archivo: /ejemplos-sgpm/vision-sgi.docx
  origen: ../SGPM/docs/Documento de Visión SGI v2.2.docx
  imagen: /ejemplos-sgpm/anotada-vision.png
  ancho: 1200
  alto: 253
  porQue:
    - "El alcance se escribió como servicios observables —usuarios e inmuebles, consulta de inmuebles, citas, contratos, pagos e incidencias— y no como una solución tecnológica, para que cada caso de uso pudiera derivarse de él sin inventar nada."
    - "La versión 2.2, la fecha y el historial de revisiones viajan en la cabecera: cuando otro artefacto discrepa, este documento es la referencia que manda."
    - "Los usuarios se nombran por su papel (Administrador, Arrendatario, Encargada de contratos y Cliente potencial) porque esos mismos nombres aparecen después como actores del modelo de casos de uso."
fuentes:
  - uabc-diapositivas-4-6
  - uabc-diapositivas-3-5-13
diagramas: []
adjuntos:
  - archivo: /adjuntos/material-unidad-1-5.md
    nombre: Material de la Unidad 1.5
    origen: _rup-comun/material-unidad-1-5.md
    fuente: UABC, diapositivas 2 a 13
    aviso: Es un ejemplo de forma; no son datos del proyecto SGI.
  - archivo: /adjuntos/plantilla-documento-vision.docx
    nombre: Plantilla del Documento de Visión
    origen: documento-vision-sgi/assets/plantila.docx
    fuente: Plantilla del proyecto SGI, basada en el material UABC de la Unidad 1.5
    aviso: La plantilla está en blanco; complete solo con fuentes confirmadas.
---

## Qué responde

Este documento fija cuatro cosas antes de que exista cualquier modelo: qué problema se resuelve, a quién afecta, qué resultados produce y qué características debe tener la solución. Es el primer eslabón de la cadena de trazabilidad: necesidad, características, documento de visión, requisito, actor y caso de prueba.

## Metodología

1. Escribe el problema con las palabras de quienes lo viven, sin proponer todavía una solución.
2. Nombra a los afectados y separa los resultados observables de los beneficios esperados.
3. Formula las características como capacidades verificables, no como deseos generales.
4. Comprueba que cada característica pueda seguirse hasta un requisito y, más adelante, hasta un caso de prueba.
5. Confirma con el usuario los datos que no aparecen en las fuentes antes de dar el documento por cerrado.

## Cómo queda el resultado

El material de la Unidad 1.5 muestra este enunciado del problema:

- El problema: inexactitudes en los datos de los docentes.
- Afecta a: directivos y oficial de registro.
- Resultados: docentes no asignados a cursos.
- Beneficios: precisión en la asignación y mejora de los informes con datos correctos de la planta docente.
- Características: captura ágil y completa de la planta docente; acceso seguro con privilegios según el rol.

La cadena completa del ejemplo va de "inexactitudes en los datos de los docentes" a "captura ágil y completa de la planta docente", de ahí al documento de visión, y después al requisito, al actor y a los casos de prueba. Lo que no esté respaldado por una fuente o por una respuesta del usuario se deja marcado como pendiente.

## Lo que no debes hacer

Yo no escribiría frases como "el sistema debe ser rápido y fácil de usar". No dicen qué problema se resuelve y tampoco se pueden comprobar. Si la característica no se puede mirar y decir "sí cumple" o "no cumple", todavía no es una característica.

Tampoco copiaría el nombre del sistema de un documento si otro documento lo nombra de forma distinta. Ante esa contradicción yo pregunto y guardo la respuesta; elegir uno por mi cuenta es inventar un acuerdo que nadie firmó.

Evita convertir la visión en una solución técnica. "Usar SQL" no es una característica del negocio; es una decisión posterior. En la visión me quedo con lo que el negocio necesita. La implementación se decide después.

## Lo que te recomiendo escribir

Te recomiendo abrir con una frase que nombre el efecto. Yo escribiría: "Los directivos no pueden asignar docentes a cursos porque los datos de la planta no son confiables." El afectado puede discutir esa frase.

Después escribiría cada característica como una capacidad observable. Por ejemplo: "La captura de la planta docente permite registrar nombre, apellido, fecha de nacimiento, categoría y departamento en una sola operación." Y cerraría con la trazabilidad: "Esta característica se revisa en el requisito de captura y en su caso de prueba."

Cuando una cifra no venga de una fuente, te recomiendo dejarla escrita así: "Pendiente de confirmar el tiempo máximo de captura." Un número inventado no admite respuesta; este texto sí.
