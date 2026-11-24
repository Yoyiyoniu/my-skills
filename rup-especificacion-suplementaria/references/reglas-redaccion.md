# Reglas de redacción: Especificación Suplementaria

Cómo se escribe cada sentencia. Los ID de fuente (F1, F2...) y su nivel de evidencia están en `../../_rup-comun/reglas-comunes.md`.

| ID | Se escribe así | Fuente |
|---|---|---|
| S1 | Contiene los requisitos que no pertenecen a un caso de uso: reportes, auditoría, seguridad, autenticación, cualidades y restricciones. | F4 |
| S2 | Cada requisito está identificado y etiquetado. | F4 |
| S3 | Una sentencia con uno de los patrones de S4. Un requisito por sentencia. | F13 |
| S5 | Desempeño: tiempos de respuesta concretos. | F4 |
| S6 | Confiabilidad: porcentaje de disponibilidad, MTBF y MTTR. | F4 |
| S7 | Si se usa un término como "crítico", se define. | F4 |
| S8 | Una restricción es una decisión obligatoria de diseño. | F4 |
| S9 | Lo que el sistema hace ante fallos se escribe. Es la omisión más común. | F13 |
| S10 | La medición se decide según el riesgo: un criterio verificable basta y no todo necesita cifra. | F14 |

### S4. Patrones EARS en español

| Tipo | Forma | Ejemplo |
|---|---|---|
| Siempre activo | `El Sistema deberá <respuesta>.` | El Sistema deberá registrar cada inicio de sesión. |
| Por evento | `Cuando <evento>, el Sistema deberá <respuesta>.` | Cuando se registre un pago, el Sistema deberá generar el recibo. |
| Por estado | `Mientras <estado>, el Sistema deberá <respuesta>.` | Mientras exista un cobro vencido, el Sistema deberá mostrar su estado. |
| No deseado | `Si <condición>, entonces el Sistema deberá <respuesta>.` | Si falla el envío del correo, entonces el Sistema deberá registrar el error. |
| Opcional | `Donde <característica>, el Sistema deberá <respuesta>.` | Donde exista firma electrónica, el Sistema deberá guardar la constancia. |

Los ejemplos muestran la forma y no son requisitos de SGP.

### Reglas del material de la Unidad 1.5

Los ejemplos están en `../../_rup-comun/material-unidad-1-5.md` (diapositivas 11 a 21). Ilustran la forma; no son datos del SGI. Los IDs `S#` son locales de esta skill: `rup-diagrama-secuencias` usa `S11..S15` con otro significado, así que cita estas reglas como «S11 (Especificación Suplementaria)» cuando aparezcan junto a reglas de diagramas.

| ID | Se escribe así | Ejemplo de forma | Fuente |
|---|---|---|---|
| S11 | Clasificar los requisitos no funcionales con FURPS: funcionalidad, usabilidad, confiabilidad, desempeño y soportabilidad. Usar los subatributos del material —disponibilidad, MTBF y MTTR; tiempo de respuesta promedio y máximo, rendimiento, capacidad y recursos; tiempo de capacitación y estándares GUI; convenciones, librerías y acceso de mantenimiento— y marcar `[PENDIENTE: <umbral>]` lo que el usuario no dio. | Disponibilidad: porcentaje de tiempo disponible, horas de uso, modo degradado, MTBF y MTTR. | F21, F19 |
| S12 | Las políticas y procesos que rigen al sistema de forma transversal van en funcionalidad, un requisito identificado por política, sin copiar flujos de caso de uso. | "El saldo de una cuenta nunca será negativo." | F19 |
| S13 | Conservar la cadena necesidad → característica del Documento de Visión → requisito funcional o no funcional → actor → casos de prueba. Si falta un eslabón, dejarlo como pendiente sin inventarlo. | `[PENDIENTE: caso de prueba de <característica>]` | F19 |
| S14 | Citar las fuentes del material con sus IDs de `../../_rup-comun/reglas-comunes.md`: ISO/IEC/IEEE 29148:2018 (F19), SWEBOK v4 beta (F20), IEEE Std 610.12-1990 (F18), Subahi 2023 (F22) y Grady y Caswell (F21) para el origen de FURPS. Marcar `[SIN VERIFICAR: Subahi 2023]` porque no hay título ni obra (C5). | FURPS: modelo desarrollado por Hewlett-Packard, documentado por Grady y Caswell (1987). | F18, F19, F20, F21, F22 |

`F21` se usa para la regla S11 y la atribución de S14; `F20` para SWEBOK en S14. No se atribuye FURPS a ISO 29148.
