# Proposal

## Why

Las tres skills que producen los artefactos de requisitos (`rup-caso-de-uso`, `rup-glosario` y `rup-especificacion-suplementaria`) tienen reglas de redacción sólidas pero carecen de los ejemplos terminados y de la terminología del material oficial de la Unidad 1.5 (UABC, Ing. de Requisitos de Software). El PDF adjunto contiene ejemplos de alto valor que hoy no están capturados: UCS "Autenticar usuario", CRUD "Mantener información del docente", requisitos numerados `[SUE-SRS-01..06]`, historias de usuario con criterios de aceptación y la clasificación FURPS. Sin esos ejemplos, las skills dependen de la memoria del modelo para decisiones que el material ya resuelve, y el README no refleja que la Meta 1.5 está cubierta.

## What Changes

- Añadir a `rup-caso-de-uso` un reference con los dos ejemplos terminados del PDF (autenticación y CRUD docente) y reglas derivadas: subflujos por operación CRUD, flujos alternos con desenlace explícito (reintentar o cancelar), postcondición que cubre éxito y "sistema sin cambios", y distinción entre extensiones y requerimientos especiales.
- Añadir a `rup-glosario` reglas para extraer candidatos del enunciado del problema (problema, afectados, resultados, características) y una definición de "requisito de software" con sus fuentes verificables (IEEE Std 610.12-1990 e ISO/IEC/IEEE 29148:2018).
- Añadir a `rup-especificacion-suplementaria` la clasificación FURPS con sus subatributos concretos (disponibilidad, MTBF, MTTR; tiempo de respuesta promedio/máximo, rendimiento, capacidad, recursos; tiempo de capacitación y estándares GUI; convenciones de código y librerías), reglas de trazabilidad necesidad → característica → requisito → actor → caso de prueba, y las referencias del material.
- Actualizar `README.md`: nueva fila en la tabla de Documentación que agrupa las tres skills bajo "Especificación de requisitos de software" y marcas `[x]` en "Meta 1.5" y "Meta T1.5 Especificación de Requisitos de software".
- No se modifica la skill global `srs-ieee` ni sus copias en `~/.config/opencode` y `~/.claude`.

## Capabilities

### New Capabilities

- `rup-caso-de-uso`: redacción de especificaciones de caso de uso a partir de los ejemplos y reglas del material de la Unidad 1.5.
- `rup-glosario`: extracción y definición de términos del dominio desde el enunciado del problema y los casos de uso.
- `rup-especificacion-suplementaria`: clasificación y redacción de requisitos no funcionales con FURPS y trazabilidad.
- `catalogo-skills`: documento README que enumera las skills de requisitos y el estado de las metas de la materia.

### Modified Capabilities

Ninguna: el proyecto no tiene specs registradas (`openspec list --specs` devuelve vacío).

## Impact

- Archivos: `rup-caso-de-uso/references/`, `rup-glosario/references/`, `rup-especificacion-suplementaria/references/`, sus `SKILL.md` y `README.md`.
- No cambian los contratos JSON ni los validadores `scripts/generar.py`: los ejemplos nuevos son material de referencia y reglas de redacción.
- No se instalan dependencias nuevas; se mantiene la regla de "nada se inventa" y el paso obligatorio por `humanizer`.
- Supuesto registrado: la fila nueva del README es una entrada de agrupación que apunta a las tres skills existentes; no se crea una skill nueva de SRS en este repo.
