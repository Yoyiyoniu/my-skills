# Spec Delta

## Purpose

Publicar como descargables los archivos que sirvieron de ejemplo para crear las skills de RUP, conservando su contenido original y haciendo visible su procedencia, para que el lector pueda contrastar la explicación con el material fuente.

## ADDED Requirements

### Requirement: Adjuntos idénticos a los ejemplos de las skills

Los archivos publicados como adjuntos SHALL ser copias sin modificaciones de los ejemplos terminados usados por las skills del repositorio: el material de la Unidad 1.5, los `.puml` de referencia y los documentos o plantillas `.docx`/`.odt` con resultado.

#### Scenario: Verificación de un adjunto
- **WHEN** un visitante descarga un adjunto desde una página
- **THEN** el archivo coincide con el ejemplo original del repositorio

#### Scenario: Prohibición de reescritura
- **WHEN** se publica el sitio
- **THEN** ningún archivo de ejemplo se regenera ni se edita para adaptarlo a la web

### Requirement: Exclusión de scripts y archivos de entrada

El sitio SHALL NO publicar como adjuntos ni mostrar como texto scripts, validadores, comandos de terminal, registros internos ni archivos `ejemplo.json` de entrada.

#### Scenario: Contenido interno de una skill
- **WHEN** una skill del repositorio contiene un script, un validador o un `ejemplo.json`
- **THEN** ese archivo no aparece como adjunto ni como texto en ninguna página del sitio

#### Scenario: Ejemplo terminado disponible
- **WHEN** una skill contiene un documento terminado o un diagrama de referencia
- **THEN** ese archivo sí puede publicarse como adjunto

### Requirement: Descarga desde la página que lo usa

Cada ejemplo citado en una página SHALL estar disponible como descarga desde esa misma página.

#### Scenario: Página con ejemplo terminado
- **WHEN** una página explica un artefacto usando un ejemplo de las skills
- **THEN** ofrece un enlace de descarga al archivo de ejemplo correspondiente

#### Scenario: Ejemplo sin archivo asociado
- **WHEN** una página menciona un ejemplo que no existe como archivo en el repositorio
- **THEN** no presenta un enlace de descarga y lo marca como pendiente

### Requirement: Procedencia visible del adjunto

Cada adjunto SHALL mostrar de qué skill o material del repositorio proviene y qué fuente respalda su contenido.

#### Scenario: Ficha del adjunto
- **WHEN** un visitante consulta la ficha de un adjunto
- **THEN** ve la ruta de origen, la skill o material que lo usa y la referencia citada (norma IEEE/ISO o diapositiva del material UABC)

#### Scenario: Ejemplo con datos de proyecto
- **WHEN** un adjunto contiene nombres o cifras que son solo ejemplo de forma
- **THEN** la ficha advierte que esos datos no son del proyecto SGI
