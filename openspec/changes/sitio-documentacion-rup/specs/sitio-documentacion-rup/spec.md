# Spec Delta

## Purpose

Publicar la guía de documentación RUP como páginas navegables generadas desde contenido Markdown, para que el recorrido de artefactos se pueda seguir y ampliar de uno en uno sin editar plantillas.

## ADDED Requirements

### Requirement: Recorrido secuencial de artefactos RUP

El sitio SHALL exponer una página por artefacto RUP y SHALL permitir navegar entre ellos en este orden: Documento de Visión, Diagrama de casos de uso, Especificación de Caso de Uso (UCS), Modelo de dominio, Diagrama de secuencias de análisis, Diagrama de estados, Diagrama de paquetes, Secuencias y clases de diseño, Diagrama de despliegue, con Glosario y Especificación suplementaria como documentos de apoyo.

#### Scenario: Entrada al sitio
- **WHEN** un visitante abre la página inicial
- **THEN** ve el recorrido completo con el Documento de Visión como primer artefacto

#### Scenario: Navegación entre artefactos
- **WHEN** un visitante abre la página de un artefacto
- **THEN** encuentra enlaces al artefacto anterior y al siguiente según el orden definido

### Requirement: Páginas generadas desde Markdown

Cada página de artefacto SHALL generarse a partir de un archivo Markdown de contenido, de modo que publicar o corregir un artefacto no requiera editar la estructura de la página.

#### Scenario: Publicar un artefacto
- **WHEN** existe un archivo Markdown de contenido para un artefacto
- **THEN** el sitio sirve una página con ese contenido

#### Scenario: Ampliar el sitio
- **WHEN** se añade un archivo Markdown para un artefacto aún no publicado
- **THEN** esa página queda disponible sin cambios en las plantillas

### Requirement: Publicación incremental sin enlaces rotos

Los artefactos SHALL publicarse de uno en uno y la navegación SHALL incluir únicamente las páginas publicadas.

#### Scenario: Sitio parcialmente publicado
- **WHEN** solo los dos primeros artefactos tienen contenido Markdown
- **THEN** el sitio se construye correctamente y la navegación no ofrece enlaces a los artefactos restantes

#### Scenario: Publicación posterior
- **WHEN** se publica el artefacto siguiente en el orden definido
- **THEN** aparece en la navegación conservando el orden del recorrido

### Requirement: Metodología y ejemplos del resultado, sin código

Cada página SHALL presentar la metodología del artefacto y un ejemplo de cómo queda el resultado terminado, y SHALL NO mostrar scripts, comandos de terminal, validadores, archivos JSON de entrada ni fragmentos de código.

#### Scenario: Contenido de una página
- **WHEN** un visitante abre la página de un artefacto
- **THEN** ve los pasos de la metodología y un ejemplo del documento o diagrama terminado

#### Scenario: Ausencia de código y comandos
- **WHEN** un visitante recorre cualquier página del sitio
- **THEN** no encuentra scripts, comandos, validadores ni archivos JSON de entrada visibles

### Requirement: Afirmaciones con procedencia verificable

Cada página SHALL mostrar la fuente que respalda las reglas y ejemplos que presenta, tomada de las fuentes ya citadas en el repositorio, y SHALL marcar como pendiente lo que no tenga respaldo.

#### Scenario: Regla con fuente
- **WHEN** una página presenta una regla documentada en el repositorio
- **THEN** muestra su procedencia (norma IEEE/ISO o diapositiva del material UABC)

#### Scenario: Afirmación sin fuente
- **WHEN** una página incluye un dato que no aparece en las fuentes del repositorio
- **THEN** se muestra marcado como pendiente en lugar de presentarse como hecho
