# Design

## Context

Las tres skills comparten la misma estructura: `SKILL.md` con un orden de lectura obligatorio, `references/reglas-redaccion.md` con reglas numeradas, `references/guia-secciones.md` con el contrato del JSON, `assets/ejemplo.json`, `assets/plantilla.*` y un validador `scripts/generar.py`. Las fuentes y reglas comunes viven en `_rup-comun/reglas-comunes.md` con IDs `F1..F17` y `C1..C5`; cada skill las cita desde sus propias reglas (`U`, `G`, `S`). El repositorio no tiene specs registradas y el material de la Unidad 1.5 no está en ningún archivo del proyecto: solo existe en el PDF de la usuaria.

Restricciones observadas en el código: el generador de UCS numera los pasos automáticamente desde `flujo_basico` y acepta `subpasos`; los flujos alternos ya exigen `desde_paso` y uno de `regresa_a_paso`/`finaliza`. Cualquier cambio que requiera un campo JSON nuevo implicaría tocar generador, plantilla y ejemplo, así que se evita.

## Goals / Non-Goals

**Goals:**

- Incorporar el material del PDF como fuente citada y ejemplos verificables dentro del patrón existente de `references/`.
- Que cada regla nueva tenga un ID nuevo y una fuente nueva, sin reescribir reglas vigentes.
- Que un lector del README vea la cobertura de la Meta 1.5 y qué skills la producen.

**Non-Goals:**

- No cambiar contratos JSON, plantillas `.docx`/`.odt`, ni `scripts/generar.py`.
- No tocar la skill global `srs-ieee` ni sus copias.
- No incorporar el PDF binario al repo ni transcribirlo completo: solo lo que sustenta una regla o un ejemplo.
- No convertir los ejemplos del material en requisitos del proyecto SGI; son ejemplos de forma.

## Decisions

### 1. Un reference compartido para el material, reglas locales por skill

Se añade `_rup-comun/material-unidad-1-5.md` con la transcripción de los ejemplos (UCS de autenticación, CRUD de docente, requisitos `[SUE-SRS-01..06]`, historia de usuario `PBI-US-01`, cadena de trazabilidad, enunciado del problema y FURPS) y la lista de fuentes del PDF. Cada skill lo añade a su orden de lectura en `SKILL.md`, justo después de `negative-prompt.md`.

Alternativa descartada: copiar los mismos ejemplos en los tres `references/`. Duplica el material y obliga a corregir tres copias si la usuaria corrige el PDF.

Las reglas nuevas sí van en el archivo de reglas de cada skill (`U25+`, `G7+`, `S11+`), porque cada skill consume solo su parte: es donde el agente las lee al redactar.

### 2. Fuentes nuevas en `reglas-comunes.md`

Se añaden `F18..F22` a la tabla de fuentes de `_rup-comun/reglas-comunes.md` con nivel de evidencia, siguiendo el formato existente: `F18` IEEE Std 610.12-1990, `F19` ISO/IEC/IEEE 29148:2018, `F20` SWEBOK v4 beta (2022), `F21` Grady & Caswell (1987), `F22` Subahi (2023). El material es un PDF de clase, así que se marca como evidencia **A** para lo que se leyó y **B** para lo citado dentro del propio material. Las normas de pago siguen sin citarse literalmente, como ya dice `reglas-comunes.md`.

Alternativa descartada: citar el PDF directamente desde cada skill. Rompe el patrón de que toda fuente tenga un ID y un nivel de evidencia revisable.

### 3. Ejemplos como forma, no como contenido del SGI

Los ejemplos se presentan con una nota explícita: ilustran la estructura, no son datos del proyecto. "Docente", "oficial de registro" y los campos del ejemplo solo se usan cuando la fuente del usuario los respalda; si no, se aplica la regla `C4` y queda `[PENDIENTE: ...]`. Esto preserva la regla central "nada se inventa" que ya tienen las tres skills.

### 4. Sin cambios en el contrato JSON ni en el generador

Los subflujos CRUD se documentan como pasos de `flujo_basico` con `subpasos`; la numeración jerárquica de diapositivas (2.2.1.1, 2.2.1.2) es un detalle de presentación del ejemplo, no un campo del JSON. La separación entre "requerimientos especiales" y "extensiones" ya existe en `guia-secciones.md`: solo se refuerza la frase fija cuando no hay contenido.

Alternativa descartada: añadir campos `subflujos_crud` o `extensiones`. Exige cambiar tres generadores, tres ejemplos y tres plantillas para un beneficio puramente visual.

### 5. README: una fila de agrupación, no una skill nueva

La tabla "Documentación" recibe una fila de "Especificación de requisitos de software" que apunta a las tres skills. La lista "Metas y laboratorios" marca `[x]` en "Meta 1.5" y "Meta T1.5 Especificación de Requisitos de software"; el resto de las casillas queda intacto.

Alternativa descartada: crear `srs-ieee` dentro del repo o referenciar la copia global. La usuaria pidió mejorar las tres skills existentes, no incorporar una cuarta.

## Risks / Trade-offs

- **[Ejemplos mal tomados como datos del SGI]** → La nota "ejemplo de forma, no del proyecto" va al inicio del archivo compartido y se repite en cada regla que use campos del ejemplo.
- **[Duplicación de esfuerzo al mantener tres skills]** → El material común vive en un solo archivo; las reglas locales son cortas y apuntan a él.
- **[Evidencia desigual de las fuentes]** → Cada fuente nueva lleva su nivel A/B; las normas de pago no se citan literalmente y se registra la limitación en el archivo compartido.
- **[El PDF se corrige después]** → Como solo se transcriben los fragmentos citados, la corrección se hace en un archivo de texto del repo y no requiere rehacer plantillas.
- **[Cambios que el validador no detecta]** → Los validadores actuales no comprueban las reglas nuevas; la verificación es de lectura (reglas con ID, fuente y ejemplo). No se añaden regex nuevas porque no cambia el contrato del JSON.

## Migration Plan

No hay migración de datos ni despliegue: son cambios de documentación y reglas en el repo. La verificación es ejecutar los tres `generar.py ... --solo-lint` sobre los `assets/ejemplo.json` actuales para confirmar que las reglas nuevas no rompen los documentos existentes, y revisar que el README conserva el resto de las casillas. Si algo falla, se revierte el commit del change; no hay estado externo que restaurar.

## Open Questions

Ninguna que cambie specs o tareas. Queda registrado como supuesto del proposal que la fila del README es una agrupación de las tres skills y no una skill nueva.
