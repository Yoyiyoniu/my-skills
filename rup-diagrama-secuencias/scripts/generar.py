#!/usr/bin/env python3
"""Genera la realización de un caso de uso en PlantUML: diagrama de secuencia con fragmentos y DC. Solo necesita Python."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, puml, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import BLOQUEA, Hallazgo  # noqa: E402

TIPOS = {"actor", "externo", "boundary", "control", "entity", "basedatos"}
MENSAJES = {"llamada", "respuesta", "crear", "destruir"}
FRAGMENTOS = {"alt", "opt", "loop"}
PRINCIPAL = "principal"
BASE_DE_DATOS = "basedatos"  # se dibuja con el cilindro (database) y no se exige en el modelo de dominio
NOMBRES_GENERICOS = {"basededatos", "basedatos", "basesdedatos", "bd", "bds", "db", "dbs", "database", "databases"}
ALIAS = {"boundary": "UI", "control": "CTRL", BASE_DE_DATOS: "BD"}
ESQUEMA = {
    "caso_de_uso": str,
    "numero": Opcional(int),
    "participantes": [{"nombre": str, "tipo": str, "objeto": Opcional(str), "guarda": Opcional([str])}],
    "subflujos": [{"nombre": str, "flujo": str, "mensajes": list}],
    "relaciones": [{"de": str, "a": str, "mult_de": str, "mult_a": str, "nombre": Opcional(str)}],
}


# Recorrido de mensajes y fragmentos

def mensajes_de(elementos):
    """Todos los mensajes de una lista con fragmentos, en orden."""
    for e in elementos:
        if "fragmento" in e:
            for rama in e.get("ramas", []):
                yield from mensajes_de(rama.get("mensajes", []))
        elif "de" in e:  # ref y separador no llevan "de"
            yield e


def refs_de(elementos):
    """Todos los ref a subflujos, también los que van dentro de fragmentos."""
    for e in elementos:
        if "fragmento" in e:
            for rama in e.get("ramas", []):
                yield from refs_de(rama.get("mensajes", []))
        elif "ref" in e:
            yield e


def ramas_de(elementos):
    """Todas las ramas de los fragmentos, también las anidadas."""
    for e in elementos:
        if "fragmento" in e:
            for rama in e.get("ramas", []):
                yield rama
                yield from ramas_de(rama.get("mensajes", []))


def _todos(c):
    return [m for s in c["subflujos"] for m in mensajes_de(s["mensajes"])]


# Validación del JSON

def _validar_elementos(elementos, donde, nombres):
    errores = []
    if not isinstance(elementos, list) or not elementos:
        return [f"{donde}: debe tener al menos un mensaje"]
    for i, e in enumerate(elementos):
        lugar = f"{donde}[{i}]"
        if not isinstance(e, dict):
            errores.append(f"{lugar}: debe ser un mensaje o un fragmento")
        elif "fragmento" in e:
            if e["fragmento"] not in FRAGMENTOS:
                errores.append(f"{lugar}.fragmento: «{e['fragmento']}» debe ser uno de {', '.join(sorted(FRAGMENTOS))}")
            ramas = e.get("ramas")
            if not isinstance(ramas, list) or not ramas:
                errores.append(f"{lugar}.ramas: debe tener al menos una rama")
                continue
            if e["fragmento"] != "alt" and len(ramas) > 1:
                errores.append(f"{lugar}: «{e['fragmento']}» lleva una sola rama")
            for j, rama in enumerate(ramas):
                if not isinstance(rama, dict) or not str(rama.get("condicion", "")).strip():
                    errores.append(f"{lugar}.ramas[{j}].condicion: cada rama necesita su condición")
                    continue
                errores += _validar_elementos(rama.get("mensajes"), f"{lugar}.ramas[{j}].mensajes", nombres)
        elif "ref" in e:
            sobre = e.get("sobre", [])
            if not sobre:
                errores.append(f"{lugar}: el ref a «{e['ref']}» necesita «sobre» con los participantes que cubre")
            errores += [f"{lugar}: el ref a «{e['ref']}» usa «{n}», que no está declarado" for n in sobre if n not in nombres]
        else:
            faltan = [k for k in ("de", "a", "texto") if not str(e.get(k, "")).strip()]
            if faltan:
                errores.append(f"{lugar}: falta {', '.join(faltan)}")
                continue
            if e.get("tipo", "llamada") not in MENSAJES:
                errores.append(f"{lugar}: tipo de mensaje inválido en «{e['texto']}»")
            for extremo in (e["de"], e["a"]):
                if extremo not in nombres:
                    errores.append(f"{lugar}: el mensaje «{e['texto']}» usa «{extremo}», que no está declarado")
    return errores


def validar(datos):
    c = datos["contenido"]
    nombres = {p["nombre"] for p in c["participantes"]}
    errores = [] if c["subflujos"] else ["contenido.subflujos: debe tener al menos un subflujo"]
    for i, p in enumerate(c["participantes"]):
        if p["tipo"] not in TIPOS:
            errores.append(f"contenido.participantes[{i}].tipo: «{p['tipo']}» debe ser uno de {', '.join(sorted(TIPOS))}")
    subflujos = {s["nombre"] for s in c["subflujos"]}
    for s in c["subflujos"]:
        errores += _validar_elementos(s["mensajes"], f"Subflujo «{s['nombre']}»", nombres)
        errores += [f"Subflujo «{s['nombre']}»: el ref a «{r['ref']}» no tiene subflujo con ese nombre"
                    for r in refs_de(s["mensajes"]) if r["ref"] not in subflujos]
    for r in c["relaciones"]:
        for extremo in (r["de"], r["a"]):
            if extremo not in nombres:
                errores.append(f"Relación {r['de']} - {r['a']}: «{extremo}» no está declarado")
    return errores or _validar_bases(c)


def _generico(nombre):
    return "".join(ch for ch in nombre.lower() if ch.isalnum()) in NOMBRES_GENERICOS


def _validar_bases(c):
    """Una sola base para todo el sistema; solo el control o una entidad hablan con ella."""
    tipos = {p["nombre"]: p["tipo"] for p in c["participantes"]}
    bases = [p["nombre"] for p in c["participantes"] if p["tipo"] == BASE_DE_DATOS]
    errores = [f"«{p['nombre']}»: «guarda» ya no se usa, la base única guarda todas las clases"
               for p in c["participantes"] if "guarda" in p]
    if len(bases) > 1:
        errores.append(f"Hay {len(bases)} bases de datos ({', '.join(bases)}): el sistema usa una sola base")
    errores += [f"La base de datos «{b}» tiene un nombre genérico: pregunta al usuario cómo se llama" for b in bases if _generico(b)]
    for m in _todos(c):
        for base, otro in ((m["a"], m["de"]), (m["de"], m["a"])):
            if base in bases and tipos[otro] not in ("control", "entity"):
                errores.append(f"«{otro}» no puede hablar con la base «{base}»: solo el control o una entidad")
    return list(dict.fromkeys(errores))


def terminos_registro(datos):
    """Nombres que deben salir de una respuesta registrada del usuario."""
    return [p["nombre"] for p in datos["contenido"]["participantes"] if p["tipo"] == BASE_DE_DATOS]


def campos(datos):
    return []


# Cruces con el caso de uso y el dominio

def cruces(datos):
    c = datos["contenido"]
    uc, hallazgos = diagramas.cargar_fuente(datos, "caso_de_uso")
    if uc:
        alternos = {f["nombre"] for f in uc["flujos_alternos"]}
        alternos |= {s["nombre"] for f in uc["flujos_alternos"] for s in f.get("subflujos", [])}
        alternos |= {s["nombre"] for s in uc.get("subflujos", [])}
        for s in c["subflujos"]:
            if s["flujo"] != PRINCIPAL and s["flujo"] not in alternos:
                hallazgos.append(Hallazgo(f"subflujo {s['nombre']}", s["flujo"], "P7-FLUJO",
                                          "Ese flujo no existe en el caso de uso.", BLOQUEA))
        ramas = [r for s in c["subflujos"] for r in ramas_de(s["mensajes"]) if r.get("flujo")]
        for r in ramas:
            if r["flujo"] != PRINCIPAL and r["flujo"] not in alternos:
                hallazgos.append(Hallazgo(f"rama {r['condicion']}", r["flujo"], "P7-FLUJO",
                                          "Ese flujo no existe en el caso de uso.", BLOQUEA))
        cubiertos = {r["flujo"] for r in ramas} | {s["flujo"] for s in c["subflujos"]}
        for f in sorted(alternos - cubiertos):
            hallazgos.append(Hallazgo("contenido.subflujos", f, "P7-COBERTURA",
                                      "Ese flujo no aparece en ningún subflujo ni rama del diagrama.", BLOQUEA))
        for p in c["participantes"]:
            if p["tipo"] == "actor" and p["nombre"] not in uc["actores"]:
                hallazgos.append(Hallazgo("contenido.participantes", p["nombre"], "P7-ACTOR",
                                          "Ese actor no existe en el caso de uso.", BLOQUEA))
    dominio, problemas = diagramas.cargar_fuente(datos, "dominio")
    hallazgos += problemas
    if dominio:
        clases = diagramas.clases_del_dominio(dominio)
        for p in c["participantes"]:
            if p["tipo"] == "entity" and p["nombre"] not in clases:
                hallazgos.append(Hallazgo("contenido.participantes", p["nombre"], "P7-ENTIDAD-DOMINIO",
                                          "Esa entidad no existe en el modelo de dominio.", BLOQUEA))
    return hallazgos


# Construcción del .puml

def _ids(c):
    """Alias como la referencia: UI, CTRL y BD si hay uno de su tipo; si no, el identificador del nombre."""
    cuenta = {}
    for p in c["participantes"]:
        cuenta[p["tipo"]] = cuenta.get(p["tipo"], 0) + 1
    return {p["nombre"]: ALIAS[p["tipo"]] if p["tipo"] in ALIAS and cuenta[p["tipo"]] == 1 else puml.identificador(p["nombre"])
            for p in c["participantes"]}


def _visible(p):
    if p["tipo"] == BASE_DE_DATOS:
        # Siglas («BDSGI» → «BD SGI») van como una sola palabra; el resto, separado por mayúscula inicial
        palabras = re.findall(r"[A-ZÁÉÍÓÚÑ]+(?![a-záéíóúñü])|[A-ZÁÉÍÓÚÑ][a-záéíóúñü0-9]*|[a-záéíóúñü0-9]+",
                              re.sub(r"^BD", "", p["nombre"]))
        return " ".join(["BD"] + [w if i == 0 or w.isupper() else w.lower() for i, w in enumerate(palabras)])
    return f'{p["objeto"]} : {p["nombre"]}' if "objeto" in p else p["nombre"]


def _declaracion(p, ident):
    palabra = {"externo": "actor", BASE_DE_DATOS: "database"}.get(p["tipo"], p["tipo"])
    visible = _visible(p)
    base = f"{palabra} {ident}" if visible == ident else f'{palabra} "{visible}" as {ident}'
    return base + (" <<sistema>>" if p["tipo"] == "externo" else "")


def _escribir(elementos, ids, por_nombre, creados, nivel):
    lineas, sangria = [], "  " * nivel
    for e in elementos:
        if "fragmento" in e:
            for j, rama in enumerate(e["ramas"]):
                lineas.append(f"{sangria}{e['fragmento'] if j == 0 else 'else'} {rama['condicion']}")
                lineas += _escribir(rama["mensajes"], ids, por_nombre, creados, nivel + 1)
            lineas.append(f"{sangria}end")
            continue
        if "ref" in e:
            lineas.append(f"{sangria}ref over {', '.join(ids[n] for n in e['sobre'])} : {e['ref']}")
            continue
        if "separador" in e:
            lineas.append(f"{sangria}== {e['separador']} ==")
            continue
        de, a, tipo = ids[e["de"]], ids[e["a"]], e.get("tipo", "llamada")
        if tipo == "crear" and creados.get(e["a"]):
            lineas.append(f"{sangria}create {_declaracion(por_nombre[e['a']], a)}")
            creados[e["a"]] = False
        if tipo == "crear":
            lineas.append(f"{sangria}{de} -> {a} : <<create>> {e['texto']}")
        elif tipo == "destruir":
            lineas += [f"{sangria}{de} -> {a} : <<destroy>> {e['texto']}", f"{sangria}destroy {a}"]
        else:
            lineas.append(f"{sangria}{de} {'-->' if tipo == 'respuesta' else '->'} {a} : {e['texto']}")
    return lineas


def _encabezado(datos, subflujo, unico):
    c = datos["contenido"]
    nombre = ""
    if "numero" in c:
        palabras = [puml.identificador(p) for p in c["caso_de_uso"].split()]
        if subflujo["flujo"] != PRINCIPAL:
            palabras += [puml.identificador(p) for p in subflujo["nombre"].split()]
        nombre = f" DS{c['numero']:02d}_" + "_".join(p for p in palabras if p)
    siglas = datos["proyecto"].get("siglas")
    titulo = f"{siglas} - {c['caso_de_uso']}" if siglas else f"DS {c['caso_de_uso']}"
    if not unico and subflujo["flujo"] != PRINCIPAL:
        titulo += f": {subflujo['nombre']}"
    return [f"@startuml{nombre}", f"title {titulo}", "hide footbox", "autonumber"]


def _secuencia(datos, subflujo, unico):
    c = datos["contenido"]
    ids = _ids(c)
    mensajes = list(mensajes_de(subflujo["mensajes"]))
    usados = {x for m in mensajes for x in (m["de"], m["a"])} | {n for r in refs_de(subflujo["mensajes"]) for n in r["sobre"]}
    creados = {}
    for m in mensajes:
        creados.setdefault(m["a"], m.get("tipo") == "crear")
        creados.setdefault(m["de"], False)
    por_nombre = {p["nombre"]: p for p in c["participantes"]}
    lineas = _encabezado(datos, subflujo, unico)
    iniciador = mensajes[0]["de"] if mensajes else None
    # El actor que inicia va primero y la base al final: sorted es estable y False < True
    lineas += [_declaracion(p, ids[p["nombre"]]) for p in sorted(c["participantes"], key=lambda p: (validar_puml.JERARQUIA[p["tipo"]], p["nombre"] != iniciador))
               if p["nombre"] in usados and not creados.get(p["nombre"])]
    lineas.append("")
    lineas += _escribir(subflujo["mensajes"], ids, por_nombre, creados, 0)
    lineas.append("@enduml")
    return "\n".join(lineas) + "\n"


def _operaciones(c):
    """M11: cada llamada que recibe una clase es una operación suya, sin repetir. Los mensajes a la base no son firmas."""
    tipos = {p["nombre"]: p["tipo"] for p in c["participantes"]}
    operaciones = {}
    for m in _todos(c):
        if (m.get("tipo", "llamada") in ("llamada", "crear") and "actor" not in (tipos[m["de"]], tipos[m["a"]])
                and tipos[m["a"]] != BASE_DE_DATOS):
            lista = operaciones.setdefault(m["a"], [])
            if m["texto"] not in lista:
                lista.append(m["texto"])
    return operaciones


def _clases(c):
    ids = {p["nombre"]: puml.identificador(p["nombre"]) for p in c["participantes"]}
    operaciones = _operaciones(c)
    lineas = ["@startuml", f"title DC {c['caso_de_uso']}", "hide circle", "hide empty members", ""]
    for p in c["participantes"]:
        if p["tipo"] not in ("boundary", "control", "entity", BASE_DE_DATOS):
            continue
        estereotipo = "entity" if p["tipo"] == BASE_DE_DATOS else p["tipo"]
        propias = operaciones.get(p["nombre"], [])
        if propias:
            lineas += [f"class {ids[p['nombre']]} <<{estereotipo}>> {{", *[f"  {o}" for o in propias], "}"]
        else:
            lineas.append(f"class {ids[p['nombre']]} <<{estereotipo}>>")
    lineas.append("")
    for r in c["relaciones"]:
        nombre = f" : {r['nombre']}" if "nombre" in r else ""
        lineas.append(f'{ids[r["de"]]} "{r["mult_de"]}" -- "{r["mult_a"]}" {ids[r["a"]]}{nombre}')
    lineas.append("@enduml")
    return "\n".join(lineas) + "\n"


def _completo(c):
    """Todo el caso en un diagrama: el flujo básico sin sus ref y cada subflujo tras un separador con su nombre."""
    # shortcut: solo se quitan los ref del primer nivel; si un ref va dentro de un fragmento, quitarlo también ahí
    mensajes = [e for s in c["subflujos"] if s["flujo"] == PRINCIPAL for e in s["mensajes"] if "ref" not in e]
    for s in c["subflujos"]:
        if s["flujo"] != PRINCIPAL:
            mensajes += [{"separador": s["nombre"]}, *s["mensajes"]]
    return {"nombre": c["caso_de_uso"], "flujo": PRINCIPAL, "completo": True, "mensajes": mensajes}


def construir(datos):
    c = datos["contenido"]
    unico = len(c["subflujos"]) == 1
    # Con subflujos, el diagrama del caso es el completo; cada subflujo tiene además el suyo
    secuencias = c["subflujos"] if unico else [_completo(c)] + [s for s in c["subflujos"] if s["flujo"] != PRINCIPAL]
    archivos = [puml.Archivo("docs/diagramas-secuencia",
                             f"DS {c['caso_de_uso']}" if unico or s.get("completo")
                             else f"DS {c['caso_de_uso']} - {s['nombre']}",
                             validar_puml.SECUENCIA, _secuencia(datos, s, unico)) for s in secuencias]
    archivos.append(puml.Archivo("docs/diagrama-clases", f"DC {c['caso_de_uso']}", validar_puml.CLASES, _clases(c)))
    return archivos


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos, cruces=cruces,
    construir=construir, seccion_registro=lambda datos: f"DS {datos['contenido']['caso_de_uso']}",
    terminos_registro=terminos_registro,
)

if __name__ == "__main__":
    sys.exit(diagramas.ejecutar(TIPO))
