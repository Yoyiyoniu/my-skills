---
name: ds-prestar-libros-desde-vpd
description: Invierte un archivo `.vpd` de DS <Caso de uso> y genera los diagramas DS/DC `.puml` arrastrables (sin svg, sin un archivo combinado), usando la vista previa PNG cuando el `.vpd` está encriptado sin contraseña. Usar cuando el usuario pida diagramas de secuencias y clases desde un archivo `.vpd`.
---

# DS y DC desde un `.vpd`

Dado un archivo `.vpd`, genera los diagramas `DS <Caso de uso> - <subflujo>.puml` (secuencia) y `DC <Caso de uso>.puml` (clases). Cada diagrama es un archivo `.puml` independiente y arrastrable a PlantUML; no generar svg ni un archivo con más de un `@startuml`.

## Antes de escribir

1. Busca la vista previa `<nombre>.vpd.png` junto al `.vpd`; OCR con tesseract (psm 3 y psm 6). Extrae participantes y mensajes. Lo que no se sabe es `[PENDIENTE: qué falta]`; no inventa.
2. Revisa los participantes con la realización de `rup-diagrama-secuencias`: límites se llaman `GUI<Nombre>`, controles `Control<Nombre>`.

## Genera

- `DS <Caso de uso> - <subflujo>.puml`: `@startuml`, `title DS <Caso de uso>: <Subflujo>`, `hide footbox`, `autonumber`, participantes declarados (actor primero), mensajes del OCR en orden, `@enduml`.
- `DC <Caso de uso>.puml`: `@startuml`, `title DC <Caso de uso>`, `hide circle`, `hide empty members`, clases con estereotipos (`<<boundary>>`, `<<control>>`, `<<entity>>`) y asociaciones `"1" -- "1"`.

## Verifica

- Cada archivo es un `.puml` UTF-8/ASCII con un solo `@startuml` y un `@enduml`.
- Los mensajes del DS coinciden con el OCR de la vista previa.
