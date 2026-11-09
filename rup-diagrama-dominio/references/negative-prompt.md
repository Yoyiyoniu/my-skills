# Negative prompt: modelo de clases de dominio

Carga este archivo antes de escribir. **Error** = el script no genera. **Aviso** = el script lo señala. **Manual** = lo revisas tú.

```text
NO inventes clases, atributos ni multiplicidades: márcalos [PENDIENTE: ...].
NO copies nombres de tablas ni de código: modela el problema.
NO uses nombres en plural.
NO crees clases de interfaz: Pantalla, Ventana, Formulario, Botón, Menú, GUI.
NO crees una clase para el sistema completo.
NO conviertas atributos en clases: Dirección, Precio, Fecha.
NO conviertas roles en clases si solo cambia el papel que juega la misma entidad.
NO conviertas operaciones en clases: Registro, Consulta, Validación.
NO dejes una asociación sin multiplicidad en sus dos extremos.
NO escribas multiplicidades como "varios" o "muchos".
NO uses agregación fuerte si las partes sobreviven al contenedor.
NO dibujes clases sueltas sin revisar si les falta una relación.
NO escribas una clase con espacios ni en minúscula: Contrato, CantidadDeDinero.
NO dejes un atributo sin tipo: fechaDeInicio : Fecha.
NO nombres un booleano con un adjetivo: esVigente, no vigente.
NO pongas un atributo en plural: foto : Imagen [1..*], no fotos.
NO uses otra clase como tipo de un atributo: dibuja la asociación.
NO escribas una asociación en minúscula ni con sustantivo: Solicita, no solicita ni solicitud.
NO pongas nombre a una agregación o composición.
NO escribas * solo como multiplicidad: usa 0..*.
NO generes sin escribir antes las frases patrón en el registro.
```

| Prohibición | Control | Regla |
|---|---|---|
| Clase de interfaz o de sistema | Error | D12, D13 |
| Relación con clase inexistente | Error | Relaciones |
| Multiplicidad ausente o inválida | Error | Multiplicidad |
| Clase sin descripción | Error | P6 p. 8 |
| Nombre en plural | Aviso | D4 |
| Clase sin relaciones | Aviso | P6 p. 3 |
| Atributo, rol u operación como clase | Manual | D9, D10, D11 |
| Clase redundante o irrelevante | Manual | D7, D8 |
| Clase que no está en forma Pascal | Error | N1 |
| Atributo sin tipo o mal escrito | Error | N3 |
| Booleano sin verbo | Error | N4 |
| Operación mal escrita | Error | N7 |
| Asociación que no está en forma Pascal | Error | N8 |
| Atributo en plural | Aviso | N5 |
| Tipo que no es simple o es otra clase | Aviso | N6 |
| Agregación o composición con nombre | Aviso | N10 |
| Multiplicidad `*` sola | Aviso | N11 |
| Dos asociaciones sin nombre entre las mismas clases | Aviso | N12 |
| Subclase sin miembros propios o con atributos repetidos | Aviso | N13, N14 |
| Frase patrón sin sentido | Manual | N2, N9 |

Las reglas N están en `reglas-escritura.md`.
