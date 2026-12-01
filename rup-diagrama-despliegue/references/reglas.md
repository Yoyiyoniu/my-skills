# Reglas: diagrama de despliegue

Fuente: la práctica 11, «Diagrama de despliegue», de Requerimientos y Diseño de Software, UABC (P11). Evidencia **A**: se leyó el texto del PDF. En la columna Origen, **Literal** quiere decir que lo afirma la práctica y **Adaptada**, que es la traducción a PlantUML que usa este proyecto.

Control: **Error** = el generador no escribe o el validador informa error. **Aviso** = el validador lo señala. **Bloquea** = impide la versión final. **Generador** = lo resuelve el script. **Manual** = lo revisa quien escribe.

| ID | Regla | Origen | Control |
|---|---|---|---|
| D1 | El diagrama tiene al menos un nodo, y todo extremo de un conector es un nodo declarado. | P11 pp. 1–2, literal | Error |
| D2 | Cada nodo declara si es procesador, dispositivo o nodo con `<<processor>>`, `<<device>>` o `<<node>>`. La práctica solo nombra los dos primeros; `<<node>>` se usa cuando el usuario no pide la distinción. | P11 p. 2 y p. 10, adaptada | Error |
| D3 | Un procesador ejecuta software escrito explícitamente para iniciar el sistema. La clasificación la confirma el usuario. | P11 p. 2, literal | Manual |
| D4 | Un dispositivo ejecuta software que controla su propia funcionalidad. La clasificación la confirma el usuario. | P11 p. 2, literal | Manual |
| D5 | Cada conector entre nodos lleva el protocolo o tipo de conexión. | P11 p. 3, paso E, literal | Error |
| D6 | Todo artefacto está implementado dentro de un nodo declarado. | P11 p. 2, adaptada | Error |
| D7 | Una instancia de nodo puede implementar instancias de artefacto. | P11 p. 2, literal | Manual |
| D8 | Se identifican los componentes y artefactos del sistema. | P11 p. 3, paso B, literal | Manual |
| D9 | Los componentes y artefactos se agrupan dentro de los nodos correspondientes. | P11 p. 3, paso C, literal | Generador |
| D10 | Se crean las relaciones entre nodos del sistema. | P11 p. 3, paso D, literal | Generador |
| D11 | El archivo se llama `Matrícula-DD <Sistema>`; sin matrícula, `DD <Sistema>`. | P11 p. 11, literal | Generador |
| D12 | Un nodo se escribe `node "Nombre" as Id <<processor|device|node>>`. | Adaptada de P11 p. 2 | Generador |
| D13 | Un artefacto se escribe dentro del nodo que lo ejecuta, con `artifact "Nombre" as Id`. | Adaptada de P11 p. 2 | Generador |
| D14 | Un conector se escribe `Id -- Id : <protocolo>`. | Adaptada de P11 p. 3, paso E | Generador |
| D15 | Alto rendimiento, mantenibilidad, escalabilidad, portabilidad y comprensibilidad se revisan a mano, sin convertirlos en errores del validador. | P11 p. 2, literal | Manual |
| D16 | La entrega en Visual Paradigm es fuente e imagen; la skill entrega el `.puml` y el usuario arma esa versión a mano. | P11 p. 11, adaptada | Manual |

## Pasos de la práctica

La práctica 11, página 3, da cinco pasos para crear el diagrama: identificar nodos (A), identificar componentes y artefactos (B), agruparlos en los nodos correspondientes (C), crear las relaciones entre nodos (D) y etiquetarlas con el protocolo o tipo de conexión (E). El generador sigue ese orden; D5 y D6 impiden terminar si faltan el protocolo o el nodo.

## Procesador frente a dispositivo

La práctica distingue ambos por el software que ejecutan, no por el hardware: el procesador ejecuta programas escritos para que el sistema inicie, y el dispositivo ejecuta software que controla su propia funcionalidad. Como hoy muchos dispositivos tienen procesador propio, la skill presenta la clasificación al usuario antes de generar y la guarda en `preguntas-respuestas.md` (D3, D4). En Visual Paradigm se marca con *Open Specification* sobre el nodo (P11 p. 10).

## Notación PlantUML

| Elemento | Forma |
|---|---|
| Procesador | `node "Servidor de aplicaciones" as Servidor <<processor>> { ... }` |
| Dispositivo | `node "Lector de código" as Lector <<device>>` |
| Nodo | `node "Servidor de base de datos" as Servidor <<node>> { ... }` |
| Artefacto | `artifact "Sistema de Biblioteca" as Sistema <<artifact>>` dentro del nodo |
| Componente | `component "Gestión de contratos" as Gestiondecontratos <<component>>` dentro del nodo |
| Puerto | `port "iFirmaContrato" as iFirmaContrato` dentro de un componente |
| Enlace a puerto | `Gestiondecontratos ..> iFirmaContrato : firma de contrato` |
| Conector | `Servidor -- Lector : HTTPS` |
| Encabezado | `title DD <Sistema>` y una línea de comentario con la descripción |

El componente muestra un módulo de software con sus interfaces; el artefacto muestra lo que se despliega físicamente. La práctica pide ambos dentro del nodo (paso C), así que se pueden usar juntos.

Esta notación es una adaptación al lenguaje que usan las skills del proyecto. La práctica no menciona PlantUML: pide Visual Paradigm (D16).

## Lo que no se pudo confirmar

- **P11 pp. 6–9:** las instrucciones de Visual Paradigm piden seleccionar «Package Diagram (Diagrama de despliegue)» y hablan de «el estado que iniciará el evento de cambio de estados». Son copias de las prácticas de paquetes y estados. No se deriva ninguna regla de ellas.
- **P11 pp. 4–8:** los ejemplos «Sistema de Inscripción», «JukeBox» y «aplicación hipotecaria» son imágenes. No se pudo leer su contenido, solo sus títulos. No se reproducen ni se usa su disposición como regla.
- **P11 p. 5:** el enlace de material de apoyo apunta a una guía de *package diagram*, no a una de despliegue. Se ignora.
