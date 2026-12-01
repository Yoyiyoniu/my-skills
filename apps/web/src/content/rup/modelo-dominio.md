---
titulo: Modelo de dominio
subtitulo: los conceptos del problema y sus relaciones
resumen: Retrata las clases del problema, sus atributos esenciales y las multiplicidades que las conectan, antes de hablar de tecnología.
papel: "Material UABC de Ingeniería de Requisitos de Software, Unidad 1.5, diapositivas 4, 6, 9 y 10, usado como ejemplo de forma para las entidades y sus atributos. Transcripción: _rup-comun/material-unidad-1-5.md."
ejemplo:
  titulo: "Modelo de clases de dominio del SGI"
  archivo: /ejemplos-sgpm/modelo-dominio.puml
  origen: ../SGPM/docs/diagrama-clases/Modelo clase dominio.puml
  diagrama: /ejemplos-sgpm/modelo-dominio.puml
  porQue:
    - "Las clases son conceptos del negocio (Usuario, Contrato, Renta, Pago, Propiedad) con operaciones como firmar, mantener o enviar recordatorio; no hay pantallas ni controladores en este modelo."
    - "Cada atributo se tomó de una fuente del proyecto: por ejemplo, Contrato conserva idArrendamiento, archivoPdf, estado y fechaFirma porque el UCS de firma los necesita."
    - "El Glosario pide usar Inmueble en lugar de Propiedad para evitar duplicidad, pero el modelo terminado del SGI conserva Propiedad como clase. La diferencia queda visible para revisarla antes de reutilizar el ejemplo."
fuentes: []
diagramas: []
adjuntos: []
---

## Metodología

1. Extrae los sustantivos del enunciado del problema y de los casos de uso ya validados.
2. Conserva solo los conceptos que el sistema debe recordar; descarta los que son solo palabras de la narración.
3. Asigna a cada clase los atributos que aparecen en una fuente, sin añadir campos por costumbre.
4. Define las relaciones y las multiplicidades con preguntas concretas: cuántos cursos puede tener un docente y cuántos docentes puede tener un curso.
5. Contrasta el modelo con los flujos de los casos de uso: si un mensaje necesita un dato que no existe en el modelo, vuelve al paso uno.

## Cómo queda el resultado

Tomando como ejemplo el material de la Unidad 1.5, el modelo queda formado por Docente, Curso y Asignación. Docente conserva nombre, apellido, fecha de nacimiento, categoría y departamento; Curso conserva su identificador y su nombre. Una Asignación vincula un docente con un curso.

La multiplicidad se escribe con la lectura completa: un docente puede tener muchas asignaciones, una asignación corresponde a un solo docente, un curso puede tener muchas asignaciones y una asignación pertenece a un solo curso. Los atributos que no aparecen en la fuente se dejan pendientes en lugar de completarse con valores inventados.

El modelo terminado del SGI se muestra y se descarga más abajo, con las clases y relaciones que el proyecto acordó en sus propias fuentes.

## Lo que no debes hacer

No añadiría atributos "por si sirven después". Un campo sin fuente es una decisión disfrazada de detalle técnico. Si nadie dijo cuál es el tipo de contrato, yo no lo invento.

No escribiría una multiplicidad sin leerla en voz alta. Escribir "1..*" y pensar otra cosa es el error más común aquí. Yo la leo como una frase: un docente tiene una o muchas asignaciones.

Tampoco llamaría clase a una pantalla ni a un formulario. La pantalla cambia; el concepto del negocio permanece. Si solo tengo nombres de pantallas, vuelvo al enunciado del problema.

## Lo que te recomiendo escribir

Te recomiendo escribir cada relación como una frase completa antes de convertirla en multiplicidad. Yo escribiría: "Una asignación vincula exactamente un docente con exactamente un curso." Después sí, la notación.

Para los atributos yo usaría solo los que aparecen en una fuente y dejaría el resto con una frase explícita: "Pendiente de confirmar si un docente puede tener más de una categoría." Ese texto deja el dato abierto a una respuesta.

Cuando un mensaje de un caso de uso necesite un dato que no está en el modelo, te recomiendo volver al caso de uso antes de añadir la clase. Yo no parcho el modelo para que el mensaje encaje; reviso cuál de los dos está mal contado.
