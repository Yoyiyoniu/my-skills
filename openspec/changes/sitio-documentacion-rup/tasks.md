# Tasks

## 1. Precondición y estilo base

- [x] 1.1 Verificar que el usuario haya inicializado el proyecto Astro en `apps/web/` y que no haya cambios en las skills: comprobar que existen `apps/web/package.json` y `apps/web/astro.config.*`, y que `git status` no muestra archivos modificados fuera de este change; si falta la inicialización, detenerse y pedirla.
- [x] 1.2 Configurar Tailwind CSS en el proyecto de `apps/web/` y verificar que la página de prueba aplica clases utilitarias y que no se crearon hojas de estilo artesanales ni estilos en línea.

## 2. Iteración 1: base del sitio y Documento de Visión

- [x] 2.1 Crear el manifiesto del recorrido RUP en `apps/web/` con el orden acordado — Documento de Visión, Diagrama de casos de uso, UCS, Modelo de dominio, Secuencias de análisis, Estados, Paquetes, Secuencias y clases de diseño, Despliegue, Glosario, Especificación suplementaria — y verificar que los 11 artefactos estén presentes en ese orden.
- [x] 2.2 Definir la colección de contenido con esquema de metadatos (identificador del artefacto, título, fuentes, diagramas, adjuntos) y verificar que un Markdown de prueba con esos campos pase la validación del esquema.
- [x] 2.3 Implementar la ruta dinámica única y la navegación derivada del manifiesto, filtrada por los artefactos con contenido publicado, y verificar que el build sirva la página del Documento de Visión sin enlaces a artefactos aún no publicados.
- [x] 2.4 Crear el archivo de fuentes con IEEE Std 610.12-1990, ISO/IEC/IEEE 29148:2018 y el material UABC de la Unidad 1.5 por diapositiva, y verificar que todos los identificadores citados desde el contenido resuelvan a una entrada.
- [x] 2.5 Implementar el render de `.puml` en el navegador con endpoint configurable y fallback que muestre un aviso ante error o falta de conexión, y verificar que el diagrama se vea como imagen con el servicio disponible y que, al forzar un fallo, la metodología siga legible sin que aparezca código en la página.
- [x] 2.6 Implementar el componente de adjuntos: copiar solo los ejemplos terminados de las skills al directorio público sin editarlos, excluyendo `ejemplo.json`, scripts y registros internos, y mostrar ficha con ruta de origen, skill que lo usa y fuente; verificar con `cmp` que cada copia es idéntica al original y que los enlaces de descarga responden.
- [x] 2.7 Redactar el Markdown del Documento de Visión con la metodología, un ejemplo del resultado terminado, sus citas y su adjunto, y verificar que la página publicada no muestra scripts, comandos ni JSON y que la descarga funciona.

## 3. Iteración 2: Diagrama de casos de uso

- [x] 3.1 Publicar el diagrama de casos de uso con su Markdown y un ejemplo terminado redactado en Markdown, y verificar que, al no existir un `.puml` de ejemplo en el repo, la página marque el diagrama como pendiente sin inventarlo, no muestre JSON ni código y no presente enlaces rotos.

## 4. Iteración 3: Especificación de Caso de Uso

- [x] 4.1 Publicar el UCS con su Markdown, los ejemplos terminados "Autenticar usuario" y "Mantener información del docente" del material de la Unidad 1.5 y la plantilla `.docx`, y verificar que la página muestre flujo básico y alternos, la advertencia de ejemplo de forma y la descarga de la plantilla.

## 5. Iteración 4: Modelo de dominio

- [x] 5.1 Publicar el modelo de dominio con su Markdown y un ejemplo terminado redactado en Markdown, y verificar que la página explique clases, relaciones y multiplicidades, sin publicar el `ejemplo.json` ni mostrarlo como texto, y marque el diagrama como pendiente por no existir `.puml` de ejemplo.

## 6. Iteración 5: Secuencias de análisis

- [x] 6.1 Publicar la realización de análisis con su Markdown, un ejemplo terminado y el `referencia.puml` de `rup-diagrama-secuencias/assets/` como adjunto, y verificar que el diagrama se vea renderizado sin mostrar su código, que los fragmentos `alt` se mencionen en el texto y que el `ejemplo.json` no aparezca en la página.

## 7. Iteración 6: Diagrama de estados

- [x] 7.1 Publicar el diagrama de estados con su Markdown y un ejemplo terminado redactado en Markdown, y verificar que la página explique estados, eventos, condiciones y acciones, sin publicar ni mostrar el `ejemplo.json`, y marque el diagrama como pendiente por no existir `.puml` de ejemplo.

## 8. Iteración 7: Diagrama de paquetes

- [x] 8.1 Publicar el diagrama de paquetes con su Markdown y un ejemplo terminado redactado en Markdown, y verificar que la página explique la agrupación por servicio y las dependencias sin ciclos, sin publicar ni mostrar el `ejemplo.json`, y marque el diagrama como pendiente por no existir `.puml` de ejemplo.

## 9. Iteración 8: Secuencias y clases de diseño

- [x] 9.1 Publicar la realización de diseño con su Markdown, un ejemplo terminado y `referencia-DDS.puml` y `referencia-DDC.puml` de `rup-diagrama-secuencias-diseno/assets/` como adjuntos, y verificar que ambos diagramas se vean renderizados en sus secciones sin mostrar código, que no se publique el `ejemplo.json` ni el registro interno de preguntas y respuestas.

## 10. Iteración 9: Diagrama de despliegue

- [x] 10.1 Publicar el diagrama de despliegue con su Markdown y el PDF `2026-2 Practica11 RDYS Diagrama despliegue.pdf` como adjunto, y verificar que el PDF se descargue íntegro, que el `ejemplo.json` no se publique ni se muestre y que la página marque el `.puml` como pendiente por no existir en el repo.

## 11. Documentos de apoyo de la Meta 1.5

- [x] 11.1 Publicar el Glosario con su Markdown y la plantilla `.odt` como adjunto, y verificar que la página muestre las definiciones por categoría y en orden alfabético, ofrezca la plantilla como descarga y no publique ni muestre el `ejemplo.json`.
- [x] 11.2 Publicar la Especificación suplementaria con su Markdown y la plantilla `.docx` como adjunto, y verificar que la página muestre la clasificación FURPS con criterios verificables, la advertencia de que los datos son de ejemplo y la ausencia del `ejemplo.json`.

## 12. Verificación de integración

- [x] 12.1 Recorrer el sitio completo en el orden del manifiesto y verificar que las 11 páginas carguen, que los enlaces anterior/siguiente correspondan solo a artefactos publicados y que no haya enlaces rotos.
- [x] 12.2 Verificar en el sitio construido que los tres `.puml` existentes se muestran como imágenes en sus páginas, que ningún código aparece en pantalla y que forzar un fallo del servicio de render solo muestra un aviso sin impedir leer la metodología.
- [x] 12.3 Verificar que todos los adjuntos publicados son idénticos a sus originales en las carpetas de skills, que cada ficha muestra procedencia, fuente y la advertencia de ejemplo de forma, y que no hay scripts, comandos ni `ejemplo.json` visibles ni descargables.
