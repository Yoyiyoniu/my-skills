"""Utilidades para escribir archivos .puml. Solo biblioteca estándar."""
import re
import tempfile
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from . import salida


@dataclass
class Archivo:
    """Un .puml por escribir: carpeta por defecto, nombre sin extensión, tipo y texto."""
    carpeta: str
    nombre: str
    tipo: str
    texto: str


def identificador(texto):
    """Convierte un nombre en un id de PlantUML: sin espacios, signos ni acentos."""
    base = unicodedata.normalize("NFD", texto)
    base = "".join(c for c in base if unicodedata.category(c) != "Mn")
    return re.sub(r"\W", "", base)


def nombre_archivo(base, matricula=None):
    return f"{matricula}-{base}.puml" if matricula else f"{base}.puml"


def rutas(archivos, matricula, carpeta=None):
    return [Path(carpeta or a.carpeta) / nombre_archivo(a.nombre, matricula) for a in archivos]


def escribir(archivos, destinos, sobrescribir):
    """Escribe todos o ninguno: comprueba los destinos antes de tocar el primero."""
    for destino in destinos:
        salida.comprobar_destino(destino, sobrescribir)
    with tempfile.TemporaryDirectory(prefix="rup-puml-") as carpeta:
        temporales = []
        for i, archivo in enumerate(archivos):
            temporal = Path(carpeta) / f"{i}.puml"
            temporal.write_text(archivo.texto, encoding="utf-8")
            temporales.append(temporal)
        for temporal, destino in zip(temporales, destinos):
            salida.mover(temporal, destino)
