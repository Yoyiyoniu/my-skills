# Reglas de escritura: diagrama de estados

Cómo se escribe cada estado, evento y acción. Las fuentes, su nivel de evidencia y los conflictos entre ellas están en `../../_rup-comun/reglas-diagramas.md`. Si una regla choca con la práctica P9, manda la práctica.

**Error** = el script no genera. **Aviso** = el script lo señala. **Manual** = lo revisas tú con la frase patrón.

| ID | Elemento | Se escribe así | Ejemplo | Fuente | Control |
|---|---|---|---|---|---|
| T1 | Estado | Adjetivo o complemento nominal, en forma Pascal | `Vigente`, `ConAdeudo` | F1 G10f | Error |
| T2 | Frase del estado | "[Un/Una] <clase> [es/está] <estado>" tiene sentido | Un contrato está vigente | F1 G10s | Manual |
| T3 | Transición | `evento [condición] / acción` | | F3 p. 331 | Error |
| T4 | Evento | Sustantivo, en minúsculas y con espacios | `solicitud de baja` | P9 p. 2, F1 G6f | Aviso |
| T5 | Condición | Expresión verdadera o falsa, sin efectos | `[creditos = total]` | P9 p. 2, F3 cl. 14 | Manual |
| T6 | Acción | Verbo en infinitivo | `generar multa` | F5 | Aviso |
| T7 | Eventos iguales | Dos transiciones de un estado con el mismo evento llevan condiciones distintas | | F5 | Error |
| T8 | Acciones de estado | `entry / acción` y `exit / acción` | | F3 p. 320 | Error |

## Cómo se aplican

- **Estados** (T1): `ConAdeudo`, no `Con adeudo`. El nombre visible y el identificador coinciden, así que el generador escribe `state ConAdeudo`, sin alias. Un estado que termina en `-ar`, `-er` o `-ir`, como `Registrar`, da aviso: suele ser una acción.
- **Eventos** (T4): sustantivos como `solicitud de renovación` o `vencimiento del plazo`, no `renovar` ni `vence el plazo`. El script avisa si el evento empieza por un infinitivo o por mayúscula. No reconoce todos los verbos conjugados, así que revisa también los que no avisan.
- **Acciones** (T6): empiezan por un infinitivo, como `generar multa`. Valen igual en transiciones y en `entry` o `exit`.
- **Condiciones** (T5 y T7): entre corchetes y sin efectos. Si un estado tiene dos transiciones con el mismo evento, cada una lleva una condición distinta.

## Frases patrón

Antes de generar, escribe en la sección `## DE <Clase>` del registro una frase por estado (T2):

```markdown
### Frases patrón

- Un préstamo está activo.
- Un préstamo está con adeudo.
```

Si una frase no tiene sentido, como "un préstamo está registrar", corrige el nombre o pregunta al usuario antes de generar.
