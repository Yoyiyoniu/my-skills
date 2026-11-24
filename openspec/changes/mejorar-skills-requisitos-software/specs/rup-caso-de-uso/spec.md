# Spec Delta

## Purpose

Define la redacción de especificaciones de caso de uso con los ejemplos terminados y las reglas del material de la Unidad 1.5, para que un UCS derivado de una fuente sea reproducible y verificable sin depender de la memoria del modelo.

## ADDED Requirements

### Requirement: Ejemplos terminados del material

La skill SHALL incluir como referencia los dos ejemplos terminados del material: autenticación de usuario con flujo básico, flujo alterno por credenciales inválidas, precondición y postcondición; y mantenimiento de información del docente con subflujos de agregar, modificar y borrar.

#### Scenario: Redactar una autenticación

- **WHEN** el usuario pide un UCS de autenticación con acceso inválido
- **THEN** la skill dispone de un ejemplo con tres pasos básicos, un flujo alterno de nombre y contraseña inválidos con desenlace explícito, y precondición de usuario registrado

#### Scenario: Redactar un CRUD

- **WHEN** el usuario pide un UCS para mantener una entidad
- **THEN** la skill dispone de un ejemplo con subflujos numerados para agregar, modificar y borrar, cada uno con su lista de datos y su confirmación

### Requirement: Subflujos por operación

La skill SHALL numerar los subflujos de un caso de uso CRUD dentro del flujo básico y SHALL tomar la lista de datos de la fuente del usuario, nunca de un ejemplo previo.

#### Scenario: Datos del docente

- **WHEN** el flujo de agregar docente se deriva del material de la Unidad 1.5
- **THEN** los datos solicitados son nombre, apellido, fecha de nacimiento, número de seguro social, categoría y departamento, y el sistema genera un número de empleado consecutivo y único

#### Scenario: Fuente ausente

- **WHEN** el usuario no entregó la lista de datos de la entidad
- **THEN** la skill deja `[PENDIENTE: datos de <entidad>]` en lugar de copiar los campos del ejemplo

### Requirement: Desenlace de flujos alternos

La skill SHALL exigir que todo flujo alterno indique el paso del que sale, la condición que el sistema puede detectar y un único desenlace: regresar al flujo básico o finalizar el caso de uso.

#### Scenario: Docente no encontrado

- **WHEN** el número de docente no existe durante modificar o borrar
- **THEN** el flujo alterno muestra un mensaje de error y permite ingresar otro número o cancelar, terminando el caso de uso

#### Scenario: Cancelación del borrado

- **WHEN** el oficial de registro decide no borrar durante la confirmación
- **THEN** el flujo alterno cancela el borrado y reinicia el flujo básico

### Requirement: Postcondición con éxito y sin cambios

La skill SHALL redactar la postcondición para cubrir ambos resultados: el cambio aplicado cuando el caso de uso fue satisfactorio y el sistema sin cambios cuando no lo fue.

#### Scenario: Postcondición de mantenimiento

- **WHEN** se cierra un caso de uso de mantenimiento de información
- **THEN** la postcondición declara que la información quedó agregada, modificada o borrada, o que el sistema continúa sin cambios

### Requirement: Diferenciación de secciones finales

La skill SHALL mantener separados los requerimientos especiales, las precondiciones, las postcondiciones y las extensiones, y SHALL conservar cada sección aunque no aplique, con la frase fija correspondiente.

#### Scenario: Sin requerimientos especiales ni extensiones

- **WHEN** el caso de uso no tiene requerimientos no funcionales propios ni puntos de extensión
- **THEN** el documento conserva ambas secciones con la frase fija del generador ("No se identificaron … para este caso de uso") y no las fusiona con las precondiciones

### Requirement: Trazabilidad de requisitos funcionales

La skill SHALL permitir derivar requisitos funcionales identificados de los pasos del caso de uso, conservando el vínculo con el actor y con la característica del documento de visión que los origina.

#### Scenario: Requisito numerado

- **WHEN** un paso del flujo se convierte en un requisito funcional identificado
- **THEN** el requisito conserva el texto observable del paso y su origen apunta al caso de uso y a la característica de visión correspondiente
