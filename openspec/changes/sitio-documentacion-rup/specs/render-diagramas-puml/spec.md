# Spec Delta

## Purpose

Mostrar los diagramas PlantUML de ejemplo dentro de la misma página que los explica, de forma que el lector vea el modelo y su descripción sin salir del documento ni depender de imágenes generadas en el build.

## ADDED Requirements

### Requirement: Diagrama visible en la página que lo explica

Cuando una página de artefacto incluya un diagrama `.puml`, el sitio SHALL mostrar el diagrama renderizado dentro de esa misma página, junto al texto que lo describe.

#### Scenario: Lectura de un artefacto con diagrama
- **WHEN** un visitante abre la página que incluye un diagrama `.puml`
- **THEN** ve el diagrama renderizado sin abandonar la página

#### Scenario: Varios diagramas en una página
- **WHEN** una página incluye más de un diagrama `.puml`
- **THEN** cada uno se muestra en la sección que lo menciona, con su propia explicación

### Requirement: Render en el navegador

El render de los diagramas SHALL realizarse en el navegador del visitante, sin generar archivos de imagen durante la construcción del sitio.

#### Scenario: Construcción del sitio
- **WHEN** se construye el sitio
- **THEN** no se requiere un ejecutable PlantUML ni Java para producir las páginas

#### Scenario: Visualización con servicio de render disponible
- **WHEN** un visitante abre una página con diagrama y el servicio de render está disponible
- **THEN** el diagrama se muestra como imagen generada a partir del fuente `.puml`

### Requirement: Degradación controlada del render

Si el render en el navegador no puede completarse, la página SHALL seguir siendo legible, SHALL mostrar un aviso y SHALL NO exponer el código del diagrama.

#### Scenario: Servicio de render no disponible
- **WHEN** el servicio de render no responde o el visitante está sin conexión
- **THEN** la página muestra la metodología y un aviso de que la imagen del diagrama no está disponible, sin mostrar el fuente

#### Scenario: Diagrama con error de sintaxis
- **WHEN** el diagrama no puede renderizarse
- **THEN** se muestra un aviso del error, sin código visible y sin impedir la lectura del resto de la página

### Requirement: Diagrama como ejemplo terminado descargable

El sitio SHALL ofrecer el archivo `.puml` de ejemplo como descarga en la ficha del adjunto, sin mostrar su contenido como texto en la página.

#### Scenario: Descarga del ejemplo
- **WHEN** un visitante consulta la ficha del adjunto de un diagrama
- **THEN** puede descargar el archivo `.puml` original sin que su código aparezca en la página
