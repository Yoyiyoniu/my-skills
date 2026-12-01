# Design

## Context

El repositorio ya contiene las reglas, ejemplos terminados y diagramas `.puml` de las skills RUP, pero no hay una superficie que los presente en secuencia. Ver `proposal.md` para la motivación y los `specs/*/spec.md` para el comportamiento exigido. El proyecto Astro se ubicará en `apps/web/`, que el usuario deja vacío e inicializa por su cuenta; este diseño asume que esa inicialización ya ocurrió antes del apply.

## Goals / Non-Goals

**Goals:**

- Que el orden del recorrido RUP se defina en un solo lugar y la navegación se derive de él.
- Que publicar un artefacto nuevo sea añadir contenido, no editar plantillas ni rutas.
- Que un `.puml` se vea como imagen en la página que lo explica, sin mostrar su código.
- Que los adjuntos sean copias de los ejemplos terminados reales, con procedencia visible.
- Que todo el estilo se implemente con Tailwind CSS.

**Non-Goals:**

- Inicializar Astro ni crear la estructura base del proyecto en este change.
- Buscar papers nuevos, editar skills, contratos JSON o validadores.
- Renderizar diagramas en tiempo de build ni requerir Java/LibreOffice en el sitio.
- Mostrar scripts, comandos, validadores, JSON de entrada ni código en las páginas.

## Decisions

### 1. Contenido y orden separados

El contenido vive en archivos Markdown con metadatos (identificador del artefacto, título, fuentes, lista de diagramas y adjuntos). El orden del recorrido se declara en un manifiesto único. La navegación se calcula intersectando el manifiesto con los artefactos que tienen contenido publicado; así un artefacto sin publicar no genera enlace roto.

Alternativas consideradas: ordenar por nombre de archivo (frágil al renombrar) o escribir los enlaces a mano en cada página (duplicación y enlaces rotos al publicar de uno en uno).

### 2. Ruta única para todas las páginas

Una sola ruta dinámica resuelve cada entrada de contenido; las páginas no se crean a mano. Añadir un artefacto equivale a añadir un Markdown y sus assets.

Alternativa: una ruta estática por artefacto. Descartada porque convertiría la publicación incremental en una edición repetida de archivos de rutas.

### 3. Render PlantUML en el navegador

Un componente recibe el texto del `.puml`, lo codifica y construye la URL de imagen de un endpoint PlantUML configurable. El endpoint se lee de configuración, no se fija en el componente. El texto del diagrama nunca se imprime en la página. Si la imagen falla (`onerror`) o no hay conexión, se muestra un aviso en su lugar; la lectura de la metodología nunca depende del render.

Alternativas consideradas: generar SVG en el build con PlantUML CLI (mejor resultado offline, pero exige Java y contradice la decisión del usuario) y convertir a Mermaid (pierde sintaxis RUP de los ejemplos).

### 4. Adjuntos como copias, nunca como reescritura

Solo los ejemplos terminados (material UABC, `.puml` de referencia y documentos o plantillas con resultado) se copian tal cual al directorio público de archivos estáticos, conservando el nombre original. Quedan fuera los `ejemplo.json`, scripts, validadores, comandos y registros internos. Cada entrada de contenido referencia la ruta copiada y declara: ruta de origen en el repo, skill o material que la usa y fuente que la respalda. Los originales en las carpetas de skills no se tocan.

Alternativa: enlazar directamente a las rutas de las skills fuera de la web. Descartada porque expone rutas internas y rompe al mover el proyecto.

### 5. Fuentes con identificadores

Las citas (IEEE Std 610.12-1990, ISO/IEC/IEEE 29148:2018, material UABC de la Unidad 1.5 por diapositiva) se registran en un único archivo de datos y se referencian por identificador desde el contenido. Lo que no tenga identificador se muestra con el marcador `[PENDIENTE: ...]`.

Alternativa: repetir la cita en cada página. Descartada porque actualizar una referencia exigiría editar todas las páginas.

### 6. Primera iteración con base, iteraciones siguientes solo contenido

La primera iteración crea manifiesto, ruta dinámica, componente de diagramas, componente de adjuntos y archivo de fuentes junto con el Documento de Visión. Las iteraciones siguientes añaden únicamente el Markdown y los assets del artefacto correspondiente.

Alternativa: reconstruir la base en cada iteración. Descartada por trabajo repetido y riesgo de divergencia.

### 7. Estilo con Tailwind CSS

Todo el estilo del sitio se expresa con clases utilitarias de Tailwind: layout, tipografía, componentes y estados de los diagramas y adjuntos. No se crean hojas de estilo artesanales ni estilos en línea. La configuración de Tailwind se añade durante la primera iteración, sobre el proyecto Astro ya inicializado.

Alternativas consideradas: CSS Modules y CSS plano. Descartadas porque obligan a mantener estilos propios para los mismos componentes y rompen la consistencia entre páginas publicadas en iteraciones distintas.

## Risks / Trade-offs

- **El render depende de un servicio externo en tiempo de visita** → mitigación: endpoint configurable, aviso en lugar del diagrama y nunca código visible; la metodología sigue siendo legible sin conexión.
- **El PDF del material de la Unidad 1.5 no está como archivo en el repo** (solo hay un PDF de despliegue en la raíz y la transcripción en `_rup-comun/material-unidad-1-5.md`) → mitigación: el manifiesto declara la ruta esperada; si el archivo no está, el apply lo pide al usuario y publica la transcripción citada, sin inventar un PDF.
- **Solo existen tres `.puml` de ejemplo en el repo** (secuencias de análisis y DDS/DDC); los demás artefactos solo tienen `ejemplo.json` y plantillas → mitigación: esas páginas publican la plantilla disponible y un ejemplo terminado redactado en Markdown, sin publicar el `ejemplo.json`, y marcan como pendiente el diagrama hasta que el usuario aporte una imagen de referencia; nunca se dibuja un diagrama inventado.
- **Los ejemplos contienen datos que no son del SGI** → mitigación: la ficha de cada adjunto advierte que nombres y cifras son de forma.
- **El orden del recorrido puede cambiar** → mitigación: está en un manifiesto único; reordenar no obliga a editar contenido.
- **Publicación incremental deja páginas sin artefactos vecinos** → mitigación: la navegación se deriva solo de lo publicado.

## Migration Plan

No hay despliegue ni datos que migrar. El apply, tras la inicialización de Astro por el usuario, crea primero la base y el Documento de Visión; cada iteración posterior agrega un artefacto. Rollback: revertir los cambios de `apps/web/` correspondientes a la iteración.

## Open Questions

- ¿El endpoint de PlantUML será el servicio público o uno propio? No cambia specs ni tareas: solo el valor de configuración.
- ¿Además del material de la Unidad 1.5 hay otros PDFs que deban publicarse como adjuntos? No cambia el diseño: se agregan entradas al manifiesto de adjuntos.
