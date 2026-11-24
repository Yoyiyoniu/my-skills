# Reglas: diagrama de paquetes

Fuente: la práctica 10, "Diagrama de paquetes", de Requerimientos y Diseño de Software, UABC (P10). En la tabla, **Literal** quiere decir que lo dice la práctica y **Adaptada**, que es la traducción a PlantUML que usa este proyecto.

| ID | Regla | Fuente |
|---|---|---|
| K1 | Todas las clases del modelo de análisis se incluyen en paquetes. | P10 p. 1, literal |
| K2 | Se agrupan los elementos que dan un mismo servicio. | P10 p. 2, literal |
| K3 | Dentro de un paquete hay alta cohesión: sus elementos están muy relacionados. | P10 p. 2, literal |
| K4 | Los elementos de paquetes distintos colaboran lo menos posible. | P10 p. 2, literal |
| K5 | Cada paquete tiene un nombre que lo distingue de los demás. | P10 p. 2, literal |
| K6 | Cada elemento se marca como público (+), protegido (#) o privado (-). Por defecto es público. | P10 p. 2 y p. 3 paso 3, literal |
| K7 | La importación es una dependencia de un solo sentido con el estereotipo «import». | P10 p. 2, literal |
| K8 | «access» se usa cuando un paquete solo necesita las funciones de otro. | P10 p. 3, literal |
| K9 | Las dependencias entre paquetes se dibujan de forma explícita. | P10 p. 3 paso 4, literal |
| K10 | Un paquete especializado se une a uno general con una generalización. | P10 p. 3 paso 5, literal |
| K11 | Cada dependencia se describe para poder estimar el efecto de un cambio. | P10 p. 3 objetivo C, literal |
| K12 | Se limitan las dependencias. Si un paquete depende demasiado de otros, se reubican sus clases. | P10 p. 3, literal |
| K13 | Cada paquete lleva una nota con la lista de sus clases. | P10 p. 9, "Nota importante", literal |
| K14 | El archivo se llama `Matrícula-DP <Sistema>`. | P10 p. 10, literal |
| K15 | Las dependencias no forman ciclos. | Adaptada de K4 y K12 |
| K16 | Cada clase está en un solo paquete. | Adaptada de K1 |
| K17 | Un sistema externo se dibuja como paquete «sistema externo», fuera del paquete del sistema y sin clases. | Adaptada del ejemplo de P10 p. 5 |

## Cómo agrupar

1. Lee el modelo de dominio y los diagramas de clases de cada caso de uso. Las clases de análisis son las Pantalla, Control y BD (o entidades).
2. Agrupa por servicio (K2). Por ejemplo, todo lo de contratos va en Contratos: la clase de dominio, sus pantallas, sus controles y sus BD.
3. Pantalla y Control suelen ser privadas, porque nadie fuera de su paquete las usa. Las clases de dominio y las BD que usan otros paquetes son públicas.
4. Para cada Control que use una BD de otro paquete, y para cada asociación del dominio que cruce paquetes, hay una dependencia.
5. Si aparece un ciclo, presenta las opciones al usuario: quitar una dirección, mover clases o crear un paquete común. No decidas por tu cuenta.

## «import» o «access»

| Caso | Tipo |
|---|---|
| El paquete usa o se asocia con clases del otro, como un contrato que arrienda un inmueble | `import` |
| El paquete solo pide un servicio, como enviar una notificación o cobrar con una pasarela | `access` |
| El destino es un sistema externo | `access` |

## Notación

| Elemento | PlantUML |
|---|---|
| Sistema | `package "SGI" as SGI { ... }` |
| Paquete | `package "Contratos" as Contratos {` y `}` |
| Nota de clases | `note bottom of Contratos`, una clase por línea con su visibilidad y `end note` |
| Externo | `package "Pasarela de pago" as Pasareladepago <<sistema externo>> {` y `}` |
| Dependencia | `Contratos ..> Inmuebles : <<import>>` |
| Generalización | `PagosEnLinea --\|> Pagos` |

## Contrato del JSON

`assets/ejemplo.json` es el modelo completo.

- `fuentes.dominio` es la ruta al JSON del modelo de dominio. `fuentes.clases` es una lista de rutas o patrones de los `DC *.puml`, relativos a la raíz del repositorio. Con estas fuentes se revisa que estén todas las clases (K1) y que no se haya inventado ninguna.
- `contenido.sistema` y `contenido.descripcion`.
- `contenido.paquetes`: `{ "nombre", "descripcion", "clases": [{ "nombre", "visibilidad", "origen" }] }`. `visibilidad` es `+`, `#` o `-`, y `+` si se omite. `origen` dice de dónde sale la clase, como `dominio` o `DC Firmar contratos`.
- `contenido.externos`: `{ "nombre", "descripcion" }`.
- `contenido.dependencias`: `{ "de", "a", "tipo", "clases" }`. `tipo` es `import` o `access`. `clases` nombra las clases públicas del destino que justifican la dependencia (K11), y se omite cuando el destino es externo.
- `contenido.generalizaciones`: `{ "especifico", "general" }`.

En la nota, las clases se ordenan primero por visibilidad: las públicas (+), luego las protegidas (#) y al final las privadas (-). Dentro de cada visibilidad van primero las de dominio y luego las Pantalla, los Control y las BD, cada grupo en orden alfabético.
