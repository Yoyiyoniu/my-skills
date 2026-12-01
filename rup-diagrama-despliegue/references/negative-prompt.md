# Negative prompt: diagrama de despliegue

Carga este archivo antes de escribir. Los niveles de control significan:

- **Error:** el script no genera, o el validador informa un error.
- **Bloquea:** impide la versión final.
- **Manual:** lo revisas tú.

```text
NO dejes el diagrama sin nodos.
NO uses un extremo de conector que no sea un nodo declarado.
NO pongas un nodo sin decir si es procesador, dispositivo o nodo.
NO inventes la clasificación: confirma con el usuario si el nodo ejecuta software del sistema o software de control propio.
NO dejes un conector sin protocolo o tipo de conexión.
NO pongas un artefacto fuera del nodo que lo ejecuta.
NO pongas un componente fuera del nodo que lo ejecuta.
NO pongas un puerto fuera del componente que lo ofrece.
NO dejes un enlace con un extremo que no esté declarado.
NO inventes nodos, artefactos ni conectores: salen del usuario o de sus documentos.
NO conviertas los cinco parámetros de calidad en errores del validador: son revisión manual.
NO derives reglas de las páginas 6 a 9: copian otras prácticas.
NO reproduzcas los ejemplos en imagen de las páginas 4 a 8 sin que el usuario los describa.
NO generes imágenes ni pidas al usuario que instale PlantUML, Java o Graphviz.
NO escribas el archivo fuera de docs/diagrama-despliegue.
NO llames al archivo "Deployment" ni omitas el prefijo DD.
```

| Prohibición | Control | Regla |
|---|---|---|
| Diagrama sin nodos | Error | D1 |
| Extremo de conector sin nodo declarado | Error | D1 |
| Nodo sin estereotipo processor, device o node | Error | D2 |
| Clasificación inventada | Manual | D3, D4 |
| Conector sin protocolo | Error | D5 |
| Artefacto sin nodo declarado | Error | D6 |
| Componente sin nodo declarado | Error | D6, D9 |
| Puerto sin componente declarado | Error | D6 |
| Enlace con extremo no declarado | Error | D1 |
| Instancia de artefacto sin instancia de nodo | Manual | D7 |
| Componentes o artefactos no identificados | Manual | D8 |
| Nodo sin artefactos que le correspondan | Manual | D9 |
| Nodo sin relaciones cuando el sistema las tiene | Manual | D10 |
| Nombre de archivo sin DD o sin matrícula inicial | Manual | D11 |
| Nodo sin `<<processor>>`, `<<device>>` o `<<node>>` en el `.puml` | Error | D12 |
| Artefacto fuera del bloque del nodo en el `.puml` | Error | D13 |
| Conector sin `: <protocolo>` en el `.puml` | Error | D14 |
| Parámetros de calidad tratados como error | Manual | D15 |
| Entrega en Visual Paradigm automatizada | Manual | D16 |
| Regla derivada de las pp. 6–9 | Manual | Ver «Lo que no se pudo confirmar» |

Los IDs D3, D4 y D7 a D16 son de revisión manual o del generador, así que el validador no los emite como código. En un `.puml` escrito a mano, los problemas de notación de D12, D13 y D14 se informan con los códigos D2, D6 y D5 respectivamente: son la misma comprobación vista desde el JSON y desde el archivo.
