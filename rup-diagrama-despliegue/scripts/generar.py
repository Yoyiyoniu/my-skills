#!/usr/bin/env python3
"""Genera el diagrama de despliegue de la práctica 11 en PlantUML. Solo necesita Python."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, puml, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import AVISA, Campo, Hallazgo  # noqa: E402

TIPOS = {"procesador": "processor", "dispositivo": "device", "nodo": "node"}

VISTA_COMPLETA = "completa"
VISTA_GENERAL = "general"
VISTA_COMPONENTES = "componentes"
SUFIJO_COMPONENTES = " - Componentes"

ESQUEMA = {
    "sistema": str,
    "descripcion": str,
    "nodos": [{
        "nombre": str,
        "tipo": str,
        "descripcion": Opcional(str),
        "artefactos": Opcional([{"nombre": str, "descripcion": Opcional(str)}]),
        "componentes": Opcional([{"nombre": str, "descripcion": Opcional(str),
                                  "puertos": Opcional([{"nombre": str, "descripcion": Opcional(str)}])}]),
    }],
    "conectores": Opcional([{"de": str, "a": str, "protocolo": str}]),
    "enlaces": Opcional([{"de": str, "a": str, "etiqueta": Opcional(str)}]),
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
            errores.append(f"Nodo «{n['nombre']}»: el tipo «{n['tipo']}» no es procesador, dispositivo ni nodo (D2)")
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
    conocidos = set(nombres)
    for n in nodos:
        for clave in ("artefactos", "componentes"):
            for item in n.get(clave, []):
                conocidos.add(item["nombre"])
                conocidos.update(p["nombre"] for p in item.get("puertos", []))
    for enlace in c.get("enlaces", []):
        for extremo in (enlace["de"], enlace["a"]):
            if extremo not in conocidos:
                errores.append(f"Enlace {enlace['de']} a {enlace['a']}: «{extremo}» no está declarado")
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


SKINPARAMS = ["skinparam nodesep 20", "skinparam fontSize 10", "skinparam shadowing false",
              "skinparam linetype ortho"]
DISPOSICION = ["!pragma layout smetana", "skinparam ranksep 90", *SKINPARAMS]
DISPOSICION_COMPONENTES = ["!pragma layout smetana", "skinparam ranksep 90", *SKINPARAMS]


def nodos_de_la_vista(c, vista):
    """La vista de componentes conserva nodos con componentes o citados como origen de un enlace."""
    if vista != VISTA_COMPONENTES:
        return c["nodos"]
    origenes = {enlace["de"] for enlace in c.get("enlaces", [])}
    return [n for n in c["nodos"] if n.get("componentes") or n["nombre"] in origenes]


def identificadores(nodos, vista):
    ids = {}
    for n in nodos:
        ids[n["nombre"]] = puml.identificador(n["nombre"])
        if vista != VISTA_COMPONENTES:
            for a in n.get("artefactos", []):
                ids[a["nombre"]] = puml.identificador(a["nombre"])
        for componente in n.get("componentes", []):
            ids[componente["nombre"]] = puml.identificador(componente["nombre"])
            for puerto in componente.get("puertos", []):
                ids[puerto["nombre"]] = puml.identificador(puerto["nombre"])
    return ids


def lineas_nodo(n, ids, vista):
    lineas = [f'node "{n["nombre"]}" as {ids[n["nombre"]]} <<{TIPOS[n["tipo"]]}>> {{']
    if "descripcion" in n:
        lineas.append(f"  ' {n['nombre']}: {n['descripcion']}")
    if vista != VISTA_COMPONENTES:
        for a in n.get("artefactos", []):
            if "descripcion" in a:
                lineas.append(f"  ' {a['nombre']}: {a['descripcion']}")
            lineas.append(f'  artifact "{a["nombre"]}" as {ids[a["nombre"]]} <<artifact>>')
    if vista != VISTA_GENERAL:
        for componente in n.get("componentes", []):
            if "descripcion" in componente:
                lineas.append(f"  ' {componente['nombre']}: {componente['descripcion']}")
            cabecera = (f'  component "{componente["nombre"]}" as '
                        f'{ids[componente["nombre"]]} <<component>>')
            puertos = componente.get("puertos", [])
            if not puertos:
                lineas.append(cabecera)
                continue
            lineas.append(cabecera + " {")
            for puerto in puertos:
                if "descripcion" in puerto:
                    lineas.append(f"    ' {puerto['nombre']}: {puerto['descripcion']}")
                lineas.append(f'    port "{puerto["nombre"]}" as {ids[puerto["nombre"]]}')
            lineas.append("  }")
    lineas += ["}", ""]
    return lineas


def construir(datos):
    c = datos["contenido"]
    vista = datos.get("vista", VISTA_COMPLETA)
    nodos = nodos_de_la_vista(c, vista)
    ids = identificadores(nodos, vista)
    titulo = f"DD {c['sistema']}" + (SUFIJO_COMPONENTES if vista == VISTA_COMPONENTES else "")
    disposicion = DISPOSICION_COMPONENTES if vista == VISTA_COMPONENTES else DISPOSICION
    lineas = ["@startuml", f"title {titulo}", f"' {c['sistema']}: {c['descripcion']}"] + disposicion + [""]
    for n in nodos:
        lineas += lineas_nodo(n, ids, vista)
    if lineas[-1] == "":
        lineas.pop()
    if vista != VISTA_COMPONENTES:
        for d in c.get("conectores", []):
            lineas.append(f"{ids[d['de']]} -- {ids[d['a']]} : {d['protocolo']}")
    if vista != VISTA_GENERAL:
        for enlace in c.get("enlaces", []):
            if enlace["de"] not in ids or enlace["a"] not in ids:
                continue
            linea = f"{ids[enlace['de']]} ..> {ids[enlace['a']]}"
            if "etiqueta" in enlace:
                linea += f" : {enlace['etiqueta']}"
            lineas.append(linea)
    lineas.append("@enduml")
    return [puml.Archivo("docs/diagrama-despliegue", titulo,
                         validar_puml.DESPLIEGUE, "\n".join(lineas) + "\n")]


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos, cruces=cruces,
    construir=construir, seccion_registro=lambda datos: f"DD {datos['contenido']['sistema']}",
)

if __name__ == "__main__":
    sys.exit(diagramas.ejecutar(TIPO))
