# Reglas de redacción: Caso de uso

Cómo se escribe cada sentencia. Los ID de fuente (F1, F2...) y su nivel de evidencia están en `../../_rup-comun/reglas-comunes.md`.

### Forma de cada sentencia

| ID | Se escribe así | Ejemplo | Fuente |
|---|---|---|---|
| U1 | **Nombre:** verbo en infinitivo + objeto, desde la perspectiva del actor que lo inicia. | Solicitar cita | F3 |
| U2 | **Inicio:** `Este caso de uso comienza cuando <actor> <acción>.` Un solo actor inicia. | Este caso de uso comienza cuando el Cliente potencial solicita una cita para un inmueble. | F1, F2, F3 |
| U3 | **Paso:** `<Actor o El Sistema> <verbo en presente activo> <objeto>.` Un paso, una acción. | El Sistema registra la solicitud de cita. | F7, F8, F3 |
| U4 | **Los tres tipos de paso:** pasar información, validar una condición o actualizar estado. | El Cliente potencial proporciona su nombre, correo y teléfono. | F6 |
| U5 | **Validar:** `El Sistema valida <dato o regla>.` El fallo va en un flujo alterno. | El Sistema valida los datos obligatorios. | F6 (título "Validate, Don't Check Whether") |
| U6 | **Intención del actor**, no los movimientos en la interfaz. | El Cliente potencial envía la solicitud. | F6 |
| U7 | **Datos:** nombrar lo que se intercambia. Si la lista es larga, un nombre definido en el Glosario. | Datos de contacto (definido en el Glosario) | F1, F2, F6 |
| U8 | **Qué, no cómo:** nada de la solución interna. | El Sistema registra el pago. | F1, F8 |
| U9 | **Actor:** nombre del rol completo y siempre igual. | Cliente potencial | F3 |
| U10 | **Largo:** entre 3 y 9 pasos en el flujo básico. | | F6 |
| U11 | **Final:** el último paso indica cómo termina. | El caso de uso finaliza. | F1 |

### Flujo básico

| ID | Se escribe así | Ejemplo | Fuente |
|---|---|---|---|
| U22 | Cada paso describe el comportamiento del sistema y sus estados, no lo que mira el usuario, la interacción ni cómo van pasando las cosas. | El Sistema registra la solicitud. | Decisión del usuario |
| U23 | Si el UCS describe estados del sistema, los pasos usan los estados del diagrama de estados (`rup-diagrama-estados`). | El Sistema deja la entidad en el estado `<Estado>`. | Decisión del usuario |
| U24 | Si un estado cambia en la aplicación, el flujo básico declara al principio en qué estado se queda el sistema desde la versión vanilla hasta que se aplican los cambios. | El Sistema permanece en `<Estado>` hasta aplicar el cambio. | Decisión del usuario |

### Flujos alternos

| ID | Se escribe así | Fuente |
|---|---|---|
| U12 | Primera línea: `Este flujo comienza en el paso <N> del flujo básico cuando <condición>.` | F2, F3 |
| U13 | Última línea: `El flujo regresa al paso <N>.` o `El caso de uso finaliza.` Un solo desenlace. | F2, F3, F6 |
| U14 | La condición describe algo que el Sistema puede detectar. | F6 |
| U15 | Las alternativas salen del flujo básico: separadas, viables y con numeración coherente. | F7, F8 |
| U16 | La negación se reserva para flujos alternos y de excepción. | F9 |
| U30 | **Mismo relato:** subflujos y flujos alternos usan el tipo de relato del flujo básico. Si el básico lo narra el Sistema, la acción del actor se escribe `El Sistema recibe <dato o confirmación> del <Actor>.` Subflujo «Dar de baja contrato»: «El Sistema recibe la confirmación de la baja de la Encargada de contratos.», no «La Encargada de contratos confirma la baja.» | Decisión del usuario |
| U31 | **Alterno = fallo:** un flujo alterno retrata que la aplicación no completa lo esperado: dato inválido, registro no encontrado, duplicado, rechazo por una regla, sin resultados o cancelación. Una operación o variante que el actor elige y que termina bien (Editar, Renovar, Dar de baja, Consultar…) es un **subflujo** del flujo básico (U25), no un flujo alterno. | Decisión del usuario, F19 |
| U32 | **Sin duplicados:** antes de registrar una entidad nueva, `El Sistema valida que <dato de unicidad> es único.` (forma afirmativa: la negación va en el alterno, U16); el UCS tiene el flujo alterno «<Entidad> duplicado», que rechaza el registro y regresa a la captura o finaliza. El criterio de unicidad lo da el usuario; si falta, `[PENDIENTE: criterio de unicidad de <entidad>]`. Ejemplo: «Inmueble duplicado». | Decisión del usuario |

### Condiciones y extensión

| ID | Se escribe así | Fuente |
|---|---|---|
| U17 | **Precondición:** estado del sistema necesario para empezar, en presente. `Existe un inmueble publicado.` | F1, F2 |
| U18 | **Postcondición:** estado posible al terminar. `La solicitud de cita queda registrada.` | F1, F2 |
| U19 | Las condiciones no encadenan casos de uso. | F1 |
| U20 | **Requerimiento especial:** no funcional y propio de este caso de uso. | F1, F2 |
| U21 | **Punto de extensión:** nombre y ubicación en el flujo. | F1, F2 |

### Reglas del material de la Unidad 1.5

Los ejemplos de estas reglas están en `../../_rup-comun/material-unidad-1-5.md` (diapositivas 8 a 12). Ilustran la forma; no son datos del SGI.

| ID | Se escribe así | Ejemplo de forma (parafraseado del material) | Fuente |
|---|---|---|---|
| U25 | Si el caso de uso agrupa operaciones CRUD, el flujo básico anuncia la selección y ejecuta un subflujo por operación (`contenido.subflujos`). La lista de datos sale de la fuente del usuario; si no está, `[PENDIENTE: datos de <entidad>]`. | Si se seleccionó "Agregar docente", el subflujo 2.2.1.1 es ejecutado. | F19 |
| U26 | Un flujo alterno de error ofrece reintentar o cancelar y dice cuál desenlace aplica. La cancelación reinicia el flujo o termina el caso de uso; nunca queda abierta. | El sistema desplegará un mensaje de error; el actor podrá ingresar otro número o cancelar la operación terminando el caso de uso. | F19 |
| U27 | La postcondición cubre el estado con el cambio aplicado y el estado sin cambios cuando el caso de uso no fue satisfactorio. | Si fue satisfactorio, la información queda agregada, modificada o borrada; de otra manera, el sistema continúa sin cambios. | F19 |
| U28 | Requerimientos especiales, precondiciones, postcondiciones y extensiones son secciones distintas y no se fusionan. Si no hay contenido, la sección se conserva con la frase fija del generador; el ejemplo del material escribe "Ninguno" / "Ninguna". | 1.3 Requerimientos especiales. Ninguno. · 1.6 Extensiones. Ninguna. | F19 |
| U29 | Un requisito funcional identificado conserva el texto observable del paso del que deriva; su origen apunta al caso de uso y a la característica de visión que lo origina. | `[SUE-SRS-01] El sistema debe permitir al oficial de registro agregar nuevos docentes.` | F18, F19 |
