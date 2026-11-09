#!/usr/bin/env python3
"""Genera el modelo de clases de dominio en PlantUML. Solo necesita Python."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, puml, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import Campo  # noqa: E402

FLECHAS = {"asociacion": "--", "agregacion": "o--", "composicion": "*--", "generalizacion": "<|--", "dependencia": "..>"}
ESQUEMA = {
    "clases": [{"nombre": str, "descripcion": str, "atributos": Opcional([str]), "operaciones": Opcional([str])}],
    "relaciones": [{"de": str, "a": str, "tipo": str, "mult_de": Opcional(str), "mult_a": Opcional(str), "nombre": Opcional(str)}],
}


def validar(datos):
    c = datos["contenido"]
    errores = [] if c["clases"] else ["contenido.clases: debe tener al menos una clase"]
    for i, clase in enumerate(c["clases"]):
        if not re.fullmatch(r"\w+", clase["nombre"]):
            errores.append(f"contenido.clases[{i}].nombre: «{clase['nombre']}» debe ser una sola palabra")
    for i, r in enumerate(c["relaciones"]):
        if r["tipo"] not in FLECHAS:
            errores.append(f"contenido.relaciones[{i}].tipo: «{r['tipo']}» debe ser uno de {', '.join(FLECHAS)}")
    return errores


def campos(datos):
    return [Campo(f"contenido.clases[{i}].descripcion", c["descripcion"]) for i, c in enumerate(datos["contenido"]["clases"])]


def _relacion(r):
    izquierda = f' "{r["mult_de"]}"' if "mult_de" in r else ""
    derecha = f' "{r["mult_a"]}"' if "mult_a" in r else ""
    nombre = f' : {r["nombre"]}' if "nombre" in r else ""
    return f'{r["de"]}{izquierda} {FLECHAS[r["tipo"]]}{derecha} {r["a"]}{nombre}'


def construir(datos):
    c = datos["contenido"]
    lineas = ["@startuml", f"title Clases dominio {datos['proyecto']['nombre']}", "hide circle", ""]
    for clase in c["clases"]:
        lineas.append(f"' {clase['nombre']}: {clase['descripcion']}")
        lineas.append(f"class {clase['nombre']} {{")
        lineas += [f"  {a}" for a in clase.get("atributos", [])]
        lineas += [f"  {o}" for o in clase.get("operaciones", [])]
        lineas += ["}", ""]
    lineas += [_relacion(r) for r in c["relaciones"]]
    lineas.append("@enduml")
    return [puml.Archivo("docs/diagrama-clases", "Modelo clase dominio", validar_puml.CLASES, "\n".join(lineas) + "\n")]


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos,
    cruces=lambda datos: [], construir=construir, seccion_registro=lambda datos: "Modelo clase dominio",
)

if __name__ == "__main__":
    sys.exit(diagramas.ejecutar(TIPO))
