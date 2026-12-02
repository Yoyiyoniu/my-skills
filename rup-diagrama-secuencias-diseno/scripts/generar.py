#!/usr/bin/env python3
"""Genera la realización de casos de uso de diseño en PlantUML (práctica 8): DDS y DDC con firmas Java. Solo necesita Python."""
import argparse
import json
import re
import sys
import tempfile
import unicodedata
from copy import deepcopy
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, entrada, puml, salida, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import AVISA, BLOQUEA, Hallazgo  # noqa: E402
from rup_comun.render import ErrorGeneracion  # noqa: E402

TIPOS = {"actor", "externo", "boundary", "control", "entity", "basedatos"}
MENSAJES = {"llamada", "respuesta", "crear", "destruir"}
FRAGMENTOS = {"alt", "opt", "loop"}
PRINCIPAL = "principal"
BASE_DE_DATOS = "basedatos"
NOMBRES_GENERICOS = {"basededatos", "basedatos", "basesdedatos", "bd", "bds", "db", "dbs", "database", "databases"}
ALIAS = {"boundary": "UI", "control": "CTRL", BASE_DE_DATOS: "BD"}
VISIBILIDADES = {"+", "-", "#"}
FIRMA_JAVA = re.compile(r"^[a-záéíóúñü][A-Za-zÁÉÍÓÚÑÜáéíóúñü0-9]*\s*\(.*\)$")
CAMEL = re.compile(r"^[a-záéíóúñü][A-Za-zÁÉÍÓÚÑÜáéíóúñü0-9]*$")
PASCAL = re.compile(r"^[A-ZÁÉÍÓÚÑÜ][A-Za-zÁÉÍÓÚÑÜáéíóúñü0-9]*$")
MULTIPLICIDAD = re.compile(r"^(\*|\d+(\.\.(\d+|\*))?)(\s*,\s*(\*|\d+(\.\.(\d+|\*))?))*$")
ESQUEMA = {
    "caso_de_uso": str,
    "numero": Opcional(int),
    "participantes": [{"nombre": str, "tipo": str, "objeto": Opcional(str), "guarda": Opcional([str])}],
    "subflujos": [{"nombre": str, "flujo": str, "mensajes": list}],
    "relaciones": [{"de": str, "a": str, "mult_de": str, "mult_a": str, "nombre": Opcional(str)}],
    "clases": [{"nombre": str,
                "metodos": [{"visibilidad": Opcional(str), "firma": str}],
                "atributos": Opcional([{"nombre": str, "tipo": str, "multiplicidad": Opcional(str)}])}],
    "entidades": Opcional([{"nombre": str,
                            "atributos": Opcional([{"nombre": str, "tipo": str,
                                                   "multiplicidad": Opcional(str)}])}]),
}


# Recorrido de mensajes y fragmentos

def mensajes_de(elementos):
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
    for e in elementos:
        if "fragmento" in e:
            for rama in e.get("ramas", []):
                yield rama
                yield from ramas_de(rama.get("mensajes", []))


def _todos(c):
    return [m for s in c["subflujos"] for m in mensajes_de(s["mensajes"])]


def _norm_firma(texto):
    return re.sub(r"\s+", "", texto)


# Validación del JSON

def _validar_elementos(elementos, donde, nombres, tipos):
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
                errores += _validar_elementos(rama.get("mensajes"), f"{lugar}.ramas[{j}].mensajes", nombres, tipos)
        elif "ref" in e:
            sobre = e.get("sobre", [])
            if not sobre:
                errores.append(f"{lugar}: el ref a «{e['ref']}» necesita «sobre» con los participantes que cubre")
            errores += [f"{lugar}: el ref a «{e['ref']}» usa «{n}», que no está declarado" for n in sobre if n not in nombres]
        else:
            texto = str(e.get("texto", "")).strip()
            firma = str(e.get("firma", "")).strip()
            if bool(texto) == bool(firma):
                errores.append(f"{lugar}: lleva {'texto y firma' if texto else 'ni texto ni firma'}: entre objetos usa "
                               "«firma» (Java); con un actor y en las respuestas, «texto»")
                continue
            if e.get("tipo", "llamada") not in MENSAJES:
                errores.append(f"{lugar}: tipo de mensaje inválido")
                continue
            for extremo in (e["de"], e["a"]):
                if extremo not in nombres:
                    errores.append(f"{lugar}: usa «{extremo}», que no está declarado")
            if extremos_con_actor(e, tipos):
                if firma:
                    errores.append(f"{lugar}: el mensaje con un actor es prosa, no firma Java")
            elif e.get("tipo") == "respuesta":
                if firma:
                    errores.append(f"{lugar}: la respuesta es prosa en «texto», no firma Java")
            elif texto:
                errores.append(f"{lugar}: la llamada entre objetos es una firma Java en «firma», como "
                               "«registrarPrestamo(usuario, libros)»")
            elif not FIRMA_JAVA.match(firma):
                errores.append(f"{lugar}: «{firma}» debe ser una firma Java en camelCase, como "
                               "«registrarPrestamo(usuario, libros)»")
    return errores


def extremos_con_actor(mensaje, tipos):
    return "actor" in (tipos.get(mensaje["de"]), tipos.get(mensaje["a"]))


def _validar_clases(c, tipos):
    errores = []
    nombres = {p["nombre"] for p in c["participantes"] if p["tipo"] != "actor"}
    declaradas = [cl["nombre"] for cl in c["clases"]]
    for nombre in sorted(set(nombres) - set(declaradas)):
        errores.append(f"contenido.clases: la clase «{nombre}» no está declarada")
    for nombre in sorted(set(declaradas) - set(nombres)):
        errores.append(f"contenido.clases: «{nombre}» no es un participante que no sea actor")
    for cl in c["clases"]:
        for i, m in enumerate(cl.get("metodos", [])):
            if not FIRMA_JAVA.match(m["firma"]):
                errores.append(f"Clase «{cl['nombre']}», método {i}: «{m['firma']}» debe ser una firma Java como "
                               "«registrarPrestamo(usuario, libros)»")
            if m.get("visibilidad", "+") not in VISIBILIDADES:
                errores.append(f"Clase «{cl['nombre']}», método {i}: la visibilidad «{m['visibilidad']}» no es +, - ni #")
        for i, a in enumerate(cl.get("atributos", [])):
            if not a.get("tipo", "").strip():
                errores.append(f"Clase «{cl['nombre']}», atributo «{a['nombre']}»: sin tipo; escribe «[PENDIENTE: tipo]» "
                               "si el usuario no lo dio")
            elif not _pendiente(a["tipo"]) and not PASCAL.match(a["tipo"]):
                errores.append(f"Clase «{cl['nombre']}», atributo «{a['nombre']}»: el tipo «{a['tipo']}» debe ser una "
                               "clase de Java o del dominio en forma Pascal")
            mult = a.get("multiplicidad")
            if mult is not None and not MULTIPLICIDAD.match(mult.strip()):
                errores.append(f"Clase «{cl['nombre']}», atributo «{a['nombre']}»: multiplicidad inválida «{mult}»")
    return errores


def _pendiente(texto):
    return "[PENDIENTE" in texto.upper()


def _atributos_del_dominio(clase):
    atributos = []
    for texto in clase.get("atributos", []):
        m = re.match(r"^([^:\[]+?)\s*:\s*(\S+)\s*(?:\[([^\]]+)\])?$", texto.strip())
        if m:
            atributos.append({"nombre": m.group(1).strip(), "tipo": m.group(2).strip(),
                              **({"multiplicidad": m.group(3).strip()} if m.group(3) else {})})
    return atributos


def _entidades_del_dominio(ruta):
    """Devuelve (entidades, relaciones) del modelo de dominio; lo que no se puede leer no se inventa."""
    if not ruta:
        return [], []
    dominio = entrada.cargar(ruta)
    clases = dominio["contenido"]["clases"]
    entidades = [{"nombre": c["nombre"], "atributos": _atributos_del_dominio(c)} for c in clases]
    nombres = {e["nombre"] for e in entidades}
    relaciones = []
    for r in dominio["contenido"].get("relaciones", []):
        if r["de"] not in nombres or r["a"] not in nombres or not r.get("mult_de") or not r.get("mult_a"):
            continue
        relacion = {"de": r["de"], "a": r["a"], "mult_de": r["mult_de"], "mult_a": r["mult_a"]}
        if r.get("nombre"):
            relacion["nombre"] = r["nombre"]
        relaciones.append(relacion)
    return entidades, relaciones


def validar(datos):
    c = datos["contenido"]
    nombres = {p["nombre"] for p in c["participantes"]}
    tipos = {p["nombre"]: p["tipo"] for p in c["participantes"]}
    errores = [] if c["subflujos"] else ["contenido.subflujos: debe tener al menos un subflujo"]
    for i, p in enumerate(c["participantes"]):
        if p["tipo"] not in TIPOS:
            errores.append(f"contenido.participantes[{i}].tipo: «{p['tipo']}» debe ser uno de {', '.join(sorted(TIPOS))}")
    subflujos = {s["nombre"] for s in c["subflujos"]}
    for s in c["subflujos"]:
        errores += _validar_elementos(s["mensajes"], f"Subflujo «{s['nombre']}»", nombres, tipos)
        errores += [f"Subflujo «{s['nombre']}»: el ref a «{r['ref']}» no tiene subflujo con ese nombre"
                    for r in refs_de(s["mensajes"]) if r["ref"] not in subflujos]
    for r in c["relaciones"]:
        for extremo in (r["de"], r["a"]):
            if extremo not in nombres:
                errores.append(f"Relación {r['de']} - {r['a']}: «{extremo}» no está declarado")
    errores += _validar_clases(c, tipos)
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
    return [p["nombre"] for p in datos["contenido"]["participantes"] if p["tipo"] == BASE_DE_DATOS]


def campos(datos):
    return []


# Cruces con el caso de uso, el dominio y la coherencia mensajes ↔ métodos

def cruces(datos):
    c = datos["contenido"]
    uc, hallazgos = diagramas.cargar_fuente(datos, "caso_de_uso")
    if uc:
        alternos = {f["nombre"] for f in uc["flujos_alternos"]}
        alternos |= {s["nombre"] for f in uc["flujos_alternos"] for s in f.get("subflujos", [])}
        alternos |= {s["nombre"] for s in uc.get("subflujos", [])}
        for s in c["subflujos"]:
            if s["flujo"] != PRINCIPAL and s["flujo"] not in alternos:
                hallazgos.append(Hallazgo(f"subflujo {s['nombre']}", s["flujo"], "P8-FLUJO",
                                          "Ese flujo no existe en el caso de uso.", BLOQUEA))
        ramas = [r for s in c["subflujos"] for r in ramas_de(s["mensajes"]) if r.get("flujo")]
        for r in ramas:
            if r["flujo"] != PRINCIPAL and r["flujo"] not in alternos:
                hallazgos.append(Hallazgo(f"rama {r['condicion']}", r["flujo"], "P8-FLUJO",
                                          "Ese flujo no existe en el caso de uso.", BLOQUEA))
        cubiertos = {r["flujo"] for r in ramas} | {s["flujo"] for s in c["subflujos"]}
        for f in sorted(alternos - cubiertos):
            hallazgos.append(Hallazgo("contenido.subflujos", f, "P8-COBERTURA",
                                      "Ese flujo no aparece en ningún subflujo ni rama del diagrama.", BLOQUEA))
        for p in c["participantes"]:
            if p["tipo"] == "actor" and p["nombre"] not in uc["actores"]:
                hallazgos.append(Hallazgo("contenido.participantes", p["nombre"], "P8-ACTOR",
                                          "Ese actor no existe en el caso de uso.", BLOQUEA))
    dominio, problemas = diagramas.cargar_fuente(datos, "dominio")
    hallazgos += problemas
    if dominio:
        clases = diagramas.clases_del_dominio(dominio)
        for p in c["participantes"]:
            if p["tipo"] == "entity" and p["nombre"] not in clases:
                hallazgos.append(Hallazgo("contenido.participantes", p["nombre"], "P8-ENTIDAD-DOMINIO",
                                          "Esa entidad no existe en el modelo de dominio.", BLOQUEA))
        for entidad in c.get("entidades", []):
            if entidad["nombre"] not in clases:
                hallazgos.append(Hallazgo("contenido.entidades", entidad["nombre"], "P8-ENTIDAD-DOMINIO",
                                          "Esa entidad no existe en el modelo de dominio.", BLOQUEA))
    lifelines = {p["nombre"] for p in c["participantes"] if p["tipo"] == "entity"}
    for entidad in c.get("entidades", []):
        if entidad["nombre"] not in lifelines:
            hallazgos.append(Hallazgo("contenido.entidades", entidad["nombre"], "DD7",
                                      "No aparece como línea de vida entity en el DDS ni como clase del DDC.", BLOQUEA))
    hallazgos += _coherencia(c)
    return hallazgos


def _coherencia(c):
    """DD4 y DD5: toda llamada recibida es un método de su clase; un método sin llamadas es un aviso."""
    tipos = {p["nombre"]: p["tipo"] for p in c["participantes"]}
    recibidas, declaradas = {}, {}
    for m in _todos(c):
        if (m.get("tipo", "llamada") != "respuesta" and not extremos_con_actor(m, tipos)
                and tipos[m["a"]] != "externo"):
            recibidas.setdefault(m["a"], set()).add(_norm_firma(m["firma"]))
    for cl in c["clases"]:
        declaradas[cl["nombre"]] = {_norm_firma(m["firma"]) for m in cl.get("metodos", [])}
    hallazgos = []
    for nombre, firmas in sorted(recibidas.items()):
        if nombre not in declaradas:
            hallazgos.append(Hallazgo("contenido.clases", nombre, "DD4",
                                      "Recibe llamadas y no tiene clase declarada en «clases».", BLOQUEA))
        else:
            for f in sorted(firmas - declaradas[nombre]):
                hallazgos.append(Hallazgo(f"Clase «{nombre}»", f, "DD4", "Recibe esta llamada y no la declara como método.",
                                          BLOQUEA))
    for nombre, firmas in sorted(declaradas.items()):
        for f in sorted(firmas - recibidas.get(nombre, set())):
            hallazgos.append(Hallazgo(f"Clase «{nombre}»", f, "DD5", "Ninguna secuencia de diseño invoca este método.", AVISA))
    return hallazgos


# Construcción del .puml

def _ids(c):
    cuenta = {}
    for p in c["participantes"]:
        cuenta[p["tipo"]] = cuenta.get(p["tipo"], 0) + 1
    return {p["nombre"]: ALIAS[p["tipo"]] if p["tipo"] in ALIAS and cuenta[p["tipo"]] == 1 else puml.identificador(p["nombre"])
            for p in c["participantes"]}


def _etiqueta(m, tipos):
    if m.get("tipo", "llamada") == "respuesta" or extremos_con_actor(m, tipos):
        return m["texto"]
    return m["firma"]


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
    # El DDS no lleva estereotipos: el externo se reconoce por ir después del control
    return f"{palabra} {ident}" if visible == ident else f'{palabra} "{visible}" as {ident}'


def _escribir(elementos, ids, por_nombre, tipos, creados, nivel):
    lineas, sangria = [], "  " * nivel
    for e in elementos:
        if "fragmento" in e:
            for j, rama in enumerate(e["ramas"]):
                lineas.append(f"{sangria}{e['fragmento'] if j == 0 else 'else'} {rama['condicion']}")
                lineas += _escribir(rama["mensajes"], ids, por_nombre, tipos, creados, nivel + 1)
            lineas.append(f"{sangria}end")
            continue
        if "ref" in e:
            lineas.append(f"{sangria}ref over {', '.join(ids[n] for n in e['sobre'])} : {e['ref']}")
            continue
        if "separador" in e:
            lineas.append(f"{sangria}== {e['separador']} ==")
            continue
        de, a, tipo = ids[e["de"]], ids[e["a"]], e.get("tipo", "llamada")
        etiqueta = _etiqueta(e, tipos)
        if tipo == "crear" and creados.get(e["a"]):
            lineas.append(f"{sangria}create {_declaracion(por_nombre[e['a']], a)}")
            creados[e["a"]] = False
        if tipo == "crear":
            lineas.append(f"{sangria}{de} -> {a} : <<create>> {etiqueta}")
        elif tipo == "destruir":
            lineas += [f"{sangria}{de} -> {a} : <<destroy>> {etiqueta}", f"{sangria}destroy {a}"]
        else:
            lineas.append(f"{sangria}{de} {'-->' if tipo == 'respuesta' else '->'} {a} : {etiqueta}")
    return lineas


def _encabezado(datos, subflujo, unico):
    c = datos["contenido"]
    nombre = ""
    if "numero" in c:
        palabras = [puml.identificador(p) for p in c["caso_de_uso"].split()]
        if subflujo["flujo"] != PRINCIPAL:
            palabras += [puml.identificador(p) for p in subflujo["nombre"].split()]
        nombre = f" DDS{c['numero']:02d}_" + "_".join(p for p in palabras if p)
    siglas = datos["proyecto"].get("siglas")
    titulo = f"DDS {c['caso_de_uso']}"
    if siglas:
        titulo = f"{siglas} - {titulo}"
    if not unico and subflujo["flujo"] != PRINCIPAL:
        titulo += f": {subflujo['nombre']}"
    return [f"@startuml{nombre}", f"title {titulo}", "hide footbox", "autonumber"]


def _secuencia(datos, subflujo, unico):
    c = datos["contenido"]
    ids = _ids(c)
    tipos = {p["nombre"]: p["tipo"] for p in c["participantes"]}
    mensajes = list(mensajes_de(subflujo["mensajes"]))
    usados = {x for m in mensajes for x in (m["de"], m["a"])} | {n for r in refs_de(subflujo["mensajes"]) for n in r["sobre"]}
    creados = {}
    for m in mensajes:
        creados.setdefault(m["a"], m.get("tipo") == "crear")
        creados.setdefault(m["de"], False)
    por_nombre = {p["nombre"]: p for p in c["participantes"]}
    lineas = _encabezado(datos, subflujo, unico)
    iniciador = mensajes[0]["de"] if mensajes else None
    # Orden por JERARQUIA; dentro de cada grupo, el que inicia primero (sorted es estable y False < True)
    lineas += [_declaracion(p, ids[p["nombre"]]) for p in sorted(c["participantes"], key=lambda p: (validar_puml.JERARQUIA[p["tipo"]], p["nombre"] != iniciador))
               if p["nombre"] in usados and not creados.get(p["nombre"])]
    lineas.append("")
    lineas += _escribir(subflujo["mensajes"], ids, por_nombre, tipos, creados, 0)
    lineas.append("@enduml")
    return "\n".join(lineas) + "\n"


def _miembros(clase):
    lineas = []
    for a in clase.get("atributos", []):
        miembro = a["nombre"]
        if a.get("tipo"):
            miembro += f" : {a['tipo']}"
            if a.get("multiplicidad"):
                miembro += f" [{a['multiplicidad']}]"
        lineas.append(f"  {miembro}")
    for m in clase.get("metodos", []):
        lineas.append(f"  {m.get('visibilidad', '+')} {m['firma']}")
    return lineas


def _clases(c):
    clases = {cl["nombre"]: cl for cl in c["clases"]}
    for entidad in c.get("entidades", []):
        clase = dict(clases.get(entidad["nombre"], {"metodos": []}))
        clase["atributos"] = list(clase.get("atributos", [])) + [dict(a) for a in entidad.get("atributos", [])]
        clases[entidad["nombre"]] = clase
    lineas = ["@startuml", f"title DDC {c['caso_de_uso']}", "hide circle", ""]
    for p in c["participantes"]:
        if p["tipo"] not in ("boundary", "control", "entity", BASE_DE_DATOS):
            continue
        estereotipo = "database" if p["tipo"] == BASE_DE_DATOS else p["tipo"]
        ident = puml.identificador(p["nombre"])
        visible = _visible(p)
        encabezado = f'class "{visible}" as {ident} <<{estereotipo}>> {{'
        lineas.append(encabezado)
        lineas += _miembros(clases.get(p["nombre"], {}))
        lineas.append("}")
    lineas.append("")
    ids = {p["nombre"]: puml.identificador(p["nombre"]) for p in c["participantes"]}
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
                             f"DDS {c['caso_de_uso']}" if unico or s.get("completo")
                             else f"DDS {c['caso_de_uso']} - {s['nombre']}",
                             validar_puml.DISENO_SEC, _secuencia(datos, s, unico)) for s in secuencias]
    archivos.append(puml.Archivo("docs/diagrama-clases", f"DDC {c['caso_de_uso']}",
                                 validar_puml.DISENO_CLASES, _clases(c)))
    return archivos


def rutas(datos, archivos, carpeta):
    """DD4 del PDF: con matrícula los archivos se llaman Matrícula-DDS/DDC."""
    m = datos.get("matricula")
    prefijo = f"{m}-" if m else ""
    return [Path(carpeta or a.carpeta) / f"{prefijo}{a.nombre}.puml" for a in archivos]


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos, cruces=cruces,
    construir=construir, rutas=rutas, seccion_registro=lambda datos: f"DDS {datos['contenido']['caso_de_uso']}",
    terminos_registro=terminos_registro,
)


# Prellenado desde el análisis: --desde

def _prosa_a_camel(texto):
    base = unicodedata.normalize("NFD", texto.lower())
    base = "".join(ch for ch in base if unicodedata.category(ch) != "Mn")
    palabras = re.findall(r"[a-z0-9]+", base)[:4]
    if not palabras:
        return "pendiente"
    return palabras[0] + "".join(p.capitalize() for p in palabras[1:])


def _convertir(elementos, tipos, metodos, derivadas):
    out = []
    for e in elementos:
        if "fragmento" in e:
            ramas = []
            for rama in e["ramas"]:
                nueva = {"condicion": rama["condicion"]}
                if "flujo" in rama:
                    nueva["flujo"] = rama["flujo"]
                nueva["mensajes"] = _convertir(rama["mensajes"], tipos, metodos, derivadas)
                ramas.append(nueva)
            out.append({"fragmento": e["fragmento"], "ramas": ramas})
            continue
        if "ref" in e:
            out.append(dict(e))
            continue
        m = dict(e)
        if m.get("tipo", "llamada") == "respuesta" or extremos_con_actor(m, tipos):
            m.pop("firma", None)
        else:
            texto = m["texto"].strip()
            if "(" in texto:
                nombre, resto = texto.split("(", 1)
                firma = f"{nombre.strip()}({resto}"
            else:
                firma = f"{_prosa_a_camel(texto)}([PENDIENTE: argumentos])"
                derivadas.append(texto)
            m["firma"] = firma
            m.pop("texto", None)
            metodos.setdefault(m["a"], [])
            if firma not in metodos[m["a"]]:
                metodos[m["a"]].append(firma)
        out.append(m)
    return out


def prellenar(argv):
    """Escribe el JSON de diseño a partir del JSON de análisis: deja Camel y pasa la prosa a camelCase por decidir."""
    p = argparse.ArgumentParser(description="Prellena el JSON de diseño desde el JSON de análisis")
    p.add_argument("entrada", help="JSON de diseño por escribir")
    p.add_argument("--desde", required=True, help="JSON del análisis de rup-diagrama-secuencias")
    p.add_argument("--sobrescribir", action="store_true", help="reemplaza el JSON de diseño si existe")
    a = p.parse_args(argv)
    try:
        analisis = entrada.cargar(a.desde)
        destino = Path(a.entrada)
        salida.comprobar_destino(destino, a.sobrescribir)
        c = analisis["contenido"]
        tipos = {p["nombre"]: p["tipo"] for p in c["participantes"]}
        metodos, derivadas = {}, []
        entidades, relaciones_modelo = _entidades_del_dominio(analisis.get("fuentes", {}).get("dominio"))
        participantes = deepcopy(c["participantes"])
        nombres = {p["nombre"] for p in participantes}
        participantes += [{"nombre": e["nombre"], "tipo": "entity"} for e in entidades
                          if e["nombre"] not in nombres]
        relaciones = deepcopy(c.get("relaciones", [])) + relaciones_modelo
        diseno = deepcopy(analisis)
        diseno["contenido"] = {
            "caso_de_uso": c["caso_de_uso"],
            **({"numero": c["numero"]} if "numero" in c else {}),
            "participantes": participantes,
            "subflujos": [{"nombre": s["nombre"], "flujo": s["flujo"],
                           "mensajes": _convertir(s["mensajes"], tipos, metodos, derivadas)} for s in c["subflujos"]],
            "relaciones": relaciones,
            "clases": [{"nombre": p["nombre"], "metodos": [{"firma": f} for f in metodos.get(p["nombre"], [])]}
                       for p in participantes if p["tipo"] != "actor"],
            **({"entidades": entidades} if entidades else {}),
        }
        with tempfile.TemporaryDirectory(prefix="rup-diseno-") as tmp:
            temporal = Path(tmp) / "diseno.json"
            temporal.write_text(json.dumps(diseno, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            salida.mover(temporal, destino)
        print(f"Prellenado {destino} desde {a.desde}")
        print(f"  - Firmas en camelCase de Java: revisa cada una con reglas-escritura.md")
        if entidades:
            print(f"  - {len(entidades)} entidades del modelo de dominio: conserva solo las que manipula el caso de uso y "
                  "agrega las llamadas del control a cada una")
        if derivadas:
            print(f"  - {len(derivadas)} firmas derivadas de prosa con argumentos [PENDIENTE]: pregunta al usuario y "
                  "complétalas")
        print("Vuelve a correr el generador sin --desde para generar los .puml.")
        return 0
    except (entrada.ErrorEntrada, ErrorGeneracion) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    if "--desde" in sys.argv:
        sys.exit(prellenar(sys.argv[1:]))
    sys.exit(diagramas.ejecutar(TIPO))
