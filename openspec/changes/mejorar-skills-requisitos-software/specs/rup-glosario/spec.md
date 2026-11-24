# Spec Delta

## Purpose

Define cómo el glosario extrae y define los términos del dominio desde el enunciado del problema y los casos de uso, de modo que los documentos de requisitos compartan una sola terminología con origen verificable.

## ADDED Requirements

### Requirement: Candidatos desde el enunciado del problema

La skill SHALL extraer candidatos a términos de las cinco partes del enunciado del problema del material: problema, afectados, resultados, beneficios de una solución y características, además de los casos de uso.

#### Scenario: Problema de inexactitudes en datos

- **WHEN** el documento de visión describe inexactitudes en los datos de los docentes
- **THEN** la skill presenta como candidatos "docente", "directivo", "oficial de registro", "curso" e "informe", y marca cada uno con su fuente

#### Scenario: Confirmación de candidatos

- **WHEN** la skill presenta la lista de candidatos
- **THEN** no redacta definiciones hasta que el usuario confirma o corrige los términos

### Requirement: Definición de requisito de software

La skill SHALL incluir "requisito de software" como término definible con dos acepciones verificadas y sus fuentes: condición o capacidad que necesita un usuario (IEEE Std 610.12-1990) y declaración que traduce una necesidad con sus restricciones y condiciones (ISO/IEC/IEEE 29148:2018).

#### Scenario: Definir el término

- **WHEN** el usuario pide definir "requisito de software" en el glosario
- **THEN** la definición recoge ambas acepciones y cita las dos normas con su año, sin inventar una tercera fuente

#### Scenario: Fuente no verificable

- **WHEN** una referencia bibliográfica no se puede verificar
- **THEN** el término queda marcado como `[SIN VERIFICAR: <referencia>]` y se reporta al usuario

### Requirement: Definición por categoría y rasgos

La skill SHALL definir cada término con la categoría más cercana y los rasgos que lo distinguen, en un párrafo como máximo, y SHALL reutilizar términos ya definidos del glosario sin definir uno mediante otro.

#### Scenario: Definir docente

- **WHEN** se define "docente" a partir del dominio de asignación de cursos
- **THEN** la definición dice qué es y qué hace en el dominio, en un párrafo, usando como máximo términos ya definidos en el glosario

#### Scenario: Definiciones circulares

- **WHEN** dos términos se definen entre sí
- **THEN** la skill reescribe una de las dos definiciones con una categoría más cercana y reporta el cambio

### Requirement: Un solo glosario para el sistema

La skill SHALL conservar un único glosario por sistema y SHALL marcar como `[PENDIENTE: definición de <término>]` todo término de los casos de uso que no provenga de un documento o de una respuesta del usuario.

#### Scenario: Término sin fuente

- **WHEN** un caso de uso usa un término técnico que no aparece en las fuentes
- **THEN** el glosario incluye la entrada pendiente y la skill la lista al entregar el documento

#### Scenario: Variantes del mismo concepto

- **WHEN** dos documentos llaman distinto al mismo concepto
- **THEN** la skill pregunta al usuario qué nombre prevalece y no elige por su cuenta
