"""Flujo común de los generadores de diagramas. Solo biblioteca estándar."""
import argparse
import json
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import entrada, lint, puml, registro, validar_puml
from .entrada import Opcional
from .lint import BLOQUEA, Hallazgo
from .render import ErrorGeneracion

ESQUEMA_BASE = {
    "proyecto": {"nombre": str, "siglas": Opcional(str)},
    "matricula": Opcional(str),
    "redaccion": Opcional({"humanizer_aplicado": bool}),
    "fuentes": Opcional({"caso_de_uso": Opcional(str), "dominio": Opcional(str)}),
}


@dataclass
class TipoDiagrama:
    descripcion: str
    esquema_contenido: object
    validar: Callable           # datos -> [errores]
    campos: Callable            # datos -> [lint.Campo] con la prosa
    cruces: Callable            # datos -> [lint.Hallazgo]
    construir: Callable         # datos -> [puml.Archivo]
    seccion_registro: Callable  # datos -> título de su sección en el registro
    terminos_registro: Callable = None  # datos -> nombres que deben salir de una respuesta registrada
    rutas: Callable = None      # (datos, archivos, carpeta) -> [Path]; por defecto, puml.rutas con la matrícula


def cargar_fuente(datos, clave):
    """Devuelve (contenido, hallazgos) del JSON indicado en fuentes.<clave>."""
    ruta = datos.get("fuentes", {}).get(clave)
    if not ruta:
        return None, []
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))["contenido"], []
    except (OSError, ValueError, KeyError) as e:
        return None, [Hallazgo(f"fuentes.{clave}", ruta, "FUENTE", f"No se pudo leer la fuente: {e}", BLOQUEA)]


def clases_del_dominio(contenido):
    return {c["nombre"] for c in contenido["clases"]}


def validar_entrada(tipo, datos):
    if not isinstance(datos, dict):
        raise entrada.ErrorEntrada(["El JSON debe ser un objeto"])
    errores = entrada.validar_esquema(datos, {**ESQUEMA_BASE, "contenido": tipo.esquema_contenido})
    if errores:
        raise entrada.ErrorEntrada(errores)
    errores = tipo.validar(datos)
    if errores:
        raise entrada.ErrorEntrada(errores)


def motivos_finales(tipo, datos, hallazgos, ruta_registro):
    """Motivos que impiden una versión final. En borrador pasan a ser avisos."""
    motivos = [str(h) for h in lint.bloqueos(hallazgos)]
    motivos += [f"Pendiente en {r}: {m}" for r, m in entrada.pendientes(datos)]
    if tipo.campos(datos) and not entrada.humanizer_declarado(datos):
        motivos.append("Falta pasar las descripciones por la skill humanizer y declarar redaccion.humanizer_aplicado: true")
    motivos += registro.problemas(ruta_registro, tipo.seccion_registro(datos))
    if tipo.terminos_registro:
        motivos += registro.terminos_ausentes(ruta_registro, [tipo.seccion_registro(datos), registro.BASES_DE_DATOS],
                                              tipo.terminos_registro(datos))
    return motivos


def _imprimir(titulo, lineas):
    if lineas:
        print(titulo)
        for linea in lineas:
            print(f"  - {linea}")


def ejecutar(tipo, argv=None):
    p = argparse.ArgumentParser(description=tipo.descripcion)
    p.add_argument("entrada", help="archivo JSON con el contenido")
    p.add_argument("--salida", help="carpeta de salida (por defecto, la del tipo de diagrama en docs/)")
    p.add_argument("--borrador", action="store_true", help="admite pendientes y falta de registro; no es versión final")
    p.add_argument("--sobrescribir", action="store_true", help="reemplaza los archivos de salida si existen")
    p.add_argument("--registro", help="registro de preguntas y respuestas (por defecto, junto al JSON)")
    p.add_argument("--solo-lint", action="store_true", help="revisa el JSON sin crear ningún archivo")
    a = p.parse_args(argv)
    try:
        datos = entrada.cargar(a.entrada)
        validar_entrada(tipo, datos)
        archivos = tipo.construir(datos)
        problemas = [(x.nombre, q) for x in archivos for q in validar_puml.analizar(x.texto, x.tipo)]
        errores = [f"{n}: {q}" for n, q in problemas if q.nivel == validar_puml.ERROR]
        if errores:
            _imprimir("Errores en el diagrama:", errores)
            return 1
        hallazgos = lint.revisar(tipo.campos(datos), lint.REGLAS_COMUNES) + tipo.cruces(datos)
        motivos = motivos_finales(tipo, datos, hallazgos, a.registro or registro.ruta_por_defecto(a.entrada))
        avisos = [str(h) for h in lint.avisos(hallazgos)] + [f"{n}: {q}" for n, q in problemas]
        _imprimir("Avisos:", avisos)
        if a.solo_lint:
            _imprimir("Bloquean la versión final:", motivos)
            print(f"Lint: {len(motivos)} bloqueos, {len(avisos)} avisos")
            return 1 if motivos else 0
        if motivos and not a.borrador:
            _imprimir("No se generó el diagrama:", motivos)
            return 1
        destinos = tipo.rutas(datos, archivos, a.salida) if tipo.rutas else puml.rutas(archivos, datos.get("matricula"), a.salida)
        puml.escribir(archivos, destinos, a.sobrescribir)
    except entrada.ErrorEntrada as e:
        _imprimir("Errores en el JSON:", e.errores)
        return 1
    except ErrorGeneracion as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    if a.borrador:
        _imprimir("BORRADOR, no es versión final:", motivos)
    for destino in destinos:
        print(f"Generado: {destino}")
    return 0
