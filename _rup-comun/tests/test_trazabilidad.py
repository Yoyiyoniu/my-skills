import json
import subprocess
import sys
from pathlib import Path

import pytest

import auditar_trazabilidad as at

CASO = "Pagar renta"
DISENO = "docs/Diagramas de diseño de secuencias y clases"


def _json(raiz, ruta, contenido):
    archivo = raiz / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(json.dumps({"contenido": contenido}, ensure_ascii=False), encoding="utf-8")


def _texto(raiz, ruta, texto):
    archivo = raiz / ruta
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text(texto, encoding="utf-8")


def _secuencia(caso, flujo_alterno="Pago rechazado", entidades=None):
    contenido = {
        "caso_de_uso": caso,
        "participantes": [{"nombre": "BDCobros", "tipo": "basedatos", "guarda": ["Cobro"]}],
        "subflujos": [{"nombre": caso, "flujo": "principal", "mensajes": [
            {"fragmento": "alt", "ramas": [
                {"condicion": "Pago aceptado", "flujo": "principal", "mensajes": []},
                {"condicion": flujo_alterno, "flujo": flujo_alterno, "mensajes": []},
            ]},
        ]}],
    }
    if entidades is not None:
        contenido["entidades"] = [{"nombre": e} for e in entidades]
    return contenido


@pytest.fixture
def raiz(tmp_path):
    """Proyecto mínimo coherente: un caso de uso con toda su cadena."""
    _json(tmp_path, f"docs/rup/fuentes/UCS {CASO}.json", {
        "nombre": CASO, "actores": ["Arrendatario"],
        "descripcion": "El Arrendatario paga su renta y el cobro queda Pagado.",
        "flujos_alternos": [{"nombre": "Pago rechazado"}],
        "requerimientos_especiales": [{"nombre": "Pago con tarjeta", "descripcion": "..."}],
    })
    _json(tmp_path, "docs/rup/fuentes/DV Documento de Visión.json",
          {"caracteristicas": {"casos_uso": [{"caso_uso": CASO}]}})
    _json(tmp_path, "docs/rup/fuentes/GLOSARIO Glosario SGI.json",
          {"terminos": [{"termino": "Arrendatario", "definicion": "..."}]})
    _json(tmp_path, "docs/rup/fuentes/SUPL Especificaciones Suplementarias.json",
          {"funcionalidad": [{"nombre": "Pago con tarjeta", "descripcion": "..."}]})
    _json(tmp_path, "docs/diagramas/fuentes/Modelo clase dominio.json",
          {"clases": [{"nombre": "Cobro"}, {"nombre": "Arrendatario"}]})
    _texto(tmp_path, "docs/diagrama-clases/Modelo clase dominio.puml",
           "@startuml\nclass Cobro {\n}\nclass Arrendatario {\n}\n@enduml\n")
    _json(tmp_path, "docs/diagramas/fuentes/DE Cobro.json",
          {"clase": "Cobro", "estados": [{"nombre": "Pagado"}]})
    _texto(tmp_path, "docs/diagrama-casos-de-uso/Modelo de casos de uso SGI.puml",
           f'@startuml\nusecase "{CASO}" as UC1\n@enduml\n')
    _json(tmp_path, f"docs/diagramas/fuentes/DS {CASO}.json", _secuencia(CASO))
    _json(tmp_path, f"docs/diagramas/fuentes/DDS {CASO}.json", _secuencia(CASO, entidades=["Cobro"]))
    _texto(tmp_path, f"docs/diagramas-secuencia/DS {CASO}.puml", "@startuml\n@enduml\n")
    _texto(tmp_path, f"docs/diagrama-clases/DC {CASO}.puml", "@startuml\n@enduml\n")
    _texto(tmp_path, f"{DISENO}/DDS/DDS {CASO}.puml", "@startuml\n@enduml\n")
    _texto(tmp_path, f"{DISENO}/DDC/DDC {CASO}.puml",
           '@startuml\nclass "Cobro" as Cobro <<entity>> {\n}\n@enduml\n')
    return tmp_path


def _reglas(raiz, nivel=None):
    _, hallazgos = at.auditar(raiz)
    return [h.regla for h in hallazgos if nivel is None or h.nivel == nivel]


# 1. Carga y reporte

def test_proyecto_coherente_sin_hallazgos(raiz):
    assert at.auditar(raiz)[1] == []
    assert at.main(["--raiz", str(raiz)]) == 0


def test_dds_en_carpeta_del_caso_con_subflujos(raiz):
    (raiz / f"{DISENO}/DDS/DDS {CASO}.puml").unlink()
    _texto(raiz, f"{DISENO}/DDS/{CASO}/DDS {CASO}.puml", "@startuml\n@enduml\n")
    _texto(raiz, f"{DISENO}/DDS/{CASO}/DDS {CASO} - Consultar pago.puml", "@startuml\n@enduml\n")
    _texto(raiz, f"docs/diagramas-secuencia/DS {CASO} - Consultar pago.puml", "@startuml\n@enduml\n")
    assert at.auditar(raiz)[1] == []


def test_subflujo_de_un_caso_inexistente_es_huerfano(raiz):
    _texto(raiz, "docs/diagramas-secuencia/DS Caso fantasma - Consultar.puml", "@startuml\n@enduml\n")
    assert "T2" in _reglas(raiz)


def test_json_roto_da_t0_y_sigue(raiz):
    _texto(raiz, f"docs/diagramas/fuentes/DS {CASO}.json", "{roto")
    _texto(raiz, f"{DISENO}/DDC/DDC {CASO}.puml", '@startuml\nclass "X" as Propiedad <<entity>>\n@enduml\n')
    reglas = _reglas(raiz)
    assert "T0" in reglas and "T5" in reglas


def test_json_sin_campo_da_t0(raiz):
    _json(raiz, "docs/rup/fuentes/GLOSARIO Glosario SGI.json", {"otro": []})
    assert "T0" in _reglas(raiz, at.BLOQUEO)


def test_bloqueo_sale_con_1_y_json(raiz, capsys):
    (raiz / f"{DISENO}/DDS/DDS {CASO}.puml").unlink()
    assert at.main(["--raiz", str(raiz), "--json"]) == 1
    salida = json.loads(capsys.readouterr().out)
    assert salida["matriz"][0]["DDS"] is False
    assert {"ruta", "regla", "mensaje", "nivel"} <= set(salida["hallazgos"][0])


def test_no_modifica_archivos(raiz):
    antes = {p: p.read_bytes() for p in raiz.rglob("*") if p.is_file()}
    at.main(["--raiz", str(raiz)])
    assert {p: p.read_bytes() for p in raiz.rglob("*") if p.is_file()} == antes


# 2. Cadena y flujos

def test_dc_faltante_es_t1(raiz):
    (raiz / f"docs/diagrama-clases/DC {CASO}.puml").unlink()
    assert _reglas(raiz) == ["T1"]


def test_nombre_distinto_en_modelo_es_t1_y_t2(raiz):
    _texto(raiz, "docs/diagrama-casos-de-uso/Modelo de casos de uso SGI.puml",
           '@startuml\nusecase "Pagar" as UC1\n@enduml\n')
    assert sorted(_reglas(raiz)) == ["T1", "T2"]


def test_punto_de_extension_no_es_caso_de_uso(raiz):
    _texto(raiz, "docs/diagrama-casos-de-uso/Modelo de casos de uso SGI.puml",
           f'@startuml\nusecase "{CASO}" as UC1\n'
           'usecase "Punto de extensión:\\nX (paso 4)" as EP_X <<extension point>>\n@enduml\n')
    assert _reglas(raiz) == []


def test_ds_sin_ucs_es_huerfano(raiz):
    _texto(raiz, "docs/diagramas-secuencia/DS Reservar inmueble.puml", "@startuml\n@enduml\n")
    assert _reglas(raiz) == ["T2"]


def test_flujo_alterno_sin_fragmento_es_t3(raiz):
    _json(raiz, f"docs/diagramas/fuentes/DDS {CASO}.json",
          _secuencia(CASO, flujo_alterno="Otro", entidades=["Cobro"]))
    assert sorted(_reglas(raiz)) == ["T3", "T4"]


def test_fragmento_anidado_cuenta(raiz):
    ds = _secuencia(CASO, flujo_alterno="Pago duplicado")
    ds["subflujos"][0]["mensajes"][0]["ramas"][0]["mensajes"] = [
        {"fragmento": "opt", "ramas": [{"condicion": "Pago rechazado", "flujo": "Pago rechazado", "mensajes": []}]}]
    _json(raiz, f"docs/diagramas/fuentes/DS {CASO}.json", ds)
    _, hallazgos = at.auditar(raiz)
    assert [(h.regla, h.fragmento) for h in hallazgos] == [("T4", "Pago duplicado")]


def test_rama_complementaria_no_cuenta(raiz):
    ds = _secuencia(CASO)
    ds["subflujos"][0]["mensajes"][0]["ramas"].append({"condicion": "Pago válido", "mensajes": []})
    _json(raiz, f"docs/diagramas/fuentes/DS {CASO}.json", ds)
    assert _reglas(raiz) == []


# 3. Dominio, vocabulario y RNF

def test_entidad_fuera_del_dominio_es_t5(raiz):
    _json(raiz, f"docs/diagramas/fuentes/DDS {CASO}.json", _secuencia(CASO, entidades=["Propiedad"]))
    _, hallazgos = at.auditar(raiz)
    assert [(h.regla, h.fragmento) for h in hallazgos] == [("T5", "Propiedad")]


def test_de_de_clase_inexistente_es_t6(raiz):
    _json(raiz, "docs/diagramas/fuentes/DE Cobro.json", {"clase": "Renta", "estados": []})
    assert _reglas(raiz) == ["T6"]


def test_dominio_puml_distinto_del_json_es_t7(raiz):
    _texto(raiz, "docs/diagrama-clases/Modelo clase dominio.puml",
           "@startuml\nclass Renta {\n}\nclass Arrendatario {\n}\n@enduml\n")
    _, hallazgos = at.auditar(raiz)
    assert [h.regla for h in hallazgos] == ["T7"]
    assert "Renta" in hallazgos[0].mensaje and "Cobro" in hallazgos[0].mensaje


def _segundo_ucs(raiz, especial="Pago con tarjeta"):
    """Otro UCS con su cadena completa y el mismo requerimiento especial."""
    otro = "Consultar recibos"
    _json(raiz, f"docs/rup/fuentes/UCS {otro}.json", {
        "nombre": otro, "actores": ["Arrendatario"], "descripcion": "El Arrendatario ve sus recibos.",
        "flujos_alternos": [], "requerimientos_especiales": [{"nombre": especial}]})
    _texto(raiz, "docs/diagrama-casos-de-uso/Modelo de casos de uso SGI.puml",
           f'@startuml\nusecase "{CASO}" as UC1\nusecase "{otro}" as UC2\n@enduml\n')
    _json(raiz, "docs/rup/fuentes/DV Documento de Visión.json",
          {"caracteristicas": {"casos_uso": [{"caso_uso": CASO}, {"caso_uso": otro}]}})
    for col, carpeta in (("DS", "docs/diagramas-secuencia"), ("DC", "docs/diagrama-clases"),
                         ("DDS", f"{DISENO}/DDS"), ("DDC", f"{DISENO}/DDC")):
        _texto(raiz, f"{carpeta}/{col} {otro}.puml", "@startuml\n@enduml\n")


def test_t8_t9_t10_no_bloquean(raiz):
    _segundo_ucs(raiz)
    _json(raiz, "docs/rup/fuentes/GLOSARIO Glosario SGI.json", {"terminos": []})
    _json(raiz, "docs/rup/fuentes/SUPL Especificaciones Suplementarias.json", {"funcionalidad": []})
    _json(raiz, "docs/diagramas/fuentes/DE Cobro.json", {"clase": "Cobro", "estados": [{"nombre": "EnMora"}]})
    _, hallazgos = at.auditar(raiz)
    assert sorted((h.regla, h.nivel) for h in hallazgos) == [
        ("T10", at.REVISION), ("T8", at.AVISO), ("T9", at.REVISION), ("T9", at.REVISION)]
    assert at.main(["--raiz", str(raiz)]) == 0


def test_especial_de_un_solo_ucs_no_exige_rnf(raiz):
    # U20 de rup-caso-de-uso: lo propio de un caso de uso se queda en su UCS.
    _json(raiz, "docs/rup/fuentes/SUPL Especificaciones Suplementarias.json", {"funcionalidad": []})
    assert _reglas(raiz) == []


def test_estado_camelcase_se_busca_por_palabras(raiz):
    _json(raiz, "docs/diagramas/fuentes/DE Cobro.json",
          {"clase": "Cobro", "estados": [{"nombre": "PagadoConRetraso"}]})
    _json(raiz, f"docs/rup/fuentes/UCS {CASO}.json", {
        "nombre": CASO, "actores": ["Arrendatario"], "descripcion": "Queda pagado con retraso.",
        "flujos_alternos": [{"nombre": "Pago rechazado"}],
        "requerimientos_especiales": [{"nombre": "Pago con tarjeta"}]})
    assert _reglas(raiz) == []


def test_script_se_ejecuta_como_comando(raiz):
    script = Path(at.__file__)
    r = subprocess.run([sys.executable, str(script), "--raiz", str(raiz)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert CASO in r.stdout


def test_especial_repetido_en_un_mismo_ucs_no_es_transversal(raiz):
    _json(raiz, f"docs/rup/fuentes/UCS {CASO}.json", {
        "nombre": CASO, "actores": ["Arrendatario"], "descripcion": "El cobro queda Pagado.",
        "flujos_alternos": [{"nombre": "Pago rechazado"}],
        "requerimientos_especiales": [{"nombre": "Pago con tarjeta"}, {"nombre": "pago con tarjeta"}]})
    _json(raiz, "docs/rup/fuentes/SUPL Especificaciones Suplementarias.json", {"funcionalidad": []})
    assert _reglas(raiz) == []
