# _rup-comun

Código y reglas que comparten `rup-caso-de-uso`, `rup-especificacion-suplementaria`, `rup-glosario` y las skills de diagramas. No es una skill: no tiene `SKILL.md`. Si mueves las skills a otra carpeta, mueve esta con ellas.

- `rup_comun/`: validación del JSON, lint, render, índice y escritura segura.
- `validar_puml.py`: revisa archivos `.puml` contra las reglas de las prácticas, solo con Python.
- `leer_docx.py`: imprime el texto de un `.docx` con sus números de lista, sin LibreOffice.
- `registro-preguntas.md`: cómo guardar las preguntas y respuestas de cada documento.
- `reglas-comunes.md`: fuentes, reglas comunes, conflictos y lo que no se pudo verificar.
- `reglas-diagramas.md`: reglas de escritura de los diagramas, con sus fuentes, conflictos y lo que no se pudo verificar.
- `redaccion-humanizada.md`: cómo usar `humanizer` en estos documentos.

Para ejecutar las pruebas, desde esta carpeta:

```bash
uv run --with pytest --with python-docx --with lxml python -m pytest tests -q -p no:cacheprovider
```
