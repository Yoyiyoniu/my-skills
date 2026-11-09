# Reglas de escritura: modelo de clases de dominio

Cómo se escribe cada elemento. Las fuentes, su nivel de evidencia y los conflictos entre ellas están en `../../_rup-comun/reglas-diagramas.md`. Si una regla choca con la práctica P6, manda la práctica.

**Error** = el script no genera. **Aviso** = el script lo señala. **Manual** = lo revisas tú con la frase patrón.

| ID | Elemento | Se escribe así | Ejemplo | Fuente | Control |
|---|---|---|---|---|---|
| N1 | Clase | Sustantivo contable y singular, en forma Pascal y sin espacios | `CantidadDeDinero` | F1 G1f | Error |
| N2 | Frase de la clase | "Una instancia de este tipo de entidad es [un/una] <nombre>" tiene sentido | Una instancia es un contrato | F1 G1s | Manual |
| N3 | Atributo | `nombre : Tipo` o `nombre : Tipo [min..max]`; sustantivo singular en forma Camel | `fechaDeInicio : Fecha` | F1 G2f, F3 p. 113 | Error |
| N4 | Atributo booleano | Empieza por un verbo en tercera persona, en forma Camel | `esVigente : Booleano` | F1 G2'f | Error |
| N5 | Atributo de varios valores | El nombre sigue en singular; la multiplicidad indica la cantidad | `foto : Imagen [1..*]` | F1 G2f | Aviso |
| N6 | Tipo del atributo | Forma Pascal y simple; una relación con otra clase es una asociación | `precio : Dinero` | F1 G1f, F6 | Aviso |
| N7 | Operación | `nombre(parametros)` o `nombre(parametros) : Tipo`; verbo en infinitivo, forma Camel | `renovar(fecha : Fecha)` | F3 p. 117, F5 | Error |
| N8 | Asociación | Verbo en tercera persona del singular, en forma Pascal | `Solicita` | F1 G3fa | Error |
| N9 | Frase de la asociación | "[Un/Una] <clase> <verbo> <multiplicidad> <clase>" tiene sentido | Un usuario solicita cero o más préstamos | F1 G3sa | Manual |
| N10 | Agregación y composición | Sin nombre: ya tienen uno predefinido | | F1 sec. 4.1 | Aviso |
| N11 | Multiplicidad | Rango `min..max`; evita `*` solo | `0..*` | F3 p. 35, F5 | Aviso |
| N12 | Dos asociaciones entre las mismas clases | Cada una lleva nombre propio | | F5 | Aviso |
| N13 | Subclase | Se distingue de su padre: al menos un atributo u operación | | F4 | Aviso |
| N14 | Atributo repetido | No se repite en una subclase | | F4 | Aviso |

## Formas

- **Pascal:** cada palabra con mayúscula inicial y sin espacios: `CantidadDeDinero`.
- **Camel:** igual, pero la primera palabra en minúscula: `fechaDeInicio`.
- **Acrónimos:** dos letras en mayúsculas (`LectorDeCD`); tres o más, solo la inicial (`DocumentoXml`).
- **Tipos conceptuales:** `Texto`, `Entero`, `Decimal`, `Dinero`, `Fecha`, `Hora`, `Booleano`, `Imagen`. Si no se conoce el tipo, escribe `[PENDIENTE: tipo de <atributo>]`.
- **Booleanos:** empiezan por `es`, `esta`, `tiene`, `puede`, `debe` u otro verbo en tercera persona. El script reconoce una lista de verbos. Si avisa de uno correcto, anótalo en el registro.

## Frases patrón

Antes de generar, escribe en la sección `## Modelo clase dominio` del registro una frase por clase (N2) y una por asociación (N9):

```markdown
### Frases patrón

- Una instancia de este tipo de entidad es un contrato.
- Un arrendatario firma uno o más contratos.
```

Si una frase no tiene sentido, corrige el nombre o pregunta al usuario antes de generar. El script comprueba la forma, pero no el significado.
