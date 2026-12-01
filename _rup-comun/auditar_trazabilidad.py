#!/usr/bin/env python3
"""Audita la trazabilidad entre los artefactos RUP de un proyecto. Solo lee; no modifica nada.

Uso, desde la raíz del proyecto (SGPM):
    python3 .claude/skills/_rup-comun/auditar_trazabilidad.py [--raiz RUTA] [--json]

Reglas (spec `rup-auditoria-trazabilidad`):
    T0  Fuente ilegible o sin el campo que necesita un cruce.         bloqueo
    T1  Cadena por caso de uso: modelo, Visión, DS, DC, DDS y DDC.    bloqueo
    T2  Artefacto huérfano: no corresponde a ningún UCS.              bloqueo
    T3  Flujo alterno del UCS sin rama en el DS o el DDS.             bloqueo
    T4  Rama de fragmento con un flujo que no está en el UCS.         bloqueo
    T5  Entidad de DS, DDS o DDC que no está en el dominio.           bloqueo
    T6  DE de una clase que no está en el dominio.                    bloqueo
    T7  Clases del dominio .puml distintas de su JSON.                bloqueo
    T8  Actor de un UCS sin término en el Glosario.                   aviso
    T9  Requerimiento especial repetido en varios UCS (transversal)
        sin coincidencia en Suplementarias.                            revision-manual
    T10 Estado de un DE que ningún UCS menciona.                      revision-manual

Sale con 1 si hay al menos un bloqueo; con 0 en otro caso.
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rup_comun.lint import Hallazgo  # noqa: E402

BLOQUEO = "bloqueo"
AVISO = "aviso"
REVISION = "revision-manual"

RUP = "docs/rup/fuentes"
FUENTES = "docs/diagramas/fuentes"
DISENO = "docs/Diagramas de diseño de secuencias y clases"
MODELO_CU = "docs/diagrama-casos-de-uso/Modelo de casos de uso SGI.puml"
DOMINIO_PUML = "docs/diagrama-clases/Modelo clase dominio.puml"
# Separa el caso de uso del subflujo en «<prefijo> <Caso> - <Subflujo>».
SEPARADOR_SUBFLUJO = " - "
# Columna de la matriz -> carpeta y prefijo del .puml entregado.
CADENA = {
    "DS": ("docs/diagramas-secuencia", "DS"),
    "DC": ("docs/diagrama-clases", "DC"),
    "DDS": (f"{DISENO}/DDS", "DDS"),
    "DDC": (f"{DISENO}/DDC", "DDC"),
}
# Los puntos de extensión también se dibujan como `usecase`, pero con <<extension point>>.
RE_USECASE = re.compile(r'^\s*usecase\s+"([^"]+)"(?!.*<<extension point>>)', re.M)
RE_CLASE = re.compile(r'^\s*class\s+(?:"[^"]+"\s+as\s+)?(\w+)(.*)$', re.M)


class _SinCampo(Exception):
    pass


def _n(texto):
    return unicodedata.normalize("NFC", texto.strip())


def _campo(datos, *claves):
    for clave in claves:
        try:
            datos = datos[clave]
        except (KeyError, IndexError, TypeError):
            raise _SinCampo(".".join(map(str, claves)))
    return datos


class _Auditoria:
    def __init__(self, raiz):
        self.raiz = Path(raiz)
        self.hallazgos = []

    def registrar(self, ruta, fragmento, regla, mensaje, nivel=BLOQUEO):
        self.hallazgos.append(Hallazgo(str(ruta), fragmento, regla, mensaje, nivel))

    def rel(self, ruta):
        return Path(ruta).relative_to(self.raiz) if Path(ruta).is_absolute() else Path(ruta)

    def contenido(self, ruta):
        """Contenido del JSON, o None con un T0 si no se puede leer."""
        archivo = self.raiz / ruta
        try:
            return json.loads(archivo.read_text(encoding="utf-8"))["contenido"]
        except FileNotFoundError:
            self.registrar(ruta, "", "T0", "No existe la fuente.")
        except (json.JSONDecodeError, KeyError, TypeError, UnicodeDecodeError) as e:
            self.registrar(ruta, "", "T0", f"No se puede leer la fuente: {e}.")
        return None

    def extraer(self, ruta, funcion, defecto=None):
        """Aplica `funcion` al contenido; un campo faltante es T0."""
        datos = self.contenido(ruta)
        if datos is None:
            return defecto
        try:
            return funcion(datos)
        except _SinCampo as e:
            self.registrar(ruta, str(e), "T0", "Falta un campo que necesita la auditoría.")
            return defecto

    def jsons(self, carpeta, prefijo):
        return sorted((self.raiz / carpeta).glob(f"{prefijo} *.json"))

    def pumls(self, carpeta, prefijo):
        """Caso de uso -> .puml, también en subcarpetas. «<prefijo> <Caso> - <Subflujo>» cuenta para su caso;
        el diagrama del flujo básico va al final para que sea el que quede."""
        archivos = sorted((self.raiz / carpeta).rglob(f"{prefijo} *.puml"),
                          key=lambda p: SEPARADOR_SUBFLUJO not in p.stem)
        return {_n(p.stem[len(prefijo) + 1:].split(SEPARADOR_SUBFLUJO)[0]): p for p in archivos}

    def texto(self, ruta):
        archivo = self.raiz / ruta
        return archivo.read_text(encoding="utf-8") if archivo.exists() else None


def _ucs(a):
    ucs = {}
    for archivo in a.jsons(RUP, "UCS"):
        ruta = a.rel(archivo)
        uc = a.extraer(ruta, lambda c: {
            "nombre": _n(_campo(c, "nombre")),
            "actores": [_n(x) for x in _campo(c, "actores")],
            "alternos": {_n(_campo(f, "nombre")) for f in _campo(c, "flujos_alternos")},
            "especiales": [_n(_campo(r, "nombre")) for r in _campo(c, "requerimientos_especiales")],
            "texto": json.dumps(c, ensure_ascii=False),
        })
        if uc:
            uc["ruta"] = ruta
            ucs[uc["nombre"]] = uc
    return ucs


def _cadena(a, ucs):
    texto = a.texto(MODELO_CU)
    if texto is None:
        a.registrar(MODELO_CU, "", "T0", "No existe el modelo de casos de uso.")
    modelo = {_n(x) for x in RE_USECASE.findall(texto or "")}
    vision_ruta = f"{RUP}/DV Documento de Visión.json"
    vision = a.extraer(vision_ruta, lambda c: {
        _n(_campo(x, "caso_uso")) for x in _campo(c, "caracteristicas", "casos_uso")}, set())
    pumls = {col: a.pumls(*destino) for col, destino in CADENA.items()}

    matriz = []
    for nombre, uc in sorted(ucs.items()):
        fila = {"caso_de_uso": nombre, "Modelo": nombre in modelo, "Visión": nombre in vision}
        if texto is not None and not fila["Modelo"]:
            a.registrar(MODELO_CU, nombre, "T1", "El caso de uso no está en el modelo de casos de uso con ese nombre.")
        if vision and not fila["Visión"]:
            a.registrar(vision_ruta, nombre, "T1", "El caso de uso no está en las características de la Visión.")
        for col, (carpeta, prefijo) in CADENA.items():
            fila[col] = nombre in pumls[col]
            if not fila[col]:
                a.registrar(f"{carpeta}/{prefijo} {nombre}.puml", nombre, "T1", f"Falta el {col} del caso de uso.")
        matriz.append(fila)

    for nombre in sorted(modelo - ucs.keys()):
        a.registrar(MODELO_CU, nombre, "T2", "Caso de uso del modelo sin UCS.")
    for nombre in sorted(vision - ucs.keys()):
        a.registrar(vision_ruta, nombre, "T2", "Caso de uso de la Visión sin UCS.")
    for col, encontrados in pumls.items():
        for nombre in sorted(encontrados.keys() - ucs.keys()):
            a.registrar(a.rel(encontrados[nombre]), nombre, "T2", f"{col} sin UCS.")
    return matriz


def _ramas(mensajes):
    for m in mensajes:
        if "fragmento" in m:
            for rama in _campo(m, "ramas"):
                yield rama
                yield from _ramas(rama.get("mensajes", []))


def _datos_secuencia(c):
    """Caso de uso, flujos de las ramas y nombres que deben existir en el dominio (guardas y entidades)."""
    flujos = {_n(r["flujo"]) for s in _campo(c, "subflujos") for r in _ramas(_campo(s, "mensajes"))
              if r.get("flujo")}
    guarda = [_n(g) for p in _campo(c, "participantes") for g in p.get("guarda", [])]
    entidades = [_n(_campo(e, "nombre")) for e in c.get("entidades", [])]
    return _n(_campo(c, "caso_de_uso")), flujos, guarda + entidades


def _secuencias(a, ucs, dominio):
    for prefijo in ("DS", "DDS"):
        for archivo in a.jsons(FUENTES, prefijo):
            ruta = a.rel(archivo)
            datos = a.extraer(ruta, _datos_secuencia)
            if not datos:
                continue
            caso, flujos, entidades = datos
            uc = ucs.get(caso)
            if uc:  # sin UCS ya es T2 por su .puml
                for flujo in sorted(uc["alternos"] - flujos):
                    a.registrar(ruta, flujo, "T3", "El flujo alterno del UCS no tiene rama en el diagrama.")
                for flujo in sorted(flujos - uc["alternos"] - {"principal"}):
                    a.registrar(ruta, flujo, "T4", "La rama nombra un flujo que no está en el UCS.")
            if dominio is not None:
                for entidad in sorted(set(entidades) - dominio):
                    a.registrar(ruta, entidad, "T5", "La entidad no es una clase del modelo de dominio.")
    if dominio is not None:
        for archivo in sorted(a.pumls(*CADENA["DDC"]).values()):
            for clase, resto in RE_CLASE.findall(archivo.read_text(encoding="utf-8")):
                if "<<entity>>" in resto and clase not in dominio:
                    a.registrar(a.rel(archivo), clase, "T5", "La clase <<entity>> no es una clase del modelo de dominio.")


def _dominio(a):
    ruta = f"{FUENTES}/Modelo clase dominio.json"
    dominio = a.extraer(ruta, lambda c: {_n(_campo(x, "nombre")) for x in _campo(c, "clases")})
    texto = a.texto(DOMINIO_PUML)
    if texto is None:
        a.registrar(DOMINIO_PUML, "", "T0", "No existe el modelo de dominio .puml.")
    elif dominio is not None:
        en_puml = {c for c, _ in RE_CLASE.findall(texto)}
        if en_puml != dominio:
            sobran, faltan = sorted(en_puml - dominio), sorted(dominio - en_puml)
            a.registrar(DOMINIO_PUML, "", "T7",
                f"Las clases no coinciden con el JSON. Sobran: {', '.join(sobran) or '-'}. "
                f"Faltan: {', '.join(faltan) or '-'}.")
    return dominio


def _palabras(nombre):
    """`ListoParaFirmar` -> `listo para firmar`."""
    return re.sub(r"(?<=[a-záéíóúñ])(?=[A-ZÁÉÍÓÚÑ])", " ", nombre).casefold()


def _estados(a, ucs, dominio):
    texto_ucs = " ".join(uc["texto"] for uc in ucs.values()).casefold()
    for archivo in a.jsons(FUENTES, "DE"):
        ruta = a.rel(archivo)
        datos = a.extraer(ruta, lambda c: (_n(_campo(c, "clase")),
                                           [_n(_campo(e, "nombre")) for e in _campo(c, "estados")]))
        if not datos:
            continue
        clase, estados = datos
        if dominio is not None and clase not in dominio:
            a.registrar(ruta, clase, "T6", "El diagrama de estados es de una clase que no está en el dominio.")
        for estado in estados:
            if _palabras(estado) not in texto_ucs:
                a.registrar(ruta, estado, "T10", "Ningún UCS menciona este estado; revisar si es correcto.", REVISION)


def _vocabulario(a, ucs):
    glosario_ruta = f"{RUP}/GLOSARIO Glosario SGI.json"
    terminos = a.extraer(glosario_ruta, lambda c: {
        _n(_campo(t, "termino")).casefold() for t in _campo(c, "terminos")})
    if terminos is not None:
        for actor in sorted({x for uc in ucs.values() for x in uc["actores"]}):
            if actor.casefold() not in terminos:
                a.registrar(glosario_ruta, actor, "T8", "El actor no tiene término en el Glosario.", AVISO)

    supl_ruta = f"{RUP}/SUPL Especificaciones Suplementarias.json"
    supl = a.extraer(supl_ruta, lambda c: json.dumps(c, ensure_ascii=False).casefold())
    if supl is not None:
        # U20 de rup-caso-de-uso: solo el requerimiento que se repite en varios UCS es transversal.
        usos = Counter(r for uc in ucs.values() for r in {e.casefold() for e in uc["especiales"]})
        for uc in ucs.values():
            for requerimiento in uc["especiales"]:
                if usos[requerimiento.casefold()] > 1 and requerimiento.casefold() not in supl:
                    a.registrar(uc["ruta"], requerimiento, "T9",
                        "El requerimiento especial se repite en varios UCS y no aparece literal en las "
                        "Suplementarias; revisar su RNF.",
                        REVISION)


def auditar(raiz):
    """Devuelve (matriz, hallazgos) del proyecto en `raiz`."""
    a = _Auditoria(raiz)
    ucs = _ucs(a)
    matriz = _cadena(a, ucs)
    dominio = _dominio(a)
    _secuencias(a, ucs, dominio)
    _estados(a, ucs, dominio)
    _vocabulario(a, ucs)
    return matriz, a.hallazgos


def _imprimir(matriz, hallazgos):
    columnas = ["Modelo", "Visión", *CADENA]
    print("| Caso de uso | " + " | ".join(columnas) + " |")
    print("|---|" + "---|" * len(columnas))
    for fila in matriz:
        print(f"| {fila['caso_de_uso']} | " + " | ".join("sí" if fila[c] else "FALTA" for c in columnas) + " |")
    for nivel in (BLOQUEO, AVISO, REVISION):
        grupo = [x for x in hallazgos if x.nivel == nivel]
        print(f"\n{nivel}: {len(grupo)}")
        for x in grupo:
            print(f"  [{x.regla}] {x.ruta}: «{x.fragmento}». {x.mensaje}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--raiz", default=".", help="raíz del proyecto (contiene docs/)")
    p.add_argument("--json", action="store_true", help="salida en JSON")
    args = p.parse_args(argv)
    matriz, hallazgos = auditar(args.raiz)
    if args.json:
        print(json.dumps({"matriz": matriz, "hallazgos": [asdict(x) for x in hallazgos]},
                         ensure_ascii=False, indent=2))
    else:
        _imprimir(matriz, hallazgos)
    return 1 if any(x.nivel == BLOQUEO for x in hallazgos) else 0


if __name__ == "__main__":
    sys.exit(main())
