#!/usr/bin/env python3
"""Genera el diagrama de paquetes de un sistema en PlantUML. Solo necesita Python."""
import glob
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

from rup_comun import diagramas, puml, validar_puml  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import AVISA, BLOQUEA, Campo, Hallazgo  # noqa: E402

VISIBILIDADES = {"+", "#", "-"}
TIPOS_DEPENDENCIA = {"import", "access"}
ESTEREOTIPO_EXTERNO = "sistema externo"
CLASE_DE_ANALISIS = re.compile(r"^\s*class\s+(\S+)\s*<<\s*(boundary|control|entity)\s*>>", re.M)

ESQUEMA = {
    "sistema": str,
    "descripcion": str,
    "paquetes": [{
        "nombre": str,
        "descripcion": Opcional(str),
        "clases": [{"nombre": str, "visibilidad": Opcional(str), "origen": Opcional(str)}],
    }],
    "externos": Opcional([{"nombre": str, "descripcion": Opcional(str)}]),
    "dependencias": Opcional([{"de": str, "a": str, "tipo": str, "clases": Opcional([str])}]),
    "generalizaciones": Opcional([{"especifico": str, "general": str}]),
}


def _visibilidad(clase):
    return clase.get("visibilidad", "+")


def _ciclo(paquetes, aristas):
    """Devuelve la ruta de un ciclo (lista de nombres) o None."""
    estado = {}
    pila = []

    def visitar(nodo):
        estado[nodo] = 1
        pila.append(nodo)
        for siguiente in sorted(aristas.get(nodo, ())):
            if estado.get(siguiente) == 1:
                return pila[pila.index(siguiente):] + [siguiente]
            if siguiente not in estado:
                ruta = visitar(siguiente)
                if ruta:
                    return ruta
        pila.pop()
        estado[nodo] = 2
        return None

    for nodo in paquetes:
        if nodo not in estado:
            ruta = visitar(nodo)
            if ruta:
                return ruta
    return None


def validar(datos):
    c = datos["contenido"]
    errores = []
    externos = [e["nombre"] for e in c.get("externos", [])]
    internos = [p["nombre"] for p in c["paquetes"]]
    todos = internos + externos
    for nombre in sorted({n for n in todos if todos.count(n) > 1}):
        errores.append(f"El paquete «{nombre}» está repetido")
    if not internos:
        errores.append("contenido.paquetes: debe haber al menos un paquete")
    duenos = {}
    clases = {}
    for p in c["paquetes"]:
        if not p["clases"]:
            errores.append(f"Paquete «{p['nombre']}»: no tiene clases")
        for clase in p["clases"]:
            if _visibilidad(clase) not in VISIBILIDADES:
                errores.append(f"Paquete «{p['nombre']}», clase «{clase['nombre']}»: la visibilidad "
                               f"«{clase['visibilidad']}» no es +, # ni -")
            duenos.setdefault(clase["nombre"], []).append(p["nombre"])
            clases.setdefault(p["nombre"], {})[clase["nombre"]] = _visibilidad(clase)
    for clase, paquetes in duenos.items():
        if len(paquetes) > 1:
            errores.append(f"La clase «{clase}» está en varios paquetes: {', '.join(paquetes)}")
    aristas = {}
    for d in c.get("dependencias", []):
        nombre = f"Dependencia {d['de']} a {d['a']}"
        if d["tipo"] not in TIPOS_DEPENDENCIA:
            errores.append(f"{nombre}: el tipo «{d['tipo']}» no es import ni access")
        if d["de"] not in internos:
            errores.append(f"{nombre}: «{d['de']}» no es un paquete del sistema")
        if d["a"] not in todos:
            errores.append(f"{nombre}: el paquete «{d['a']}» no existe")
        if d["de"] == d["a"]:
            errores.append(f"{nombre}: un paquete no depende de sí mismo")
        if d["a"] in internos:
            if not d.get("clases"):
                errores.append(f"{nombre}: no cita las clases que la justifican")
            for citada in d.get("clases", []):
                if citada not in clases.get(d["a"], {}):
                    errores.append(f"{nombre}: la clase «{citada}» no está en «{d['a']}»")
                elif clases[d["a"]][citada] != "+":
                    errores.append(f"{nombre}: la clase «{citada}» no es pública en «{d['a']}»")
        aristas.setdefault(d["de"], set()).add(d["a"])
    ruta = _ciclo(internos, aristas)
    if ruta:
        errores.append(f"Las dependencias forman un ciclo: {' → '.join(ruta)}")
    for g in c.get("generalizaciones", []):
        for nombre in (g["especifico"], g["general"]):
            if nombre not in internos:
                errores.append(f"Generalización {g['especifico']} a {g['general']}: el paquete «{nombre}» no existe")
    fuentes = datos.get("fuentes", {}).get("clases")
    if fuentes is not None and (not isinstance(fuentes, list) or not all(isinstance(f, str) for f in fuentes)):
        errores.append("fuentes.clases: debe ser una lista de rutas o patrones")
    return errores


def campos(datos):
    c = datos["contenido"]
    lista = [Campo("contenido.descripcion", c["descripcion"])]
    lista += [Campo(f"contenido.paquetes[{i}].descripcion", p["descripcion"])
              for i, p in enumerate(c["paquetes"]) if "descripcion" in p]
    return lista


def clases_de_analisis(patrones):
    """Devuelve {clase: archivo} de los diagramas de clases que cumplen los patrones."""
    encontradas = {}
    for patron in patrones:
        for ruta in sorted(glob.glob(patron)):
            texto = Path(ruta).read_text(encoding="utf-8")
            for m in CLASE_DE_ANALISIS.finditer(texto):
                encontradas.setdefault(m.group(1).strip('"'), Path(ruta).stem)
    return encontradas


def cruces(datos):
    dominio, hallazgos = diagramas.cargar_fuente(datos, "dominio")
    patrones = datos.get("fuentes", {}).get("clases") or []
    if dominio is None and not patrones:
        if not hallazgos:
            hallazgos.append(Hallazgo("fuentes", "", "P10-COBERTURA",
                                      "Sin fuentes no se comprueba que todas las clases tengan paquete.", AVISA))
        return hallazgos
    esperadas = {n: "Modelo de dominio" for n in (diagramas.clases_del_dominio(dominio) if dominio else ())}
    analisis = clases_de_analisis(patrones)
    if patrones and not analisis:
        hallazgos.append(Hallazgo("fuentes.clases", ", ".join(patrones), "FUENTE",
                                  "Los patrones no encontraron ninguna clase de análisis.", BLOQUEA))
    for nombre, archivo in analisis.items():
        esperadas.setdefault(nombre, archivo)
    ubicadas = {cl["nombre"]: p["nombre"] for p in datos["contenido"]["paquetes"] for cl in p["clases"]}
    for nombre in sorted(set(esperadas) - set(ubicadas)):
        hallazgos.append(Hallazgo("contenido.paquetes", nombre, "P10-COBERTURA",
                                  f"La clase sale de «{esperadas[nombre]}» y no está en ningún paquete.", BLOQUEA))
    for nombre in sorted(set(ubicadas) - set(esperadas)):
        hallazgos.append(Hallazgo(f"Paquete {ubicadas[nombre]}", nombre, "P10-COBERTURA",
                                  "La clase no está en ninguna fuente: no se inventan clases.", BLOQUEA))
    return hallazgos


def _orden(clase, del_dominio):
    nombre = clase["nombre"]
    if nombre in del_dominio or clase.get("origen") == "dominio":
        grupo = 0
    elif nombre.startswith("Pantalla"):
        grupo = 1
    elif nombre.startswith("Control"):
        grupo = 2
    elif nombre.startswith("BD"):
        grupo = 3
    else:
        grupo = 0
    return "+#-".index(_visibilidad(clase)), grupo, nombre.lower()


def _declaracion(nombre, sangria, estereotipo=""):
    ident = puml.identificador(nombre)
    extra = f" <<{estereotipo}>>" if estereotipo else ""
    return f'{sangria}package "{nombre}" as {ident}{extra} {{', f"{sangria}}}"


def construir(datos):
    c = datos["contenido"]
    dominio, _ = diagramas.cargar_fuente(datos, "dominio")
    del_dominio = diagramas.clases_del_dominio(dominio) if dominio else set()
    ids = {n: puml.identificador(n) for n in [p["nombre"] for p in c["paquetes"]] +
           [e["nombre"] for e in c.get("externos", [])]}
    lineas = ["@startuml", f"title DP {c['sistema']}", f"' {c['sistema']}: {c['descripcion']}", ""]
    abre, cierra = _declaracion(c["sistema"], "")
    lineas.append(abre)
    for p in c["paquetes"]:
        if "descripcion" in p:
            lineas.append(f"  ' {p['nombre']}: {p['descripcion']}")
        lineas += list(_declaracion(p["nombre"], "  "))
        lineas.append(f"  note bottom of {ids[p['nombre']]}")
        for clase in sorted(p["clases"], key=lambda cl: _orden(cl, del_dominio)):
            lineas.append(f"    {_visibilidad(clase)} {clase['nombre']}")
        lineas += ["  end note", ""]
    if lineas[-1] == "":
        lineas.pop()
    lineas += [cierra, ""]
    for e in c.get("externos", []):
        if "descripcion" in e:
            lineas.append(f"' {e['nombre']}: {e['descripcion']}")
        lineas += list(_declaracion(e["nombre"], "", ESTEREOTIPO_EXTERNO))
    if c.get("externos"):
        lineas.append("")
    for d in c.get("dependencias", []):
        lineas.append(f"{ids[d['de']]} ..> {ids[d['a']]} : <<{d['tipo']}>>")
    for g in c.get("generalizaciones", []):
        lineas.append(f"{ids[g['especifico']]} --|> {ids[g['general']]}")
    lineas.append("@enduml")
    return [puml.Archivo("docs/diagrama-paquetes", f"DP {c['sistema']}", validar_puml.PAQUETES, "\n".join(lineas) + "\n")]


TIPO = diagramas.TipoDiagrama(
    descripcion=__doc__, esquema_contenido=ESQUEMA, validar=validar, campos=campos, cruces=cruces,
    construir=construir, seccion_registro=lambda datos: f"DP {datos['contenido']['sistema']}",
)

if __name__ == "__main__":
    sys.exit(diagramas.ejecutar(TIPO))
