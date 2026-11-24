# Spec Delta

## Purpose

Define cómo el README documenta la cobertura de la Especificación de Requisitos de Software y el estado de las metas de la materia, para que un lector identifique qué skills producen cada artefacto sin consultar el código.

## ADDED Requirements

### Requirement: Entrada de requisitos en el catálogo

El README SHALL incluir en la tabla "Documentación" una entrada de "Especificación de requisitos de software" que remita a `rup-caso-de-uso`, `rup-glosario` y `rup-especificacion-suplementaria` como las skills que producen los artefactos de requisitos.

#### Scenario: Buscar la skill de requisitos

- **WHEN** un lector busca en el README cómo generar los artefactos de requisitos
- **THEN** encuentra una fila de "Especificación de requisitos de software" que enlaza las tres skills existentes

#### Scenario: Sin skill nueva

- **WHEN** se actualiza la tabla
- **THEN** no se añade una fila para una skill inexistente ni se menciona la skill global `srs-ieee`

### Requirement: Estado de las metas 1.5

El README SHALL marcar como completadas "Meta 1.5: Especificación de requisitos de software" y "Meta T1.5 Especificación de Requisitos de software" en la lista "Metas y laboratorios".

#### Scenario: Metas cubiertas

- **WHEN** se lee la lista de metas después del cambio
- **THEN** ambas entradas 1.5 y T1.5 aparecen con `[x]` y las demás metas conservan su estado anterior

### Requirement: Descripción fiel de las skills

El README SHALL describir cada skill mejorada con su salida real y SHALL conservar las reglas que no cambian: nada se inventa, `[PENDIENTE]` no es resultado final y el validador informa con línea, regla y motivo.

#### Scenario: Salida de cada skill

- **WHEN** se lee la fila de una skill mejorada
- **THEN** el texto menciona su artefacto concreto y formato: UCS en `.docx`, Glosario en `.odt` o Especificación Suplementaria en `.docx`
