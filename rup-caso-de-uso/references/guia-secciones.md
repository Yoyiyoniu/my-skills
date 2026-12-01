# Guía por secciones: Caso de uso

Qué va en cada sección, según la plantilla RUP, y qué campo del JSON la llena. La forma de cada sentencia está en `reglas-redaccion.md`.

| Sección | Campo | Contenido |
|---|---|---|
| 1. Nombre | `contenido.nombre` | Verbo en infinitivo y objeto, desde la perspectiva del actor que lo inicia. |
| 1.1 Breve descripción | `descripcion` | El papel y propósito del caso de uso en un párrafo. |
| 2.1 Flujo básico | `inicio`, `flujo_basico` | Describe el comportamiento del sistema: qué hace el sistema y sus estados. No describe lo que mira el usuario, la interacción ni cómo van pasando las cosas. |
| 2.1.N Subflujos | `subflujos` | Una operación que el actor elige y que termina bien (Registrar, Editar, Dar de baja…). El flujo básico la anuncia y la ejecuta (U25). Mismo relato que el flujo básico (U30). |
| 2.2 Flujos alternos | `flujos_alternos` | Solo fallos: la aplicación no completa lo esperado (dato inválido, no encontrado, duplicado, rechazo, sin resultados, cancelación). Cada uno dice dónde comienza y cómo termina (U31). |
| 3. Requerimientos especiales | `requerimientos_especiales` | Requisitos no funcionales propios de este caso de uso. Los transversales van en la Especificación Suplementaria. |
| 4. Precondiciones | `precondiciones` | Estado necesario para empezar. |
| 5. Postcondiciones | `postcondiciones` | Estados posibles al terminar. |
| 6. Puntos de extensión | `puntos_extension` | Nombre y paso del flujo donde se ubica. |

## Contrato del JSON

`assets/ejemplo.json` es el modelo completo. Campos que conviene mirar:

- `actores`: lista de nombres exactos. El lint exige que cada paso empiece por uno de ellos o por "El Sistema".
- `actor_principal`: debe estar en `actores` y aparecer en `inicio`.
- `inicio`: continúa la frase "Este caso de uso comienza cuando ...".
- `flujo_basico`: objetos `{ "paso": "...", "subpasos": ["..."] }`. El cierre "El caso de uso finaliza." se añade solo. Un caso de uso que agrupa operaciones CRUD anuncia en un paso la operación que recibe y lista en `subpasos` el nombre exacto de cada subflujo: `{ "paso": "El Sistema recibe la operación del <Actor>:", "subpasos": ["Registrar inmueble", "Modificar inmueble"] }` (regla U25).
- `subflujos`: opcional, objetos `{ "nombre", "pasos" }`. Cada nombre debe aparecer en un subpaso del flujo básico. El documento los muestra bajo «Flujo básico», cada uno con su título y sus pasos, y terminan con el cierre del caso de uso.
- Flujo alterno: `nombre`, `desde_paso`, `condicion`, `pasos` y un único desenlace, `regresa_a_paso` o `finaliza: true`. Si el fallo ocurre dentro de un subflujo, `en_subflujo` lleva su nombre y `desde_paso`/`regresa_a_paso` cuentan los pasos de ese subflujo. `subflujos` anidados en un alterno siguen siendo opcionales, con la misma forma.
- `condicion`: continúa la frase "Este flujo comienza en el paso N del flujo básico cuando ..." (o "… del subflujo <nombre> cuando ...").
- Toda alta de entidad lleva antes `El Sistema valida que <dato de unicidad> es único.` y un alterno «<Entidad> duplicado» (U32).
- `requerimientos_especiales`, `precondiciones`, `postcondiciones`: objetos `{ "nombre", "descripcion" }`. `nombre` es el título corto que aparece en el índice.
- `puntos_extension`: objetos `{ "nombre", "paso", "descripcion" }`.

Las listas pueden ir vacías: el documento conserva la sección con una frase fija. En requerimientos especiales y puntos de extensión esa frase es "No se identificaron … para este caso de uso." (el ejemplo del material escribe "Ninguno"/"Ninguna"). Ambas secciones se mantienen separadas de precondiciones y postcondiciones (regla U28).

## Comprobaciones antes de entregar

- ¿Cada alternativa está fuera del flujo básico?
- ¿Cada flujo alterno es un fallo y cada operación que termina bien es un subflujo?
- ¿Subflujos y alternos usan el mismo relato que el flujo básico?
- ¿Cada alta de entidad rechaza duplicados?
- ¿Se nombran los datos que se intercambian?
- ¿Los términos de negocio están en el Glosario? La skill no lo comprueba: revísalo a mano.
