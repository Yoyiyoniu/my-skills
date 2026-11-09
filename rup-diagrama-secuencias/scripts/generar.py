#!/usr/bin/env python3
"""Genera la realización de un caso de uso en PlantUML: DS por subflujo y DC. Solo necesita Python."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, puml, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import BLOQUEA, Hallazgo  # noqa: E402

TIPOS = {"actor", "externo", "boundary", "control", "entity"}
MENSAJES = {"llamada", "respuesta", "crear", "destruir"}
PRINCIPAL = "principal"
BASE_DE_DATOS = "BaseDeDatos"  # entidad de persistencia: no se exige en el modelo de dominio
MENSAJE = {"de": str, "a": str, "texto": str, "tipo": Opcional(str)}
ESQUEMA = {
    "caso_de_uso": str,
    "participantes": [{"nombre": str, "tipo": str, "objeto": Opcional(str)}],
    "subflujos": [{"nombre": str, "flujo": str, "mensajes": [MENSAJE]}],
    "relaciones": [{"de": str, "a": str, "mult_de": str, "mult_a": str, "nombre": Opcional(str)}],
}


def validar(datos):
    c = datos["contenido"]
    nombres = {p["nombre"] for p in c["participantes"]}
    errores = [] if c["subflujos"] else ["contenido.subflujos: debe tener al menos un subflujo"]
    for i, p in enumerate(c["participantes"]):
        if p["tipo"] not in TIPOS:
            errores.append(f"contenido.participantes[{i}].tipo: «{p['tipo']}» debe ser uno de {', '.join(sorted(TIPOS))}")
    for s in c["subflujos"]:
        if not s["mensajes"]:
            errores.append(f"Subflujo «{s['nombre']}»: debe tener al menos un mensaje")
        for m in s["mensajes"]:
            if m.get("tipo", "llamada") not in MENSAJES:
                errores.append(f"Subflujo «{s['nombre']}»: tipo de mensaje inválido en «{m['texto']}»")
            for extremo in (m["de"], m["a"]):
                if extremo not in nombres:
                    errores.append(f"Subflujo «{s['nombre']}»: el mensaje «{m['texto']}» usa «{extremo}», que no está declarado")
    for r in c["relaciones"]:
        for extremo in (r["de"], r["a"]):
            if extremo not in nombres:
                errores.append(f"Relación {r['de']} - {r['a']}: «{extremo}» no está declarado")
    return errores


def campos(datos):
    return []


def cruces(datos):
    c = datos["contenido"]
    uc, hallazgos = diagramas.cargar_fuente(datos, "caso_de_uso")
    if uc:
        alternos = {f["nombre"] for f in uc["flujos_alternos"]}
        alternos |= {s["nombre"] for f in uc["flujos_alternos"] for s in f.get("subflujos", [])}
        for s in c["subflujos"]:
            if s["flujo"] != PRINCIPAL and s["flujo"] not in alternos:
                hallazgos.append(Hallazgo(f"subflujo {s['nombre']}", s["flujo"], "P7-FLUJO",
                                          "Ese flujo no existe en el caso de uso.", BLOQUEA))
        for p in c["participantes"]:
            if p["tipo"] == "actor" and p["nombre"] not in uc["actores"]:
                hallazgos.append(Hallazgo("contenido.participantes", p["nombre"], "P7-ACTOR",
                                          "Ese actor no existe en el caso de uso.", BLOQUEA))
    dominio, problemas = diagramas.cargar_fuente(datos, "dominio")
    hallazgos += problemas
    if dominio:
        clases = diagramas.clases_del_dominio(dominio)
        for p in c["participantes"]:
            if p["tipo"] == "entity" and p["nombre"] not in clases and p["nombre"] != BASE_DE_DATOS:
                hallazgos.append(Hallazgo("contenido.participantes", p["nombre"], "P7-ENTIDAD-DOMINIO",
                                          "Esa entidad no existe en el modelo de dominio.", BLOQUEA))
    return hallazgos


def _declaracion(p):
    ident = puml.identificador(p["nombre"])
    palabra = "actor" if p["tipo"] == "externo" else p["tipo"]
    visible = f'{p["objeto"]} : {p["nombre"]}' if "objeto" in p else p["nombre"]
    base = f"{palabra} {ident}" if visible == ident else f'{palabra} "{visible}" as {ident}'
    return base + (" <<sistema>>" if p["tipo"] == "externo" else "")


def _mensajes(mensajes, ids):
    lineas = []
    for m in mensajes:
        de, a, tipo = ids[m["de"]], ids[m["a"]], m.get("tipo", "llamada")
        if tipo == "crear":
            lineas += [f"{de} -> {a} : <<create>> {m['texto']}"]
        elif tipo == "destruir":
            lineas += [f"{de} -> {a} : <<destroy>> {m['texto']}", f"destroy {a}"]
        else:
            lineas.append(f"{de} {'-->' if tipo == 'respuesta' else '->'} {a} : {m['texto']}")
    return lineas


def _secuencia(c, subflujo):
    ids = {p["nombre"]: puml.identificador(p["nombre"]) for p in c["participantes"]}
    usados = {x for m in subflujo["mensajes"] for x in (m["de"], m["a"])}
    creados = {}
    for m in subflujo["mensajes"]:
        creados.setdefault(m["a"], m.get("tipo") == "crear")
        creados.setdefault(m["de"], False)
    lineas = ["@startuml", f"title DS {c['caso_de_uso']}: {subflujo['nombre']}", "hide footbox", "autonumber", ""]
    por_nombre = {p["nombre"]: p for p in c["participantes"]}
    lineas += [_declaracion(p) for p in c["participantes"] if p["nombre"] in usados and not creados[p["nombre"]]]
    lineas.append("")
    for m in subflujo["mensajes"]:
        if creados.get(m["a"]) and m.get("tipo") == "crear":
            lineas.append(f"create {_declaracion(por_nombre[m['a']])}")
            creados[m["a"]] = False
        lineas += _mensajes([m], ids)
    lineas.append("@enduml")
    return "\n".join(lineas) + "\n"


def _operaciones(c):
    """M11: cada llamada que recibe una clase, en cualquier subflujo, es una operación suya, sin repetir."""
    tipos = {p["nombre"]: p["tipo"] for p in c["participantes"]}
    operaciones = {}
    for s in c["subflujos"]:
        for m in s["mensajes"]:
            if m.get("tipo", "llamada") in ("llamada", "crear") and "actor" not in (tipos[m["de"]], tipos[m["a"]]):
                lista = operaciones.setdefault(m["a"], [])
                if m["texto"] not in lista:
                    lista.append(m["texto"])
    return operaciones


def _clases(c):
    ids = {p["nombre"]: puml.identificador(p["nombre"]) for p in c["participantes"]}
    operaciones = _operaciones(c)
    lineas = ["@startuml", f"title DC {c['caso_de_uso']}", "hide circle", "hide empty members", ""]
    for p in c["participantes"]:
        if p["tipo"] not in ("boundary", "control", "entity"):
            continue
        propias = operaciones.get(p["nombre"], [])
        if propias:
            lineas += [f"class {ids[p['nombre']]} <<{p['tipo']}>> {{", *[f"  {o}" for o in propias], "}"]
        else:
            lineas.append(f"class {ids[p['nombre']]} <<{p['tipo']}>>")
    lineas.append("")
    for r in c["relaciones"]:
        nombre = f" : {r['nombre']}" if "nombre" in r else ""
        lineas.append(f'{ids[r["de"]]} "{r["mult_de"]}" -- "{r["mult_a"]}" {ids[r["a"]]}{nombre}')
    lineas.append("@enduml")
    return "\n".join(lineas) + "\n"


def construir(datos):
    c = datos["contenido"]
    archivos = [puml.Archivo("docs/diagramas-secuencia", f"DS {c['caso_de_uso']} - {s['nombre']}", validar_puml.SECUENCIA,
                             _secuencia(c, s)) for s in c["subflujos"]]
    archivos.append(puml.Archivo("docs/diagrama-clases", f"DC {c['caso_de_uso']}", validar_puml.CLASES, _clases(c)))
    return archivos


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos, cruces=cruces,
    construir=construir, seccion_registro=lambda datos: f"DS {datos['contenido']['caso_de_uso']}",
)

if __name__ == "__main__":
    sys.exit(diagramas.ejecutar(TIPO))
