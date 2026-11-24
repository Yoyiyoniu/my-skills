# Spec Delta

## Purpose

Define cómo la especificación suplementaria clasifica y redacta los requisitos no funcionales con FURPS y los vincula a las características del documento de visión, para que cada cualidad del sistema tenga un criterio verificable y un origen.

## ADDED Requirements

### Requirement: Clasificación FURPS

La skill SHALL clasificar los requisitos no funcionales en las cinco categorías FURPS —funcionalidad, usabilidad, confiabilidad, desempeño y soportabilidad— y SHALL ofrecer los subatributos concretos del material para cada una.

#### Scenario: Confiabilidad medible

- **WHEN** el usuario pide documentar disponibilidad del sistema
- **THEN** la skill ofrece porcentaje de tiempo disponible, horas de uso, acceso de mantenimiento, operación degradada, MTBF y MTTR, y marca los valores no dados como `[PENDIENTE: <umbral>]`

#### Scenario: Desempeño medible

- **WHEN** el usuario pide documentar desempeño
- **THEN** la skill ofrece tiempo de respuesta promedio y máximo, transacciones por segundo, capacidad de registros o clientes, y uso de memoria, disco y comunicaciones

#### Scenario: Usabilidad y soportabilidad

- **WHEN** el usuario pide documentar usabilidad o soporte
- **THEN** la skill ofrece tiempo de capacitación, estándares GUI, convenciones de nomenclatura, estándares de codificación, librerías y acceso de mantenimiento

### Requirement: Políticas funcionales transversales

La skill SHALL registrar en funcionalidad las políticas y procesos que rigen al sistema de forma transversal, sin copiar flujos de casos de uso, y SHALL citar esos casos de uso por su nombre.

#### Scenario: Política bancaria

- **WHEN** el sistema debe exigir que una cuenta tenga al menos un propietario y que el saldo nunca sea negativo
- **THEN** la skill escribe dos requisitos identificados, uno por política, y no los mezcla con el flujo de un caso de uso

#### Scenario: Política de protocolo

- **WHEN** se documenta una política de conexiones de un protocolo
- **THEN** la skill describe la regla observable sobre puertos, conexiones y estados aceptables, y la separa de los requisitos de desempeño

### Requirement: Trazabilidad de requisitos

La skill SHALL conservar la cadena necesidad → característica del documento de visión → requisito funcional o no funcional → actor → casos de prueba, y SHALL dejar marcado como pendiente todo eslabón que el usuario no proporcionó.

#### Scenario: Característica sin caso de prueba

- **WHEN** una característica del documento de visión se convierte en requisito pero no se dio su caso de prueba
- **THEN** la skill registra `[PENDIENTE: caso de prueba de <característica>]` y lo incluye en la lista final de pendientes

#### Scenario: Requisito sin actor

- **WHEN** un requisito no funcional no se asocia a ningún actor
- **THEN** la skill no inventa un actor y deja el eslabón como pendiente

### Requirement: Criterios verificables y umbrales

La skill SHALL expresar cada requisito con un patrón EARS en español y SHALL exigir que todo umbral numérico provenga del usuario; si no, lo deja como pendiente en lugar de proponer una cifra.

#### Scenario: Umbral ausente

- **WHEN** el usuario pide "respuesta rápida" sin dar un tiempo
- **THEN** la skill conserva la intención, marca el requisito como no verificable todavía y pide el criterio medible en los pendientes

#### Scenario: Fallo de envío

- **WHEN** una operación puede fallar
- **THEN** la skill incluye un requisito con el patrón "Si <condición>, entonces el Sistema deberá <respuesta>"

### Requirement: Fuentes del material

La skill SHALL citar como fuentes verificables del material ISO/IEC/IEEE 29148:2018, IEEE Standard Glossary of Software Engineering Terminology (1990), SWEBOK v4 beta (2022) y Grady & Caswell (1987) para el origen de FURPS, y SHALL remitir a `../../_rup-comun/reglas-comunes.md` antes de citarlas.

#### Scenario: Origen de FURPS

- **WHEN** se explica el origen de la clasificación FURPS
- **THEN** la cita apunta a Grady y Caswell, Software Metrics (1987), y no atribuye el modelo a ISO 29148

#### Scenario: Fuente no verificada

- **WHEN** una referencia no aparece en `reglas-comunes.md` como verificada
- **THEN** la skill la marca como `[SIN VERIFICAR]` y no la incluye en la sección Referencias como fuente firme
