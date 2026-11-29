# my-skills

Skills de la materia **Requerimientos y Diseño de Software (RUP)** usadas en el proyecto SGI. Cada skill es un procedimiento reproducible: reglas, ejemplo terminado, plantillas y un validador en `python3` sin dependencias. Se invocan desde OpenCode/Claude con `/<nombre>` o pidiéndolas por su nombre.

## Para qué sirve cada skill

### Documentación

| Skill | Para qué sirve |
|---|---|
| `documento-vision-sgi` | Redactar, rehacer o revisar el Documento de Visión de SGI en `.docx` sobre la plantilla del proyecto, sin inventar datos. |
| `rup-caso-de-uso` | Escribir o revisar una Especificación de Caso de Uso (UCS) en `.docx`: flujo básico, flujos alternos, precondiciones y postcondiciones. |
| `rup-especificacion-suplementaria` | Documentar requisitos no funcionales en `.docx` con patrones EARS y criterios verificables. |
| `rup-glosario` | Crear o ampliar el Glosario en `.odt`, con definiciones por categoría y orden alfabético en español. |
| Especificación de requisitos de software | Cobertura de la Meta 1.5: `rup-caso-de-uso` produce los requisitos funcionales como UCS en `.docx`, `rup-glosario` define los términos en `.odt` y `rup-especificacion-suplementaria` documenta los requisitos no funcionales en `.docx`, con las reglas y ejemplos de la Unidad 1.5. |

### Modelado

| Skill | Para qué sirve |
|---|---|
| `rup-diagrama-dominio` | Obtener el modelo de clases de dominio en `.puml`: clases del problema, relaciones y multiplicidades validadas. |
| `rup-diagrama-secuencias` | Realización de análisis de un caso de uso: `DS` con todos sus flujos en fragmentos `alt` y su `DC`, con límite, control y base de datos. |
| `rup-diagrama-secuencias-diseno` | Realización de diseño: convierte el análisis en `DDS`/`DDC` con firmas Java, entidades del modelo como líneas de vida y clases `<<entity>>`, y la base como `<<database>>`. |
| `rup-diagrama-estados` | Diagramas de estados `.puml` de las clases que cambian de estado: estados, eventos, condiciones y acciones. |
| `rup-diagrama-paquetes` | Diagrama de paquetes `.puml` agrupado por servicio, con notas de clases y dependencias `import`/`access` sin ciclos. |
| `ds-prestar-libros-desde-vpd` | Recuperar los `DS`/`DC` desde un `.vpd` de Design Studio cuando no se puede abrir con contraseña. |

### Apoyo

| Elemento | Para qué sirve |
|---|---|
| `_rup-comun/` | No se invoca directamente: biblioteca compartida de carga de JSON, validación de esquemas, lint de redacción, render PlantUML y cruces entre diagramas. |
| `_rup-comun/auditar_trazabilidad.py` | Audita, solo leyendo, que UCS, modelo de casos de uso, Visión, DS/DC, DDS/DDC, dominio, DE, Glosario y Suplementarias coincidan entre sí. Reglas T0–T10 en su docstring; lo usa el subagente `agrotsa` de SGPM. |
| `paper-search/` | Buscar papers en fuentes académicas y dejar una nota citada; útil para fundar reglas de redacción. |
| `self-clone/` | Entrevistar al usuario y generar un perfil de estilo de código. |

## Cómo usar el framework RUP con IA

La IA no "adivina el RUP": le das **la fuente**, **el artefacto concreto** y **la regla**. Cada skill sigue el mismo orden y conviene pedírselo explícitamente:

1. **Di qué artefacto RUP quieres**, no qué dibujo bonito quieres. «Realización de análisis de *Consultar recibos*», no «haz un diagrama».
2. **Señala la fuente.** Un caso de uso sale del UCS, un diagrama de secuencias del análisis, el diseño del análisis **y** del modelo de dominio. Sin fuente, la skill debe decirlo y no inventar.
3. **Deja que lea en orden** `preguntas-respuestas.md` → `references/negative-prompt.md` → `references/reglas.md` → `references/reglas-escritura.md` → los `.puml` de `assets/`. Ahí están las reglas de la práctica, no en la memoria del modelo.
4. **Pide validación antes de dar por terminado.** Los scripts están en `scripts/`; corrén con `python3` desde la raíz del proyecto.
5. **Responde las preguntas que te haga.** Se guardan en `preguntas-respuestas.md`; una respuesta tuya prevalece sobre cualquier suposición posterior.

### Plantilla de petición

```text
Usa la skill `<nombre>` con esta fuente: `<ruta al JSON/UCS/.puml>`.
Objetivo: <artefacto RUP concreto> en <ruta de salida>.
Reglas: no inventes nada; lo que falte va como [PENDIENTE: qué falta]; pregúntame solo lo que cambie el resultado.
Antes de terminar, corre el validador con python3 y muéstrame los hallazgos con línea, regla y motivo.
```

### Ejemplos

```text
Usa `documento-vision-sgi` para revisar `Documento de Visión SGI v2.2.docx` contra
la entrevista en `docs/rup/fuentes/`. No agregues metas que no estén en la entrevista.
```

```text
Usa `rup-caso-de-uso` para rehacer `UCS Firmar contratos.docx`. Separa el flujo básico
de los alternos y marca [PENDIENTE] lo que el UCS vigente no diga.
```

```text
Usa `rup-diagrama-secuencias-diseno` con `docs/diagramas/fuentes/DDS Consultar recibos.json`.
Las entidades salen de `fuentes.dominio`; no las inventes. Valida el DDS y el DDC juntos
con `validar_puml.py` y dime si queda algún bloqueo DD4 o DD7.
```

### Cómo encadenar las fases

`Documento de Visión` → `UCS` → `Caso de uso (diagrama)` → `Modelo de dominio` → `DS/DC (análisis)` → `Estados` y `Paquetes` → `DDS/DDC (diseño)`. Cada fase consume el artefacto validado de la anterior; si una fase tiene `[PENDIENTE]`, no la des por cerrada.

### Reglas que no cambian

- **Nada se inventa:** toda clase, mensaje, atributo o tipo sale de una fuente o de una respuesta tuya.
- **`[PENDIENTE: ...]` no es un resultado final:** solo se genera borrador con `--borrador`.
- **El registro manda:** `preguntas-respuestas.md` guarda cada pregunta y respuesta; no se vuelve a preguntar lo ya respondido.
- **Nada se instala:** solo `python3` y su biblioteca estándar.
- **El validador habla con línea, regla y motivo:** si no los das, no terminaste.

## Metas y laboratorios

- [x] Meta: 1.3 Documento de visión
- [x] Meta 1.5: Especificación de requisitos de software
- [ ] Meta 1.6 Diseño de interfaces de usuario
- [x] Lab Práctica 4 Especificación de casos de uso
- [x] Lab Práctica 3 Diagrama de caso de uso
- [ ] Lab Práctica 2 Diagrama de actividades
- [ ] Lab Práctica 1 Identificación de necesidades
- [x] Meta T1.3 Documento de visión
- [ ] Meta T1.4 Modelado de negocio-diagrama de actividades
- [x] Meta T1.5 Modelo de Caso de Uso
- [x] Meta T1.5 Especificación de Requisitos de software
- [x] Meta MT1.5 Glosario
- [x] Meta T1.5 Especificaciones Suplementarias
- [x] Práctica Lab 6 Modelo clases de dominio
- [x] Práctica Lab 7 Realización de caso de uso: Diagrama de secuencias y clases
- [x] Practica Lab 8 Realización de caso de uso Diseño: Diagrama de secuencias y clases
- [x] Práctica 9 Laboratorio Diagrama de estados
- [x] Práctica Lab 10 Diagrama de paquetes
- [x] Meta T2.1 Modelo de dominio
- [x] Meta T2.2 Realización casos de uso de análisis: DS y DC
- [x] Meta T2.3 Diagrama de estados
- [x] Meta T2.4 Diagrama de paquetes
- [x] Meta T2.5 Realización de casos de uso: DDS y DDC
