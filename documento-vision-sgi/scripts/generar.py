#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["python-docx", "lxml"]
# ///
"""Genera el Documento de Visión SGI sobre la plantila guardada en la skill."""
import copy
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "_rup-comun"))

import docx  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Cm  # noqa: E402

from rup_comun import cli, docx_util as du, entrada, verificar  # noqa: E402
from rup_comun.entrada import Opcional  # noqa: E402
from rup_comun.lint import Campo  # noqa: E402
from rup_comun.render import ErrorGeneracion  # noqa: E402

PLANTILLA = Path(__file__).resolve().parents[1] / "assets" / "plantila.docx"
TITULO = "Documento de Visión"
SALIDA = Path("docs") / " Documento de Visión SGI v2.1.docx"

T_PROYECTO = "<Nombre del Proyecto>"
T_VERSION = "Version <1.0>"
T_HISTORIAL = "Historial de Revisión"
T_INDICE = "Tabla de contenido"
INDICE = "Índice"
T_H1 = "Introducción"
T_H2 = "Objetivo y alcance"
INICIO_CUERPO = "[La introducción del documento Visión"
NOTA_PORTADA = "[Nota:"

NOTA = re.compile(r"^\s*[XO]\s*\|")
GUIA = re.compile(r"^\[(?!PENDIENTE:)")
ETIQUETAS_EN = [r"(?i)\b(?:Overview|Scope|Assumptions|Dependencies|Introduction)\b"]

PROBLEMA = ("hecho", "afecta", "impacto", "solucion")
DECLARACION = ("para", "quien", "producto", "esto", "diferencia", "nuestro_producto")
INTERESADO = {"nombre": str, "representaciones": str, "responsabilidades": str}
USUARIO = {"nombre": str, "descripcion": str, "responsabilidades": str, "parte_interesada": str}
CASO_USO = {"actor": str, "caso_uso": str, "prioridad": str, "beneficio": str,
            "esfuerzo": str, "riesgo": str}
REQ_NF = {"tipo": str, "descripcion": str}
PERFIL = {"perfil": str, "descripciones": [str]}

ESQUEMA = {
    "introduccion": {"texto": [str], "objetivo_alcance": [str], "definiciones": [str], "referencias": [str]},
    "posicionamiento": {
        "problema": {c: str for c in PROBLEMA},
        "declaracion": {c: str for c in DECLARACION},
    },
    "partes_interesadas_usuarios": {
        "texto": [str], "demograficos": [str], "interesados": [INTERESADO],
        "usuarios": [USUARIO], "entorno": [str], "alternativas": [str],
    },
    "vision_general": {"texto": [str], "perspectiva": [str], "suposiciones_dependencias": [str]},
    "caracteristicas": {
        "texto": [str], "por_perfil": [PERFIL], "modelo_casos_uso": [str],
        "diagrama": Opcional([str]), "diagrama_imagen": Opcional(str),
        "casos_uso": [CASO_USO],
    },
    "restricciones": {"texto": [str], "requerimientos_no_funcionales": [REQ_NF]},
    "requisitos_documentacion": [str],
}


def validar(datos):
    errores = []
    for ruta, texto in entrada.recorrer_textos(datos["contenido"]):
        if NOTA.search(texto):
            errores.append(f"{ruta}: nota de trabajo con «X |» u «O |»; escríbela como frase")
        if GUIA.match(texto.strip()):
            errores.append(f"{ruta}: texto guía de la plantila; sustitúyelo o marca [PENDIENTE: ...]")
        for patron in ETIQUETAS_EN:
            if re.search(patron, texto):
                errores.append(f"{ruta}: etiqueta en inglés; tradúcela")
    imagen = datos["contenido"]["caracteristicas"].get("diagrama_imagen")
    if imagen and not Path(imagen).is_file():
        errores.append(f"contenido.caracteristicas.diagrama_imagen: no existe el archivo «{imagen}»")
    return errores


def campos(datos):
    return [Campo(ruta, texto) for ruta, texto in entrada.recorrer_textos(datos["contenido"])]


def lint_extra(datos):
    return []


def buscar(hijos, texto):
    for el in hijos:
        if du.texto_de(el).strip() == texto:
            return el
    raise ErrorGeneracion(f"La plantila no contiene la pieza «{texto}»")


def buscar_prefijo(hijos, prefijo):
    for el in hijos:
        if du.texto_de(el).strip().startswith(prefijo):
            return el
    raise ErrorGeneracion(f"La plantila no contiene la pieza que empieza por «{prefijo}»")


def modelo_cuerpo(parrafo):
    """La guía de esta plantila es cursiva azul: se le quita ese formato."""
    p = copy.deepcopy(parrafo)
    for rpr in p.iter(qn("w:rPr")):
        for etiqueta in ("w:i", "w:iCs"):
            for e in rpr.findall(qn(etiqueta)):
                e.set(qn("w:val"), "0")
        for e in rpr.findall(qn("w:color")):
            e.set(qn("w:val"), "000000")
    return p


def reemplazar_marcadores(parte, mapa):
    """Sustituye marcadores repartidos en varios w:t sin tocar los campos."""
    for parrafo in parte.iter(qn("w:p")):
        nodos = [t for t in parrafo.iter(qn("w:t")) if t.text]
        if not nodos:
            continue
        original = "".join(n.text for n in nodos)
        reemplazos = []
        for viejo, valor in mapa.items():
            reemplazos += [(m.start(), m.end(), valor) for m in re.finditer(re.escape(viejo), original)]
        if not reemplazos:
            continue
        reemplazos.sort()
        nuevo, cursor = [], 0
        for inicio, fin, valor in reemplazos:
            if inicio < cursor:
                continue
            nuevo += [original[cursor:inicio], valor]
            cursor = fin
        nuevo.append(original[cursor:])
        texto = "".join(nuevo)

        def convertir(i):
            return i + sum(len(v) - (fin - ini) for ini, fin, v in reemplazos if fin <= i)

        pos = 0
        for nodo in nodos:
            inicio, pos = pos, pos + len(nodo.text)
            nodo.text = texto[convertir(inicio):convertir(pos)]
            nodo.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")


class IndiceVision(du.Indice):
    """Índice con el formato de los UCS: tabulación sin puntos y sangría por nivel."""

    def __init__(self, sdt):
        super().__init__(sdt, "tab")
        self.modelos = {n: (self._ppr(n), self._rpr()) for n in (1, 2)}

    @staticmethod
    def _ppr(nivel):
        ppr = OxmlElement("w:pPr")
        tabs = OxmlElement("w:tabs")
        for val, pos, leader in (("left", 432 if nivel == 1 else 1000, None), ("right", 9360, "none")):
            tab = OxmlElement("w:tab")
            tab.set(qn("w:val"), val)
            tab.set(qn("w:pos"), str(pos))
            if leader:
                tab.set(qn("w:leader"), leader)
            tabs.append(tab)
        ppr.append(tabs)
        espacio = OxmlElement("w:spacing")
        espacio.set(qn("w:before"), "240")
        espacio.set(qn("w:after"), "60")
        ppr.append(espacio)
        sangria = OxmlElement("w:ind")
        sangria.set(qn("w:start"), "0" if nivel == 1 else "432")
        ppr.append(sangria)
        return ppr

    @staticmethod
    def _rpr():
        rpr = OxmlElement("w:rPr")
        fuentes = OxmlElement("w:rFonts")
        for nombre in ("ascii", "hAnsi", "eastAsia", "cs"):
            fuentes.set(qn("w:" + nombre), "Times New Roman")
        rpr.append(fuentes)
        for etiqueta in ("w:sz", "w:szCs"):
            tamano = OxmlElement(etiqueta)
            tamano.set(qn("w:val"), "20")
            rpr.append(tamano)
        return rpr


class CuerpoVision(du.Cuerpo):
    """Añade tablas al flujo del cuerpo, conservando las de la plantila."""

    def tabla_etiquetas(self, prototipo, valores):
        tabla = copy.deepcopy(prototipo)
        for fila, valor in zip(tabla.findall(qn("w:tr")), valores):
            celdas = fila.findall(qn("w:tc"))
            du.poner_texto(celdas[1].find(qn("w:p")), valor)
        return self._agregar(tabla)

    def _tabla_columnas(self, prototipo, numero, cabecera):
        tabla = copy.deepcopy(prototipo)
        for fila in tabla.findall(qn("w:tr")):
            celdas = fila.findall(qn("w:tc"))
            for celda in celdas:
                parrafos = celda.findall(qn("w:p"))
                for parrafo in parrafos[1:]:
                    celda.remove(parrafo)
            while len(celdas) < numero:
                nueva = copy.deepcopy(celdas[-1])
                celdas[-1].addnext(nueva)
                celdas = fila.findall(qn("w:tc"))
        rejilla = tabla.find(qn("w:tblGrid"))
        columnas = rejilla.findall(qn("w:gridCol"))
        ancho = sum(int(c.get(qn("w:w"))) for c in columnas) // numero
        for columna in columnas:
            rejilla.remove(columna)
        for _ in range(numero):
            columna = OxmlElement("w:gridCol")
            columna.set(qn("w:w"), str(ancho))
            rejilla.append(columna)
        for celda in tabla.findall(qn("w:tr"))[0].findall(qn("w:tc")):
            tcpr = celda.find(qn("w:tcPr"))
            if tcpr is not None:
                for sombra in tcpr.findall(qn("w:shd")):
                    tcpr.remove(sombra)
        for rpr in tabla.iter(qn("w:rPr")):
            for color in rpr.findall(qn("w:color")):
                color.set(qn("w:val"), "000000")
            for etiqueta in ("w:i", "w:iCs"):
                for cursiva in rpr.findall(qn(etiqueta)):
                    cursiva.set(qn("w:val"), "0")
        for celda, valor in zip(tabla.findall(qn("w:tr"))[0].findall(qn("w:tc")), cabecera):
            du.poner_texto(celda.find(qn("w:p")), valor)
        return tabla

    def tabla_datos(self, prototipo, filas):
        du.llenar_tabla(prototipo, filas)
        return self._agregar(prototipo)

    def imagen(self, ruta, ancho=Cm(16)):
        parrafo = self.doc.add_paragraph()
        parrafo.add_run().add_picture(str(ruta), width=ancho)
        return self._agregar(parrafo._p)


def construir(datos):
    c = datos["contenido"]
    doc = docx.Document(str(PLANTILLA))
    body = doc.element.body
    hijos = list(body)
    tablas = body.findall(qn("w:tbl"))

    # Portada
    du.poner_texto(buscar(hijos, T_PROYECTO), datos["proyecto"]["nombre"])
    du.poner_texto(buscar(hijos, T_VERSION), f"Versión {datos['documento']['version']}")
    for el in hijos:
        if el.tag == qn("w:p") and du.texto_de(el).strip().startswith(NOTA_PORTADA):
            # Ese párrafo lleva el salto de sección que separa la portada del resto.
            du.poner_texto(el, "")
            ppr = el.find(qn("w:pPr"))
            if ppr is not None:
                borde = ppr.find(qn("w:pBdr"))
                if borde is not None:
                    ppr.remove(borde)

    # Historial e índice
    du.llenar_tabla(tablas[0], [[r[k] for k in ("fecha", "version", "descripcion", "autor")]
                                for r in datos["historial"]])
    du.poner_texto(buscar(hijos, T_INDICE), INDICE)
    indice = IndiceVision(body.find(qn("w:sdt")))

    # Encabezados y pies
    for parte, _ in du.partes_encabezado_pie(doc):
        reemplazar_marcadores(parte, {
            "<Nombre de la institución>": datos["proyecto"]["empresa"],
            "<Nombre del Proyecto>": datos["proyecto"]["nombre"],
            "<1.0>": datos["documento"]["version"],
            "<dd/mmm/yy>": datos["documento"]["fecha"],
            "<identificador de documento>": datos["proyecto"]["identificador"],
        })

    # Cuerpo
    pos = next(i for i, el in enumerate(hijos)
               if el.tag == qn("w:p") and du.texto_de(el).strip() == INDICE)
    titulo_cuerpo = next(el for el in hijos[pos + 1:]
                         if el.tag == qn("w:p") and du.texto_de(el).strip() == TITULO)
    cuerpo = CuerpoVision(
        doc, hijos[hijos.index(titulo_cuerpo) + 1],
        {1: buscar(hijos, T_H1), 2: buscar(hijos, T_H2)},
        modelo_cuerpo(buscar_prefijo(hijos, INICIO_CUERPO)), nivel_indice=2,
    )

    def prose(lista, titulo=None):
        if titulo:
            cuerpo.titulo(2, titulo)
        for texto in lista:
            cuerpo.texto(texto)

    intro = c["introduccion"]
    cuerpo.titulo(1, "Introducción")
    prose(intro["texto"])
    prose(intro["objetivo_alcance"], "Objetivo y alcance")
    prose(intro["definiciones"], "Definiciones, acrónimos y abreviaturas")
    prose(intro["referencias"], "Referencias y trabajo relacionado")

    posicionamiento = c["posicionamiento"]
    cuerpo.titulo(1, "Posicionamiento")
    cuerpo.titulo(2, "Planteamiento del problema")
    cuerpo.tabla_etiquetas(tablas[1], [posicionamiento["problema"][k] for k in PROBLEMA])
    cuerpo.titulo(2, "Declaración de posición del producto")
    cuerpo.tabla_etiquetas(tablas[2], [posicionamiento["declaracion"][k] for k in DECLARACION])

    partes = c["partes_interesadas_usuarios"]
    cuerpo.titulo(1, "Descripciones de partes interesadas y usuarios")
    prose(partes["texto"])
    prose(partes["demograficos"], "Datos demográficos del mercado")
    cuerpo.titulo(2, "Resumen de partes interesadas")
    cuerpo.tabla_datos(copy.deepcopy(tablas[3]), [[i[k] for k in ("nombre", "representaciones", "responsabilidades")]
                                                    for i in partes["interesados"]])
    cuerpo.titulo(2, "Resumen de usuarios")
    cuerpo.tabla_datos(copy.deepcopy(tablas[4]), [[u[k] for k in ("nombre", "descripcion", "responsabilidades",
                                                                  "parte_interesada")] for u in partes["usuarios"]])
    prose(partes["entorno"], "Entorno de usuario")
    prose(partes["alternativas"], "Alternativas y competencia")

    vision = c["vision_general"]
    cuerpo.titulo(1, "Visión general del producto")
    prose(vision["texto"])
    prose(vision["perspectiva"], "Perspectiva del Producto")
    prose(vision["suposiciones_dependencias"], "Suposiciones y Dependencias")

    caract = c["caracteristicas"]
    cuerpo.titulo(1, "Características del producto")
    prose(caract["texto"])
    for perfil in caract["por_perfil"]:
        prose(perfil["descripciones"], perfil["perfil"])
    prose(caract["modelo_casos_uso"], "Modelo de casos de uso")
    cuerpo.titulo(2, "Diagrama de casos de uso")
    if caract.get("diagrama_imagen"):
        cuerpo.imagen(caract["diagrama_imagen"])
    else:
        for texto in caract.get("diagrama", []):
            cuerpo.texto(texto)
    cuerpo.titulo(2, "Descripción de casos de uso")
    tabla_casos = cuerpo._tabla_columnas(tablas[3], 6,
                                         ["Actor", "Caso de uso", "Prioridad", "Beneficio", "Esfuerzo", "Riesgo"])
    cuerpo.tabla_datos(tabla_casos, [[f[k] for k in ("actor", "caso_uso", "prioridad", "beneficio",
                                                    "esfuerzo", "riesgo")] for f in caract["casos_uso"]])

    restricciones = c["restricciones"]
    cuerpo.titulo(1, "Restricciones")
    prose(restricciones["texto"])
    cuerpo.titulo(2, "Requerimientos no funcionales")
    for req in restricciones["requerimientos_no_funcionales"]:
        cuerpo.texto(f"{req['tipo']}: {req['descripcion']}")

    cuerpo.titulo(1, "Requisitos de documentación")
    prose(c["requisitos_documentacion"])

    indice.escribir(cuerpo.indice)
    du.poner_idioma(doc)
    du.propiedades(doc, TITULO, datos)
    return du.DocumentoDocx(doc, indice, cuerpo.indice)


TIPO = cli.TipoDocumento(
    descripcion=__doc__,
    extension=".docx",
    esquema_contenido=ESQUEMA,
    validar=validar,
    campos=campos,
    reglas=[],
    lint_extra=lint_extra,
    construir=construir,
    salida_por_defecto=lambda d: SALIDA,
    textos=verificar.textos_docx,
    guias=verificar.guias_de(verificar.textos_docx(PLANTILLA)),
    seccion_registro=lambda d: TITULO,
    etiquetas_en=ETIQUETAS_EN,
)

if __name__ == "__main__":
    sys.exit(cli.ejecutar(TIPO))
