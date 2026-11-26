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
    p.add_argument("--tipo", choices=[validar_puml.SECUENCIA, validar_puml.CLASES, validar_puml.ESTADOS,
                                             validar_puml.PAQUETES, validar_puml.DESPLIEGUE,
                                             validar_puml.DISENO_SEC, validar_puml.DISENO_CLASES],
                   help="tipo de diagrama; por defecto se detecta")
    a = p.parse_args(argv)
    total = 0
    problemas_archivos = []
    for ruta in a.archivos:
        problemas = validar_puml.analizar(Path(ruta).read_text(encoding="utf-8"), a.tipo)
        problemas_archivos.append((ruta, problemas))
        print(f"{ruta}: {len(validar_puml.errores(problemas))} errores, {len(validar_puml.avisos(problemas))} avisos")
        for problema in problemas:
            print(f"  {problema.nivel}: {problema}")
        total += len(validar_puml.errores(problemas))
    # DD4, DD5 y DD7: coherencia entre un DDS y un DDC dados juntos.
    textos = [(r, Path(r).read_text(encoding="utf-8")) for r, _ in problemas_archivos]
    ds = [t for t in textos if validar_puml.detectar(t[1]) == validar_puml.DISENO_SEC]
    dc = [t for t in textos if validar_puml.detectar(t[1]) == validar_puml.DISENO_CLASES]
    if len(ds) == 1 and len(dc) == 1:
        problemas = (validar_puml.coherencia_diseno(ds[0][1], dc[0][1])
                     + validar_puml.cobertura_entidades_diseno(ds[0][1], dc[0][1]))
        if problemas:
            print(f"Coherencia {ds[0][0]} ↔ {dc[0][0]}")
            for problema in problemas:
                print(f"  {problema.nivel}: {problema}")
            total += len(validar_puml.errores(problemas))
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
