# Proposal

## Why

Las reglas, ejemplos y diagramas que sustentan la documentación RUP ya existen, pero están repartidos entre los `SKILL.md`, sus `references/`, sus `assets/` y un PDF de la Unidad 1.5; no hay un sitio que los enseñe en secuencia ni que permita ver un `.puml` junto a la explicación que lo produce. Publicar ese material como una guía web navegable, fundada en las fuentes ya citadas por las skills, convierte un conocimiento disperso en un recorrido reproducible.

## What Changes

- Especificar un sitio estático con Astro ubicado en `apps/web/`. **La inicialización del proyecto Astro queda fuera de este change**: el directorio se entrega limpio y el usuario lo inicializa antes de aplicar las tareas.
- Renderizar cada artefacto RUP como una página generada desde contenido `.md` (content collections de Astro), una por documento, navegables en el flujo acordado: Documento de Visión → Diagrama de casos de uso → UCS → Modelo de dominio → Diagramas de secuencias (análisis) → Diagramas de estados → Diagrama de paquetes → Secuencias y clases de diseño (DDS/DDC) → Diagrama de despliegue, con Glosario y Especificación suplementaria como documentos de apoyo de la Meta 1.5. El contenido se publica de forma incremental, un artefacto por iteración, en ese orden.
- Mostrar los diagramas `.puml` dentro de la misma página donde se explican, con render en el navegador y sin requerir Java ni generación de imágenes en el build. La página muestra la imagen del diagrama, nunca su código fuente.
- Mostrar únicamente la metodología de cada artefacto y ejemplos de cómo queda el resultado terminado. No se muestran scripts, comandos, validadores, archivos JSON de entrada ni fragmentos de código.
- Publicar como archivos adjuntos descargables los ejemplos terminados que se usaron para crear las skills: el material de la Unidad 1.5, los `.puml` de referencia y las plantillas o documentos `.docx`/`.odt` con resultado, con su procedencia visible en la página.
- Fundar cada afirmación en las fuentes ya citadas por el repositorio (IEEE Std 610.12-1990, ISO/IEC/IEEE 29148:2018 y el material UABC de la Unidad 1.5); no se busca bibliografía nueva ni se inventan datos de ejemplo.
- **Fuera de alcance:** inicializar Astro, modificar las skills o sus validadores, y ejecutar `paper-search` para incorporar papers nuevos.

## Capabilities

### New Capabilities

- `sitio-documentacion-rup`: publicación de la guía RUP como páginas Astro generadas desde contenido `.md`, con el recorrido secuencial de artefactos y avance incremental de uno por iteración.
- `render-diagramas-puml`: visualización en el navegador de los diagramas `.puml` incrustados en la página que los explica, sin render en tiempo de build.
- `adjuntos-ejemplos-rup`: publicación de los ejemplos terminados usados por las skills como descargas, con procedencia y citas verificables.

### Modified Capabilities

Ninguna: `openspec list --specs` devuelve una lista vacía, así que no hay specs existentes que cambiar.

## Impact

- Ubicación: `apps/web/`, directorio que el usuario deja limpio e inicializa con Astro por su cuenta. Este change solo produce artefactos de planeación.
- Sin cambios en las skills, en los contratos JSON ni en los validadores `scripts/`; esos archivos no se publican ni se muestran en el sitio. Los `.puml` y las plantillas se consumen como ejemplos terminados, no se editan.
- Dependencias previstas: Astro con content collections para `.md`, Tailwind CSS para todo el estilo y un codificador PlantUML en el cliente. No se requiere Java, LibreOffice ni descargas nuevas durante el build.
- Supuesto registrado: el PDF de la Unidad 1.5 y los ejemplos terminados de las skills son los "archivos adjuntos" que deben publicarse; si el usuario quiere adjuntar otros archivos, se ajusta en el apply.
