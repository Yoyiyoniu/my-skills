#!/usr/bin/env python3
"""Genera el diagrama de estados de una clase en PlantUML. Solo necesita Python."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, puml, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import BLOQUEA, Campo, Hallazgo  # noqa: E402

ESQUEMA = {
    "clase": str,
    "descripcion": str,
    "estados": [{"nombre": str, "entrada": Opcional(str), "salida": Opcional(str)}],
    "inicial": str,
    "evento_inicial": Opcional(str),
    "finales": [str],
    "transiciones": [{"de": str, "a": str, "evento": Opcional(str), "condicion": Opcional(str), "accion": Opcional(str)}],
}


def validar(datos):
    c = datos["contenido"]
    nombres = {e["nombre"] for e in c["estados"]}
    errores = []
    for estado in [c["inicial"], *c["finales"]]:
        if estado not in nombres:
            errores.append(f"contenido: el estado «{estado}» no está definido")
    for t in c["transiciones"]:
        for estado in (t["de"], t["a"]):
            if estado not in nombres:
                errores.append(f"Transición {t['de']} a {t['a']}: el estado «{estado}» no está definido")
    return errores


def campos(datos):
    return [Campo("contenido.descripcion", datos["contenido"]["descripcion"])]


def cruces(datos):
    dominio, hallazgos = diagramas.cargar_fuente(datos, "dominio")
    clase = datos["contenido"]["clase"]
    if dominio and clase not in diagramas.clases_del_dominio(dominio):
        hallazgos.append(Hallazgo("contenido.clase", clase, "P9-CLASE-DOMINIO", "Esa clase no existe en el modelo de dominio.", BLOQUEA))
    return hallazgos


def _etiqueta(t):
    partes = [t["evento"]] if "evento" in t else []
    if "condicion" in t:
        partes.append(f"[{t['condicion']}]")
    if "accion" in t:
        partes.append(f"/ {t['accion']}")
    return f" : {' '.join(partes)}" if partes else ""


def construir(datos):
    c = datos["contenido"]
    ids = {e["nombre"]: puml.identificador(e["nombre"]) for e in c["estados"]}
    lineas = ["@startuml", f"title DE {c['clase']}", "hide empty description", f"' {c['clase']}: {c['descripcion']}", ""]
    for e in c["estados"]:
        nombre = e["nombre"]
        lineas.append(f"state {nombre}" if nombre == ids[nombre] else f'state "{nombre}" as {ids[nombre]}')
        if "entrada" in e:
            lineas.append(f'{ids[e["nombre"]]} : entry / {e["entrada"]}')
        if "salida" in e:
            lineas.append(f'{ids[e["nombre"]]} : exit / {e["salida"]}')
    evento = f" : {c['evento_inicial']}" if "evento_inicial" in c else ""
    lineas += ["", f"[*] --> {ids[c['inicial']]}{evento}"]
    lineas += [f"{ids[t['de']]} --> {ids[t['a']]}{_etiqueta(t)}" for t in c["transiciones"]]
    lineas += [f"{ids[e]} --> [*]" for e in c["finales"]]
    lineas.append("@enduml")
    return [puml.Archivo("docs/diagramas-estados", f"DE {c['clase']}", validar_puml.ESTADOS, "\n".join(lineas) + "\n")]


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos, cruces=cruces,
    construir=construir, seccion_registro=lambda datos: f"DE {datos['contenido']['clase']}",
)

if __name__ == "__main__":
    sys.exit(diagramas.ejecutar(TIPO))
