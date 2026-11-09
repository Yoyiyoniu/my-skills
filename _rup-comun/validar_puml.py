#!/usr/bin/env python3
"""Valida archivos .puml contra las reglas de las prácticas. No los modifica."""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rup_comun import validar_puml  # noqa: E402


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archivos", nargs="+", help="archivos .puml")
    p.add_argument("--tipo", choices=[validar_puml.SECUENCIA, validar_puml.CLASES, validar_puml.ESTADOS],
                   help="tipo de diagrama; por defecto se detecta")
    a = p.parse_args(argv)
    total = 0
    for ruta in a.archivos:
        problemas = validar_puml.analizar(Path(ruta).read_text(encoding="utf-8"), a.tipo)
        print(f"{ruta}: {len(validar_puml.errores(problemas))} errores, {len(validar_puml.avisos(problemas))} avisos")
        for problema in problemas:
            print(f"  {problema.nivel}: {problema}")
        total += len(validar_puml.errores(problemas))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
