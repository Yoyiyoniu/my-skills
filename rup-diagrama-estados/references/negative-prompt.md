# Negative prompt: diagrama de estados

Carga este archivo antes de escribir. **Error** = el script no genera. **Aviso** = el script lo señala. **Bloquea** = impide la versión final. **Manual** = lo revisas tú.

```text
NO crees un diagrama para cada clase: solo para las que cambian de estado.
NO inventes estados ni eventos: salen de los documentos o del usuario.
NO mezcles dos clases en un diagrama.
NO confundas un estado con una acción: "Registrando" es acción si no espera nada.
NO dejes una transición sin evento.
NO dejes estados inalcanzables.
NO olvides el estado inicial ni el final.
NO escribas la condición sin evento.
NO escribas un estado con espacios: ConAdeudo, no Con adeudo.
NO uses verbos como eventos: solicitud de renovación, no renovar.
NO escribas acciones sin verbo: generar multa, no multa.
NO repitas evento y condición en dos transiciones del mismo estado.
NO escribas entry o exit sin la barra: entry / registrar fecha.
NO generes sin escribir antes las frases patrón en el registro.
```

| Prohibición | Control | Regla |
|---|---|---|
| Sin estado inicial o final | Error | E4 |
| Transición sin evento | Error | E6 |
| Estado inalcanzable | Error | E9 |
| Estado no definido | Error | Contrato |
| Clase con un solo estado | Error | E1 |
| Estado sin salida | Aviso | E2 |
| Clase que no existe en el dominio | Bloquea | E2 |
| Estado que en realidad es una acción | Manual | E3 |
| Dos clases en un diagrama | Manual | E2 |
| Estado que no está en forma Pascal | Error | T1 |
| Transición mal escrita | Error | T3 |
| Evento y condición repetidos | Error | T7 |
| `entry` o `exit` mal escritos | Error | T8 |
| Estado que parece una acción | Aviso | T1 |
| Evento que no es sustantivo | Aviso | T4 |
| Acción sin verbo en infinitivo | Aviso | T6 |
| Frase patrón sin sentido o condición con efectos | Manual | T2, T5 |

Las reglas T están en `reglas-escritura.md`.
