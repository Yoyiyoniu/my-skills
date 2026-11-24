# Reglas de escritura: realización de casos de uso

Cómo se escribe cada mensaje. Las fuentes, su nivel de evidencia y los conflictos entre ellas están en `../../_rup-comun/reglas-diagramas.md`. La forma general sigue el código de referencia de la profesora (R1); si una regla choca con él, manda la referencia.

**Error** = el script no genera. **Aviso** = el script lo señala. **Bloquea** = impide la versión final. **Generador** = lo hace el script. **Manual** = lo revisas tú.

| ID | Elemento | Se escribe así | Ejemplo | Fuente | Control |
|---|---|---|---|---|---|
| M1 | Primer mensaje | Lo envía el actor: es el disparador | | F4 | Error |
| M2 | Mensaje con un actor | Prosa corta: infinitivo con mayúscula inicial, sin paréntesis | `Crear horario` | P7 p. 13, F5 | Error |
| M3 | Mensaje entre objetos | Firma `nombre(argumentos)`: verbo en infinitivo, forma Camel | `validarCursos(cursos)` | F3 p. 577, F5 | Error |
| M4 | Mensaje con sistema externo | Igual que entre objetos | `consultarUsuario(id)` | F3 p. 577 | Error |
| M5 | Respuesta entre objetos | Prosa corta sin paréntesis | `lista de inmuebles`, `OK` | R1 | Error |
| M6 | Respuesta a un actor | Prosa corta, como M2 | `Mostrar confirmación` | F5 | Error |
| M7 | Destino de una respuesta | Vuelve a quien hizo la llamada | | F4 | Error |
| M8 | Respuesta obvia | No se modela | | F5 | Manual |
| M9 | Argumentos | Nombres en lugar de tipos | `validar(cursos)` | F5 | Manual |
| M10 | Argumento | No se usa antes de estar disponible | | F4 | Manual |
| M11 | Operaciones del `DC` | Cada llamada que recibe una clase es una operación suya | | F4 | Generador |
| M12 | Nombres de actores y clases | Los mismos que en el UCS y el modelo de dominio | | F5 | Bloquea |
| M13 | Responsabilidad | Cada mensaje llega al objeto que tiene los datos | | F4 | Manual |
| M14 | Mensaje a la base de datos | Prosa corta en minúsculas, sin paréntesis | `consultar inmuebles` | R1 | Error |

## Cómo se aplican

- **Con un actor** (M2 y M6), el mensaje es lo que la persona hace o ve: `Registrar inmueble`, `Mostrar inmuebles`. No lleva paréntesis.
- **Entre objetos** (M3 y M4), el mensaje es una firma: `registrarInmueble(datos)`. Tras `<<create>>` o `<<destroy>>` también va una firma; el generador pone el estereotipo.
- **Respuestas** (M5) entre objetos: prosa corta, como `lista de inmuebles`, `datos válidos`, `registro exitoso` u `OK`. Sin paréntesis.
- **A la base de datos** (M14): prosa en minúsculas, como `consultar inmuebles`, `insertar inmueble`, `actualizar inmueble` o `eliminar inmueble`.
- **Al actor:** prosa con mayúscula o un texto entre comillas, como `"Propiedad registrada correctamente"`.
- **Pila de llamadas** (M7): una respuesta de B vuelve a quien llamó a B por última vez. Si responde a otro objeto, es error. Si no hay llamada pendiente, es aviso, porque un diagrama parcial puede no mostrarla.
- **Operaciones del `DC`** (M11): el generador agrega a cada clase las llamadas que recibe en todos los subflujos, sin repetir. No agrega respuestas, `<<destroy>>` ni mensajes del actor.
- **Nombres** (M12): los cruces con `fuentes.caso_de_uso` y `fuentes.dominio` bloquean un actor o una entidad que no existan allí.

## Revisión manual

Antes de generar, revisa en cada subflujo:

1. ¿Falta alguna respuesta que no sea obvia (M8)?
2. ¿Cada argumento ya estaba disponible cuando se usa (M10)?
3. ¿Cada mensaje llega al objeto que tiene los datos (M13)?

Anota en `## DS <Caso de uso>` del registro lo que cambiaste por esta revisión.
