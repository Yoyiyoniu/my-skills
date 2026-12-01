---
titulo: Diagrama de estados
subtitulo: el ciclo de vida de lo que cambia
resumen: Describe los estados de una clase, los eventos que los cambian y las condiciones que permiten el cambio.
papel: "Reglas de redacción de rup-diagrama-estados/references/ y ejemplo de entrada de la skill rup-diagrama-estados, usados como ejemplo de forma para estados, eventos y transiciones."
ejemplo:
  titulo: "DE Contrato — estados del contrato de renta"
  archivo: /ejemplos-sgpm/de-contrato.puml
  origen: ../SGPM/docs/diagramas-estados/DE Contrato.puml
  diagrama: /ejemplos-sgpm/de-contrato.puml
  porQue:
    - "El contrato solo pasa de ListoParaFirmar a Vigente con la condición 'firma de todas las partes'; la regla de negocio se dibuja en la transición, no se deja implícita en el texto."
    - "La cancelación tiene su propio destino cuando faltan firmas, y ambos caminos terminan en un estado final. Así el diagrama no deja un contrato atrapado en un estado sin salida."
    - "Se eligió Contrato para este diagrama porque es una de las clases que realmente cambia durante su vida; dibujar estados de cada clase habría llenado el modelo de círculos sin información."
fuentes: []
diagramas: []
adjuntos: []
---

## Metodología

1. Elige las clases del modelo de dominio que realmente cambian durante su vida; el resto no necesita este diagrama.
2. Enumera los estados estables y distingue el estado inicial del final.
3. Nombra los eventos que provocan cada transición y las condiciones que deben cumplirse.
4. Añade las acciones que ocurren al entrar o salir de un estado solo si aparecen en un caso de uso.
5. Comprueba que no queden estados sin salida y que todo evento tenga un desenlace descrito.

## Cómo queda el resultado

Para una inscripción, el ejemplo terminado distingue Borrador, Confirmada y Cancelada. El evento "confirmar" lleva de Borrador a Confirmada cuando el pago está registrado. El evento "cancelar" lleva de Borrador o de Confirmada a Cancelada, y la acción de salida deja constancia del motivo. El estado inicial es Borrador y Cancelada es un estado final.

Si una transición depende de una condición que no aparece en los casos de uso, la condición se deja marcada como pendiente. El diagrama terminado de Contrato se muestra y se descarga más abajo, con sus tres estados y la condición de firma en la transición.

## Lo que no debes hacer

No dibujaría un diagrama de estados para cada clase del modelo. La mayoría no cambia de estado; hacerlo llena el documento de círculos vacíos que nadie va a leer.

No dejaría un estado sin salida a menos que sea final. Si "En revisión" no tiene evento para salir, el objeto se queda atrapado y el caso de uso nunca termina.

No escribiría una condición que nadie dijo. "Si el pago está aprobado" suena razonable, pero si ningún caso de uso menciona la aprobación, yo la marco pendiente en lugar de suponerla.

## Lo que te recomiendo escribir

Te recomiendo nombrar los estados con adjetivos o sustantivos que describan una situación real: Borrador, Confirmada, Cancelada. Yo evitaría nombres como "Estado 1" o "Procesando", que no dicen nada a quien lee.

Para cada transición yo escribiría una frase completa antes de dibujar la flecha: "El evento confirmar lleva de Borrador a Confirmada cuando el pago está registrado." Si la frase no se entiende, la flecha tampoco.

Cuando haya una acción al salir, te recomiendo escribirla con su efecto observable. Yo pondría: "Al salir de Confirmada se deja constancia del motivo de cancelación." No escribiría "se actualiza el estado", porque eso ya lo dice la flecha.
