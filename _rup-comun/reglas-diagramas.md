# Reglas de escritura de diagramas

Catálogo común de `rup-diagrama-dominio`, `rup-diagrama-secuencias` y `rup-diagrama-estados`. Cada regla dice cómo se escribe cada elemento, de dónde sale y cómo se controla. Cada skill copia sus reglas en `references/reglas-escritura.md`; este archivo guarda además las fuentes, los conflictos y lo que no se pudo verificar.

Control: **Error** = el script no genera. **Aviso** = el script lo señala. **Bloquea** = impide la versión final. **Generador** = lo hace el script. **Manual** = lo revisa quien escribe. Los controles Error y Aviso se implementan en `validar_puml.py` con el mismo ID.

## Fuentes

Evidencia: **A** = se leyó el texto original. **B** = se leyó solo un resumen, un título o una fuente que lo cita.

| ID | Fuente | Evidencia |
|---|---|---|
| F1 | D. Aguilera, C. Gómez, A. Olivé, "Guía de estilo completa para nombrar los elementos de un esquema conceptual en UML/OCL", *Novática* 226, 2013, pp. 52-58. [UPCommons](https://hdl.handle.net/2117/25960) | A |
| F2 | D. Aguilera, C. Gómez, A. Olivé, "A complete set of guidelines for naming UML conceptual schema elements", *Data & Knowledge Engineering* 88, 2013, pp. 60-74. [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0169023X13000852) | B, F1 remite a este texto completo |
| F3 | OMG, *Unified Modeling Language 2.5.1*, formal/2017-12-05. [PDF](https://www.omg.org/spec/UML/2.5.1/PDF) | A, solo las secciones citadas: el documento tiene 796 páginas |
| F4 | N. Bolloju, F. Leung, "Assisting Novice Analysts in Developing Quality Conceptual Models with UML", *Communications of the ACM* 49(7), 2006, pp. 108-112. [PDF](https://condor.depaul.edu/dmumaugh/readings/handouts/SE430/p108-bolloju.pdf) | A |
| F5 | S. Ambler, guías de estilo UML, resumen de *The Elements of UML 2.0 Style*. [Clases](https://agilemodeling.com/style/classdiagram.htm), [secuencia](https://agilemodeling.com/style/sequencediagram.htm), [estados](https://agilemodeling.com/style/statechartdiagram.htm) | B, solo los títulos de cada guía |
| F6 | C. Larman, *UML y Patrones*, citado en P6, P7 y P9. [Apuntes que lo siguen](https://stg-tud.github.io/eise/WS15-SE-07-Domain_Modeling.pdf) | B, solo fragmentos de búsqueda de esos apuntes |
| P6, P7, P9 | Prácticas de Requerimientos y Diseño de Software, UABC | A |
| R1 | Código de referencia `DS01_Administrar_Inmuebles` de la profesora, entregado por el usuario | A |

## Prioridad

1. La referencia R1 de la profesora, para la forma de los diagramas de secuencia.
2. Las prácticas P6, P7 y P9, porque son lo que se evalúa.
3. La especificación UML (F3), para la sintaxis.
4. Olivé (F1), para la gramática de los nombres.
5. Bolloju (F4), Ambler (F5) y Larman (F6), para la calidad.

Las páginas de F3 son las impresas.

## Modelo de clases de dominio

| ID | Elemento | Se escribe así | Ejemplo | Fuente | Control |
|---|---|---|---|---|---|
| N1 | Clase | Sustantivo contable y singular, en forma Pascal y sin espacios | `CantidadDeDinero` | F1 G1f | Error |
| N2 | Frase de la clase | "Una instancia de este tipo de entidad es [un/una] <nombre>" debe tener sentido | Una instancia es un contrato | F1 G1s | Manual |
| N3 | Atributo | `nombre : Tipo` o `nombre : Tipo [min..max]`; sustantivo singular en forma Camel | `fechaDeInicio : Fecha` | F1 G2f, F3 p. 113 | Error |
| N4 | Atributo booleano | Verbo en tercera persona, en forma Camel | `esVigente : Booleano` | F1 G2'f | Error |
| N5 | Atributo de varios valores | El nombre sigue en singular; la multiplicidad indica la cantidad | `foto : Imagen [1..*]` | F1 G2f | Aviso |
| N6 | Tipo del atributo | Forma Pascal, y simple: una relación con otra clase es una asociación | `precio : Dinero` | F1 G1f, F6 | Aviso |
| N7 | Operación | `nombre(parametros)` o `nombre(parametros) : Tipo`; verbo en infinitivo y forma Camel | `renovar(fecha : Fecha)` | F3 p. 117, F5 | Error |
| N8 | Asociación | Verbo en tercera persona del singular, en forma Pascal | `Solicita` | F1 G3fa | Error |
| N9 | Frase de la asociación | "[Un/Una] <clase> <verbo> <multiplicidad> <clase>" debe tener sentido | Un usuario solicita cero o más préstamos | F1 G3sa | Manual |
| N10 | Agregación y composición | Sin nombre: ya tienen uno predefinido | | F1 sec. 4.1 | Aviso |
| N11 | Multiplicidad | Rango `min..max`; se evita `*` solo | `0..*` | F3 p. 35, F5 | Aviso |
| N12 | Dos asociaciones entre las mismas clases | Cada una lleva nombre propio | | F5 | Aviso |
| N13 | Subclase | Debe distinguirse de su padre: al menos un atributo u operación | | F4 | Aviso |
| N14 | Atributo repetido | No se repite en una subclase | | F4 | Aviso |

Forma Pascal: `CantidadDeDinero`. Forma Camel: `fechaDeInicio`. Acrónimos: dos letras en mayúsculas (`LectorDeCD`), tres o más solo con inicial (`DocumentoXml`), según F1 tabla 2.

## Realización de casos de uso

| ID | Elemento | Se escribe así | Ejemplo | Fuente | Control |
|---|---|---|---|---|---|
| M1 | Primer mensaje | Lo envía el actor: es el disparador | | F4 | Error |
| M2 | Mensaje con un actor | Prosa corta: infinitivo con mayúscula inicial, sin paréntesis | `Crear horario` | P7 p. 13, F5 | Error |
| M3 | Mensaje entre objetos | Firma: `nombre(argumentos)`, verbo en infinitivo y forma Camel | `validarCursos(cursos)` | F3 p. 577, F5 | Error |
| M4 | Mensaje con sistema externo | Igual que entre objetos | `consultarUsuario(id)` | F3 p. 577 | Error |
| M5 | Respuesta entre objetos | Prosa corta sin paréntesis | `lista de inmuebles`, `OK` | R1 | Error |
| M6 | Respuesta a un actor | Prosa corta, como M2 | `Mostrar confirmación` | F5 | Error |
| M7 | Destino de una respuesta | Vuelve a quien hizo la llamada | | F4 | Error |
| M8 | Respuesta obvia | No se modela | | F5 | Manual |
| M9 | Argumentos | Nombres en lugar de tipos | `validar(cursos)` | F5 | Manual |
| M10 | Argumento | No se usa antes de estar disponible | | F4 | Manual |
| M11 | Operaciones del `DC` | Cada mensaje recibido por una clase es una operación suya | | F4 | Generador |
| M12 | Nombres de actores y clases | Los mismos que en el UCS y el diagrama de clases | | F5 | Bloquea |
| M13 | Responsabilidad | Cada mensaje llega al objeto que tiene los datos | | F4 | Manual |
| M14 | Mensaje a la base de datos | Prosa corta en minúsculas, sin paréntesis | `consultar inmuebles` | R1 | Error |

## Diagrama de estados

| ID | Elemento | Se escribe así | Ejemplo | Fuente | Control |
|---|---|---|---|---|---|
| T1 | Estado | Adjetivo o complemento nominal, en forma Pascal | `Vigente`, `ConAdeudo` | F1 G10f | Error |
| T2 | Frase del estado | "[Un/Una] <clase> [es/está] <estado>" debe tener sentido | Un contrato está vigente | F1 G10s | Manual |
| T3 | Transición | `evento [condición] / acción` | | F3 p. 331 | Error |
| T4 | Evento | Sustantivo, en minúsculas y con espacios | `solicitud de baja` | P9 p. 2, F1 G6f | Aviso |
| T5 | Condición | Expresión verdadera o falsa, sin efectos | `[creditos = total]` | P9 p. 2, F3 cl. 14 | Manual |
| T6 | Acción | Verbo en infinitivo | `generar multa` | F5 | Aviso |
| T7 | Eventos iguales | Dos transiciones de un estado con el mismo evento llevan condiciones distintas | | F5 | Error |
| T8 | Acciones de estado | `entry / acción` y `exit / acción` | | F3 p. 320 | Error |

## Conflictos entre fuentes

| Conflicto | Decisión |
|---|---|
| F5 pide eventos en pasado. F1 y P9 usan sustantivos. | Sustantivo: lo usa la práctica y F1 es en español. |
| F3 prohíbe evento en la transición inicial (p. 350). P9 p. 2 lo muestra, como "Entrada Universidad". | Se permite: manda la práctica. OMG tiene abierta esa inconsistencia (UMLR-803). |
| F6 no pone operaciones en dominio. P6 p. 2 las admite si ayudan. | Se permiten: manda la práctica. |
| F1 dice que agregación y composición no llevan nombre. P6 p. 11 dice que se puede añadir. | Se permite con aviso. |
| F1 pide forma Pascal para operaciones de sistema. F5 pide la convención del lenguaje. | Forma Camel en clases y mensajes: F1 se refiere a operaciones de sistema, que estos diagramas no usan. |
| P7 p. 6 muestra mensajes como `Validar cursos seleccionados()`. F3 y F5 piden firma. | Firma, como en M3. El ejemplo de la práctica no fija una regla. |
| F3 pide respuestas como nombres o asignaciones. R1 las escribe en prosa (`lista de inmuebles`, `OK`). | Prosa (M5): manda la referencia de la profesora. |
| P7 p. 2 solo fija el actor que inicia a la izquierda y la base al final. | Jerarquía completa por decisión del usuario (2026-12-01): actores y sistemas externos, GUI, control, entidades, base de datos. `P7-ORDEN` la exige. |
| P7 pide un diagrama por subflujo (S1), prohíbe `database` (S15), nombra `GUI<Nombre>` (S9) y deja el sistema externo a la entidad (S7). R1 junta los flujos con `alt`, usa `database`, `Pantalla X` y el control habla con la base. | Se siguen las dos: R1 para la forma (`alt`, `database`, `Pantalla X`) y un diagrama por subflujo, además del diagrama del caso con todo (S1). El validador acepta las dos formas de nombre. |

## Lo que no se pudo verificar

- **F2:** ScienceDirect rechazó el acceso. F1 es la versión en español de los mismos autores y remite a ese texto.
- **F5:** solo se leyeron los títulos de cada guía, extraídos por una herramienta. Su explicación está en el libro.
- **F3:** se leyeron las gramáticas y párrafos citados, no el documento completo.
- **F6:** no se leyó el libro ni los apuntes completos, solo fragmentos devueltos por una búsqueda. No se citan páginas.
- **Formas en español de F3 y F5:** son adaptación propia. F1 sí está en español.
- **Evidencia empírica:** F4 analizó 14 proyectos de estudiantes de un curso, y advierte que sus resultados pueden no aplicar a analistas con experiencia. Las demás fuentes son convenciones. Ninguna demuestra que un estilo produzca mejores modelos.
- **Detección de gramática:** un script no reconoce si una palabra es sustantivo o verbo. Comprueba la forma y las terminaciones, por eso las frases patrón son revisión manual.
