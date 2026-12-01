---
titulo: Especificación de Caso de Uso
subtitulo: los flujos que se pueden seguir paso a paso
resumen: Convierte cada caso de uso en una secuencia de pasos verificable, con precondiciones, postcondiciones y desenlaces explícitos.
papel: "Material UABC de Ingeniería de Requisitos de Software, Unidad 1.5, diapositiva 8 (Autenticar usuario) y diapositivas 9 y 10 (Mantener información del docente). Transcripción: _rup-comun/material-unidad-1-5.md."
ejemplo:
  titulo: "UCS Consultar recibos — flujo de eventos"
  archivo: /ejemplos-sgpm/ucs-consultar-recibos.docx
  origen: ../SGPM/docs/UCS Consultar recibos.docx
  imagen: /ejemplos-sgpm/anotada-ucs.png
  porQue:
    - "El flujo básico se numeró del 1 al 5 con un evento disparador claro —el Arrendatario accede a la consulta— y termina con 'El caso de uso finaliza', para que se pueda seguir paso a paso sin interpretar."
    - "Los dos flujos alternos se separaron por su condición: 'Sin recibos' y 'Consulta como Administrador'. Cada uno dice en qué paso del básico comienza y cuál es su desenlace, evitando mezclar excepciones con la secuencia normal."
    - "Los datos que se consultan —monto pagado, fecha de pago y nombres de quien paga y recibe— son los campos que aparecen después en el diagrama DDC como atributos tipados del Recibo; no se inventaron en el diseño."
fuentes:
  - uabc-diapositiva-8
  - uabc-diapositivas-9-10
diagramas: []
adjuntos:
  - archivo: /ejemplos-sgpm/ucs-administrar-inmuebles.docx
    nombre: UCS Administrar inmuebles del SGI
    origen: ../SGPM/docs/UCS Administrar inmuebles.docx
    fuente: Especificación de caso de uso del proyecto SGI
    aviso: Es un ejemplo terminado del SGI; no se traslada a otro sistema sin fuente.
  - archivo: /adjuntos/plantilla-ucs.docx
    nombre: Plantilla de Especificación de Caso de Uso
    origen: rup-caso-de-uso/assets/plantilla.docx
    fuente: Plantilla de la skill rup-caso-de-uso, derivada del material UABC de la Unidad 1.5
    aviso: Documento en blanco; los nombres del ejemplo no son datos del proyecto SGI.
  - archivo: /adjuntos/material-unidad-1-5.md
    nombre: Material de la Unidad 1.5
    origen: _rup-comun/material-unidad-1-5.md
    fuente: UABC, diapositivas 8, 9 y 10
    aviso: Es un ejemplo de forma; no son datos del proyecto SGI.
---

## Metodología

1. Escribe la descripción con el actor que inicia el caso de uso y el objetivo que persigue.
2. Redacta el flujo básico en pasos numerados, empezando por el evento que lo dispara.
3. Para cada excepción, define un flujo alterno con su desenlace: reintentar, cancelar o terminar.
4. Separa los subflujos de una operación compuesta, como agregar, modificar y borrar, para que cada uno se pueda revisar por separado.
5. Cierra con requerimientos especiales, precondiciones, postcondiciones y extensiones. La postcondición cubre tanto el éxito como el caso en que el sistema queda sin cambios.

## Cómo queda el resultado

El ejemplo "Autenticar usuario" termina así: si el caso de uso fue satisfactorio, el actor está dentro del sistema; si no, el estado del sistema continúa sin cambios. Su flujo alterno de nombre y contraseña inválidos permite reiniciar el flujo básico o cancelar la autenticación.

El ejemplo "Mantener información del docente" organiza el flujo básico en tres subflujos. Al agregar, el sistema pide nombre, apellido, fecha de nacimiento, número de seguro social, categoría y departamento; genera un número consecutivo y único, y lo muestra. Al modificar, recupera la información y aplica los cambios elegidos. Al borrar, confirma la operación antes de eliminar el registro.

Los nombres, campos y cifras de estos ejemplos son de forma: se usan para mostrar la estructura, no como datos del proyecto SGI.

## Lo que no debes hacer

No escribiría "el sistema valida los datos". No dice qué datos, contra qué regla ni qué ocurre si fallan. Yo siempre puedo señalar el dato concreto: nombre y contraseña.

No dejaría un flujo alterno a medias. "Si hay error se muestra un mensaje" deja al lector preguntándose si el actor vuelve a intentar, cancela o se queda atrapado.

No mezclaría los requerimientos especiales dentro del flujo básico. Si una restricción aparece en medio de los pasos, se pierde cuando alguien quiere revisar solo la secuencia. Yo la saco a su apartado.

## Lo que te recomiendo escribir

Te recomiendo escribir el flujo alterno con el desenlace en la misma frase. Yo lo escribiría así: "Si el nombre y la contraseña son inválidos, el sistema muestra un mensaje de error; el actor puede reiniciar el flujo básico o cancelar la autenticación."

Para las operaciones compuestas yo separaría los subflujos y los nombraría por la operación: agregar docente, modificar docente, borrar docente. Cada subflujo se revisa por separado.

La postcondición te recomiendo escribirla con los dos resultados. Yo cerraría con: "Si el caso de uso fue satisfactorio, el actor está dentro del sistema; si no, el sistema continúa sin cambios." Esa última frase evita suponer que una falla dejó la puerta abierta.
