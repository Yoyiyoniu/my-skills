# Material de la Unidad 1.5: Ingeniería de Requisitos de Software

Transcripción de los fragmentos del PDF de la UABC (Facultad de Ingeniería Mexicali, Dra. María Angélica Astorga Vargas) que sustentan reglas o ejemplos de las skills de requisitos.

**Advertencia:** son ejemplos de forma, no datos del proyecto SGI. Los nombres ("docente", "oficial de registro"), campos y cifras solo se usan si la fuente del usuario los respalda; si no, se aplica `C4` y queda `[PENDIENTE: ...]`.

La procedencia se da por número de diapositiva del PDF original.

## Definición de requisito (diapositiva 2)

- Es una condición o capacidad que necesita un usuario para resolver un problema o lograr un objetivo (IEEE Std 610.12-1990, 2010).
- Es la declaración que traduce o expresa una necesidad, sus restricciones y condiciones asociadas (ISO/IEC/IEEE 29148:2018).
- Los requisitos pueden escribirse en forma de lenguaje natural.

## Cadena de trazabilidad (diapositivas 3, 5 y 13)

`Necesidad` → `Características` → `Documento de visión` → `Requisito de software` (funcional / no funcional) → `Actor` → `Casos de prueba`.

Ejemplo del material: "Inexactitudes en los datos de los docentes" → "Captura ágil y completa de la planta docente" → Documento de visión → "Mantener la información del docente" → Actor → requisito funcional y requisito no funcional, cada uno con sus casos de prueba.

## Enunciado del problema (diapositivas 4 y 6)

| Parte | Contenido del ejemplo |
|---|---|
| El problema | Inexactitudes en los datos de los docentes |
| Afecta | Directivos, Oficial de registro |
| Resultados | Docentes no asignados a cursos |
| Beneficios de una solución | Precisión en asignación de docentes a los cursos; mejora en la presentación de informes con datos correctos de la planta docente |
| Características | Captura ágil y completa de la planta docente; acceso seguro de usuarios con privilegios de acuerdo a su rol |

## Ejemplo de UCS: Autenticar usuario (diapositiva 8)

**1. Autenticar usuario**

- **1.1 Descripción.** Este caso de uso le permite a cualquier usuario autentificarse dentro del Sistema de Inscripción.
- **1.2 Flujos de eventos.**
  - **1.2.1 Flujos Básicos.** Este caso de uso inicia cuando el actor desea autentificarse (iniciar sesión o log on) dentro del Sistema de Inscripción.
    1. El sistema solicita nombre y contraseña.
    2. El actor ingresa su nombre y contraseña.
    3. El sistema valida el nombre y contraseña ingresado y permite el acceso del usuario dentro del sistema.
  - **1.2.2 Flujos Alternos.**
    - **1.2.2.1 Nombre y contraseña inválidos.** Si en el flujo básico, el actor ingresa un nombre y contraseña inválidos, el sistema mostrará un mensaje de error. El actor puede elegir iniciar de nuevo el flujo básico o cancelar la autenticación, en este último punto el caso de uso termina.
- **1.3 Requerimientos especiales.** Ninguno.
- **1.4 Pre-condiciones.** El usuario deberá estar registrado en el sistema.
- **1.5 Post-condiciones.** Si el caso de uso fue satisfactorio, el actor está dentro del sistema. Si no, el estado del sistema continúa sin cambios.
- **1.6 Extensiones.** Ninguna.

La diapositiva acompaña el ejemplo con el esquema clásico: `Start Use Case` → `Basic Flow`, con alternos que regresan al flujo o terminan en `End Use Case`.

## Ejemplo de UCS CRUD: Mantener información del docente (diapositivas 9 y 10)

**2. Mantener información del docente**

- **2.1 Descripción.** Este caso de uso le permite al Oficial de Registro mantener la información del docente en el Sistema de Inscripción.
- **2.2 Flujo de eventos.**
  - **2.2.1 Flujos Básicos.** Este caso de uso inicia cuando el Oficial de Registro desea realizar alguna de las siguientes funcionalidades:
    - Si se seleccionó "Agregar docente", el subflujo 2.2.1.1 es ejecutado.
    - Si se seleccionó "Modificar docente", el subflujo 2.2.1.2 es ejecutado.
    - Si se seleccionó "Borrar docente", el subflujo 2.2.1.3 es ejecutado.

  - **2.2.1.1 Agregar docente**
    1. El sistema requiere la información del docente. Esto incluye: a. Nombre; b. Apellido; c. Fecha de nacimiento; d. Número Seguro Social; e. Categoría; f. Departamento.
    2. El Oficial de Registro proporciona información anteriormente solicitada, el sistema genera y asigna un número consecutivo y único de docente. El docente es agregado al sistema.
    3. El sistema muestra el nuevo número de docente.

  - **2.2.1.2 Modificar al docente**
    1. El sistema requiere se ingrese el número de docente.
    2. El Oficial de Registro ingresa el número de docente. El sistema recupera y muestra la información: nombre, apellido, fecha de nacimiento, número Seguro Social, categoría y departamento.
    3. El Oficial de Registro elige los cambios a la información del docente. Esto incluye cualquier información especificada al agregar al docente.
    4. El Oficial de Registro modifica la información y elige aceptar.
    5. El sistema actualiza el registro del docente.

  - **2.2.1.3 Borrar al docente**
    1. El sistema requiere el número de docente.
    2. El Oficial de Registro ingresa el número de docente. El sistema recupera y muestra la información: nombre, apellido, fecha de nacimiento, número Seguro Social, categoría y departamento.
    3. El sistema solicita la confirmación para borrar la información del docente.
    4. El Oficial de Registro confirma eligiendo aceptar.
    5. El sistema borra la información del docente en el sistema.

  - **2.2.2 Flujos alternativos.**
    - **2.2.2.1 Docente no encontrado.** Si en los subflujos de modificar o borrar a un docente, el número especificado de docente no existe, el sistema desplegará un mensaje de error. El Oficial de Registro podrá entonces ingresar un número diferente de docente o cancelar la operación terminando el caso de uso.
    - **2.2.2.2 Cancelar el borrado.** Si, en el subflujo borrar un docente, el Oficial de Registro decide no borrar al docente, el borrado es cancelado y el flujo básico es reiniciado.
- **2.3 Requerimientos especiales.** Ninguno.
- **2.4 Pre-condiciones.** El Oficial de Registro debe estar autenticado en el sistema antes de que este caso de uso inicie.
- **2.5 Post-condiciones.** Si el caso de uso fue satisfactorio, la información del docente es agregada, modificada o borrada del sistema. De otra manera, el sistema continúa sin cambios.
- **2.6 Extensiones.** Ninguna.

## Requisitos funcionales numerados (diapositiva 11)

Los requisitos funcionales expresan necesidades en términos de funciones o acciones del software en su comportamiento (ISO/IEC/IEEE 29148:2018) y pueden escribirse en lenguaje natural, escenarios de caso de uso, estructuras normativas o historias de usuario.

**2.2.1. Mantener la información de docentes**

- **2.2.1.1 Agregar un docente**
  - `[SUE-SRS-01]` El sistema debe permitir al oficial de registro agregar nuevos docentes.
- **2.2.1.2 Requerimientos para añadir docente**
  - `[SUE-SRS-02]` El sistema debe solicitar nombre, apellido, fecha de nacimiento, número de seguro social, categoría, departamento.
  - `[SUE-SRS-03]` Si algún dato requerido no fue capturado, el sistema debe enviar un mensaje de advertencia campos vacíos.
  - `[SUE-SRS-04]` El sistema debe generar un número de empleado consecutivo y único al docente.
  - `[SUE-SRS-05]` El sistema debe permitir grabar la información del docente.
  - `[SUE-SRS-06]` Si el oficial de registro desea no añadir, el sistema debe permitir al oficial de cancelar y regresar al inicio del flujo.

## Historia de usuario (diapositiva 12)

**PBI Docentes**

`PBI-US-01` Agregar un docente

> Yo como oficial de registro debo agregar docentes para mantener un catálogo de quienes pueden impartir cursos en la universidad.

**Criterios de aceptación**

- `CA01` El sistema debe solicitar nombre, apellido, fecha de nacimiento, número de seguro social, categoría, departamento.
- `CA02` El sistema debe validar que se capturen todos los datos; si un dato queda vacío debe enviar un mensaje de advertencia campos vacíos.
- `CA03` El sistema debe generar un número de empleado consecutivo y único al docente.
- `CA04` El sistema debe permitir grabar la información del docente.
- `CA05` El sistema debe permitir cancelar la operación si el oficial de registro lo requiere.

## Requisitos no funcionales y FURPS (diapositivas 14 a 20)

Los requisitos no funcionales son atributos de calidad del software relacionados con restricciones que especifican requisitos bajo los cuales se requiere que el sistema funcione o las propiedades del sistema representan (confiabilidad, disponibilidad, seguridad, mantenibilidad y portabilidad). Definen **qué tan bien** un sistema realiza las funciones que se supone que debe cumplir (Subahi, 2023; ISO/IEC IEEE 29148:2018).

FURPS es un modelo desarrollado por Hewlett-Packard.

| Categoría | Subatributos del material |
|---|---|
| Funcionalidad | Políticas y procesos observables. Ejemplos del material, no del proyecto: "una cuenta siempre tendrá al menos un cliente como propietario", "el saldo de una cuenta nunca será negativo"; en TCP/IP, "un Puerto podrá existir con cero, una o muchas conexiones asociadas, pero deberá existir una conexión exactamente a un Puerto asociado" y estados aceptables de una Conexión: escuchar, enviado, establecido, cerrando… |
| Usabilidad | Comportamiento en interfaces gráficas; tiempo de capacitación para usuarios normales y avanzados; cumplimiento de estándares de usabilidad e interfaces gráficas. |
| Confiabilidad | Disponibilidad (porcentaje de tiempo, horas de uso, acceso de mantenimiento, operación en modo degradado); MTBF (tiempo promedio antes de fallar, en horas, días, meses o años); MTTR (tiempo permitido fuera de servicio tras un fallo). |
| Desempeño | Tiempo de respuesta por transacción (promedio y máximo); rendimiento (transacciones por segundo); capacidad (clientes o transacciones que el sistema gestiona); uso de recursos (memoria, disco, comunicaciones). |
| Soportabilidad | Requisitos que mejoran el soporte o mantenimiento: estándares de codificación, convenciones de nomenclatura, librerías y acceso de mantenimiento. |

Restricciones sobre tecnología que el material sugiere preguntar: plataforma(s) informática(s), motor(es) de base de datos, precisión de los resultados, rapidez de presentación y número de registros a almacenar.

## Referencias del material (diapositiva 21)

- Grady, Robert; Caswell, Deborah (1987). *Software Metrics: Establishing a Company-wide Program*. Prentice Hall, pp. 159. ISBN 0-13-821844-7.
- IEEE-CS. *The Guide to the Software Engineering Body of Knowledge (SWEBOK)*, versión 4 Beta, IEEE Computer Society (2022).
- IEEE Standard Glossary of Software Engineering Terminology (1990).
- ISO/IEC/IEEE 29148, *Systems and Software Engineering — Life Cycle Processes — Requirements Engineering*, 7 de septiembre de 2018, pp. 1-104.
- Subahi, con año 2023 en el cuerpo de la diapositiva 14 como respaldo de la definición de requisito no funcional; la diapositiva 21 de referencias no da título ni obra. Se trata como fuente **B** y se marca `[SIN VERIFICAR: Subahi 2023]` al citarla (regla C5).
