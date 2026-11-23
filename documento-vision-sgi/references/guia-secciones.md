# Guía de secciones del Documento de Visión

El documento tiene siete secciones de primer nivel. El orden y los títulos son los del documento v2.1 del proyecto y los de la plantila `assets/plantila.docx`. Cada clave del JSON alimenta un párrafo o una tabla; el generador no inventa contenido.

## Portada e historial

| Clave | Contenido |
|---|---|
| `proyecto.nombre` | Nombre del sistema, tal como aparece en la portada del documento vigente |
| `proyecto.empresa` | Empresa cliente |
| `proyecto.organizacion` | Organización que aparece en el encabezado |
| `proyecto.identificador` | Identificador del documento |
| `documento.version` | `2.1` |
| `documento.fecha` | Fecha de esta edición, con forma `dd/Mes/aaaa` |
| `historial` | Una fila por revisión: `fecha`, `version`, `descripcion`, `autor`. Las siete del original y una octava para esta edición; `assets/ejemplo.json` solo trae dos filas ilustrativas |
| `redaccion.humanizer_aplicado` | `true` solo si se invocó la skill `humanizer` |
| `redaccion.revision_confirmada` | `true` solo si el usuario confirmó fecha, descripción y autor |

## 1. Introducción

| Clave | Subsección |
|---|---|
| `contenido.introduccion.texto` | Párrafo general de la sección |
| `contenido.introduccion.objetivo_alcance` | 1.1 Objetivo y alcance |
| `contenido.introduccion.definiciones` | 1.2 Definiciones, acrónimos y abreviaturas |
| `contenido.introduccion.referencias` | 1.3 Referencias y trabajo relacionado |

Las cuatro claves son listas de párrafos. Las definiciones se escriben como `Término: definición`.

## 2. Posicionamiento

| Clave | Subsección |
|---|---|
| `contenido.posicionamiento.problema` | 2.1 Planteamiento del problema: tabla de cuatro filas con `hecho`, `afecta`, `impacto`, `solucion` |
| `contenido.posicionamiento.declaracion` | 2.2 Declaración de posición del producto: tabla con `para`, `quien`, `producto`, `esto`, `diferencia`, `nuestro_producto` |

Los valores de las dos tablas son texto. No se escriben las etiquetas ("El problema de", "Para"): la plantila ya las trae.

## 3. Descripciones de partes interesadas y usuarios

| Clave | Subsección |
|---|---|
| `contenido.partes_interesadas_usuarios.texto` | Párrafo general de la sección |
| `contenido.partes_interesadas_usuarios.demograficos` | 3.1 Datos demográficos del mercado |
| `contenido.partes_interesadas_usuarios.interesados` | 3.2 Resumen de partes interesadas: filas con `nombre`, `representaciones`, `responsabilidades` |
| `contenido.partes_interesadas_usuarios.usuarios` | 3.3 Resumen de usuarios: filas con `nombre`, `descripcion`, `responsabilidades`, `parte_interesada` |
| `contenido.partes_interesadas_usuarios.entorno` | 3.4 Entorno de usuario |
| `contenido.partes_interesadas_usuarios.alternativas` | 3.5 Alternativas y competencia |

## 4. Visión general del producto

| Clave | Subsección |
|---|---|
| `contenido.vision_general.texto` | Párrafo general de la sección |
| `contenido.vision_general.perspectiva` | 4.1 Perspectiva del Producto |
| `contenido.vision_general.suposiciones_dependencias` | 4.2 Suposiciones y Dependencias |

## 5. Características del producto

| Clave | Subsección |
|---|---|
| `contenido.caracteristicas.texto` | Párrafo general y lista de componentes |
| `contenido.caracteristicas.por_perfil` | Perfiles: `perfil` y una lista `descripciones`; por ejemplo "Como administrador". Cada descripción se escribe con su número (`1. ...`, `2. ...`) y la numeración se reinicia en cada perfil |
| `contenido.caracteristicas.modelo_casos_uso` | 5.1 Modelo de casos de uso |
| `contenido.caracteristicas.diagrama` | Diagrama de casos de uso; sin imagen, `[PENDIENTE: insertar el diagrama de casos de uso]` |
| `contenido.caracteristicas.casos_uso` | Descripción de casos de uso: filas con `actor`, `caso_uso`, `prioridad`, `beneficio`, `esfuerzo`, `riesgo` |

## 6. Restricciones

| Clave | Subsección |
|---|---|
| `contenido.restricciones.texto` | Lista de restricciones |
| `contenido.restricciones.requerimientos_no_funcionales` | 6.1 Requerimientos no funcionales: entradas con `tipo` y `descripcion` |

## 7. Requisitos de documentación

| Clave | Subsección |
|---|---|
| `contenido.requisitos_documentacion` | Lista de párrafos con la documentación que acompaña al producto |

## Reglas del contenido

- Las claves de texto principal (`texto`, `objetivo_alcance`, `definiciones`, ...) son listas de párrafos; los campos dentro de tablas (`problema`, `declaracion`, `interesados`, `usuarios`, `casos_uso`, `requerimientos_no_funcionales`) son texto simple.
- Lo que no tenga fuente se escribe como `[PENDIENTE: qué falta]` en el párrafo correspondiente.
- El generador rechaza notas `X | ...` u `O | ...`, texto entre corchetes de la plantila y etiquetas en inglés.
