#!/usr/bin/env python3
"""Genera el diagrama de despliegue de la práctica 11 en PlantUML. Solo necesita Python."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, puml, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import AVISA, Campo, Hallazgo  # noqa: E402

TIPOS = {"procesador": "processor", "dispositivo": "device"}

ESQUEMA = {
    "sistema": str,
    "descripcion": str,
    "nodos": [{
        "nombre": str,
        "tipo": str,
        "descripcion": Opcional(str),
        "artefactos": Opcional([{"nombre": str, "descripcion": Opcional(str)}]),
        "componentes": Opcional([{"nombre": str, "descripcion": Opcional(str)}]),
    }],
    "conectores": Opcional([{"de": str, "a": str, "protocolo": str}]),
}


def validar(datos):
    c = datos["contenido"]
    errores = []
    nodos = c["nodos"]
    nombres = [n["nombre"] for n in nodos]
    if not nodos:
        errores.append("contenido.nodos: debe haber al menos un nodo (D1)")
    for nombre in sorted({n for n in nombres if nombres.count(n) > 1}):
        errores.append(f"El nodo «{nombre}» está repetido")
    for n in nodos:
        if n["tipo"] not in TIPOS:
            errores.append(f"Nodo «{n['nombre']}»: el tipo «{n['tipo']}» no es procesador ni dispositivo (D2)")
        vistos = set()
        for clave, elemento in (("artefactos", "artefacto"), ("componentes", "componente")):
            for item in n.get(clave, []):
                if item["nombre"] in vistos:
                    errores.append(f"Nodo «{n['nombre']}»: el {elemento} «{item['nombre']}» está repetido (D6)")
                vistos.add(item["nombre"])
    for d in c.get("conectores", []):
        etiqueta = f"Conector {d['de']} a {d['a']}"
        for extremo in (d["de"], d["a"]):
            if extremo not in nombres:
                errores.append(f"{etiqueta}: «{extremo}» no es un nodo declarado (D1)")
        if d["de"] == d["a"]:
            errores.append(f"{etiqueta}: un nodo no se conecta consigo mismo")
    return errores


def campos(datos):
    c = datos["contenido"]
    lista = [Campo("contenido.descripcion", c["descripcion"])]
    lista += [Campo(f"contenido.nodos[{i}].descripcion", n["descripcion"])
              for i, n in enumerate(c["nodos"]) if "descripcion" in n]
    return lista


def cruces(datos):
    fuentes = datos.get("fuentes", {})
    if any(fuentes.values()):
        return []
    return [Hallazgo("fuentes", "", "P11-COBERTURA",
                     "Sin fuentes no se comprueba que los nodos y artefactos vengan del usuario.", AVISA)]


def construir(datos):
    c = datos["contenido"]
    ids = {n["nombre"]: puml.identificador(n["nombre"]) for n in c["nodos"]}
    lineas = ["@startuml", f"title DD {c['sistema']}", f"' {c['sistema']}: {c['descripcion']}", ""]
    for n in c["nodos"]:
        lineas.append(f'node "{n["nombre"]}" as {ids[n["nombre"]]} <<{TIPOS[n["tipo"]]}>> {{')
        if "descripcion" in n:
            lineas.append(f"  ' {n['nombre']}: {n['descripcion']}")
        for clave, palabra in (("artefactos", "artifact"), ("componentes", "component")):
            for elemento in n.get(clave, []):
                if "descripcion" in elemento:
                    lineas.append(f"  ' {elemento['nombre']}: {elemento['descripcion']}")
                estereotipo = " <<component>>" if palabra == "component" else ""
                lineas.append(f'  {palabra} "{elemento["nombre"]}" as {puml.identificador(elemento["nombre"])}{estereotipo}')
        lineas += ["}", ""]
    if lineas[-1] == "":
        lineas.pop()
    for d in c.get("conectores", []):
        lineas.append(f"{ids[d['de']]} -- {ids[d['a']]} : {d['protocolo']}")
    lineas.append("@enduml")
    return [puml.Archivo("docs/diagrama-despliegue", f"DD {c['sistema']}",
                         validar_puml.DESPLIEGUE, "\n".join(lineas) + "\n")]


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos, cruces=cruces,
    construir=construir, seccion_registro=lambda datos: f"DD {datos['contenido']['sistema']}",
)

if __name__ == "__main__":
    sys.exit(diagramas.ejecutar(TIPO))
