"""Realización de casos de uso de diseño (práctica 8): validador, generador y coherencia."""
import copy
import json

import pytest
from conftest import SKILLS, cargar_generador, ejemplo

from rup_comun import validar_puml as v

DS = """@startuml
title DDS Prestar libros
hide footbox
autonumber
actor Bibliotecario
boundary "Pantalla Préstamos" as UI
control "Control Préstamos" as CTRL
database "BD Préstamos" as BD

Bibliotecario -> UI : Ingresar a préstamos
UI -> CTRL : obtenerPrestamos()
CTRL -> BD : consultarPrestamos()
BD --> CTRL : lista de préstamos
@enduml
"""

DC = """@startuml
title DDC Prestar libros
hide circle

class "Pantalla Préstamos" as PantallaPrestamos <<boundary>> {
}
class "Control Préstamos" as ControlPrestamos <<control>> {
  + obtenerPrestamos()
}
class "BD Préstamos" as BDPrestamos <<entity>> {
  + consultarPrestamos()
  - prestamos : Prestamo [0..*]
}
PantallaPrestamos "1" -- "1" ControlPrestamos
ControlPrestamos "1" -- "1" BDPrestamos
@enduml
"""


@pytest.fixture(scope="session")
def dis():
    return cargar_generador("rup-diagrama-secuencias-diseno")


@pytest.fixture
def d_dis():
    return copy.deepcopy(ejemplo("rup-diagrama-secuencias-diseno"))


def correr_dis(modulo, datos, tmp_path, *extra, registro=True):
    datos = copy.deepcopy(datos)
    datos["redaccion"] = {"humanizer_aplicado": True}
    entrada_json = tmp_path / "e.json"
    entrada_json.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    if registro:
        titulo = modulo.TIPO.seccion_registro(datos)
        terminos = modulo.TIPO.terminos_registro(datos) or []
        respuestas = "".join(f"| {i} | hoy | ¿Dónde se guarda? | {n} |\n" for i, n in enumerate(terminos, 1))
        (tmp_path / "preguntas-respuestas.md").write_text(
            f"## {titulo}\n\nSin preguntas.\n\n## Bases de datos\n\n{respuestas}", encoding="utf-8")
    args = [str(entrada_json), *extra]
    if not registro:
        args.append("--borrador")
    args += ["--salida", str(tmp_path / "out")]
    import subprocess
    r = subprocess.run(["python3", str(SKILLS / "rup-diagrama-secuencias-diseno" / "scripts" / "generar.py"), *args],
                       capture_output=True, text=True)
    return r.returncode, r.stdout + r.stderr


# Detección y reglas del validador

def test_detectar_diseno():
    assert v.detectar(DS) == v.DISENO_SEC
    assert v.detectar(DC) == v.DISENO_CLASES
    assert v.detectar(DS.replace("DDS", "X")) != v.DISENO_SEC


def test_ds_limpio():
    assert v.analizar(DS) == []


def test_dc_limpio():
    assert v.analizar(DC) == []


def test_dd1_snake_entre_objetos():
    assert any(p.regla == "DD1" and p.nivel == v.ERROR
               for p in v.analizar(DS.replace("obtenerPrestamos()", "obtener_prestamos()")))


def test_dd1_prosa_entre_objetos():
    assert any(p.regla == "DD1" for p in v.analizar(DS.replace("obtenerPrestamos()", "obtener préstamos")))


def test_m2_firma_con_actor():
    assert any(p.regla == "M2" for p in v.analizar(DS.replace("Ingresar a préstamos", "ingresar_prestamos()")))


def test_m5_firma_en_respuesta():
    assert any(p.regla == "M5" for p in v.analizar(DS.replace("lista de préstamos", "listaPrestamos()")))


def test_dd3_atributo_sin_tipo():
    assert any(p.regla == "DD3" for p in v.analizar(DC.replace("prestamos : Prestamo [0..*]", "prestamos")))


def test_dd6_multiplicidad_solo_estrella():
    assert any(p.regla == "DD6" for p in v.analizar(DC.replace("0..*", "*")))


def test_dd2_metodo_snake():
    assert any(p.regla == "DD2" for p in v.analizar(DC.replace("+ obtenerPrestamos()", "+ obtener_prestamos()")))


# Coherencia DD4 y DD5

def test_coherencia_ok():
    assert v.coherencia_diseno(DS, DC) == []


def test_dd4_llamada_sin_metodo():
    problemas = v.coherencia_diseno(DS, DC.replace("+ obtenerPrestamos()\n", ""))
    assert any(p.regla == "DD4" and p.nivel == v.ERROR for p in problemas)


def test_dd5_metodo_sin_llamadas():
    dc = DC.replace("+ obtenerPrestamos()\n", "+ obtenerPrestamos()\n  + metodoSuelto()\n")
    assert any(p.regla == "DD5" and p.nivel == v.AVISO for p in v.coherencia_diseno(DS, dc))


def test_externo_no_exige_metodo():
    ds = DS.replace(
        "actor Bibliotecario\n",
        'actor Bibliotecario\nactor "Sistema de Inscripción" as EXT\n',
    ).replace("CTRL -> BD : consultarPrestamos()", "CTRL -> EXT : consultarPrestamos()")
    assert not any(p.regla == "DD4" for p in v.coherencia_diseno(ds, DC))
    assert v.errores(v.analizar(ds, v.DISENO_SEC)) == []


def test_dds_con_estereotipo():
    ds = DS.replace("database", 'entity "Prestamo" as Prestamo <<entity>>\ndatabase')
    assert ("DD-ESTEREOTIPO", v.ERROR) in {(p.regla, p.nivel) for p in v.analizar(ds, v.DISENO_SEC)}


# Generador

def test_ejemplo_valido(dis, d_dis):
    assert dis.validar({"proyecto": {"nombre": "x"}, "contenido": d_dis["contenido"]}) == []


def test_rechaza_firma_snake(dis, d_dis):
    d_dis["contenido"]["subflujos"][0]["mensajes"][1]["firma"] = "obtener_prestamos()"
    errores = dis.validar({"proyecto": {"nombre": "x"}, "contenido": d_dis["contenido"]})
    assert any("camelCase" in e for e in errores)


def test_rechaza_texto_entre_objetos(dis, d_dis):
    m = d_dis["contenido"]["subflujos"][0]["mensajes"][1]
    m["texto"] = m.pop("firma")
    errores = dis.validar({"proyecto": {"nombre": "x"}, "contenido": d_dis["contenido"]})
    assert any("firma Java" in e for e in errores)


def test_rechaza_firma_con_actor(dis, d_dis):
    m = d_dis["contenido"]["subflujos"][0]["mensajes"][0]
    m["firma"] = m.pop("texto")
    errores = dis.validar({"proyecto": {"nombre": "x"}, "contenido": d_dis["contenido"]})
    assert any("pros" in e for e in errores)


def test_dd4_llamada_sin_metodo_json(dis, d_dis):
    d_dis["contenido"]["clases"][1]["metodos"] = []
    h = dis.cruces(d_dis)
    assert any(x.regla == "DD4" and x.nivel == "bloquea" for x in h)


def test_dd5_metodo_sin_llamadas_json(dis, d_dis):
    d_dis["contenido"]["clases"][1]["metodos"].append({"firma": "metodoSuelto()"})
    h = dis.cruces(d_dis)
    assert any(x.regla == "DD5" and x.nivel == "avisa" for x in h)


def test_generacion_y_nombres(dis, d_dis, tmp_path):
    codigo, salida = correr_dis(dis, d_dis, tmp_path, registro=True)
    assert codigo == 0, salida
    assert (tmp_path / "out" / "DDS Prestar libros.puml").exists()
    assert (tmp_path / "out" / "DDC Prestar libros.puml").exists()


def test_matricula_dds_ddc(dis, d_dis, tmp_path):
    d_dis["matricula"] = "123456"
    codigo, salida = correr_dis(dis, d_dis, tmp_path, registro=True)
    assert codigo == 0, salida
    nombres = sorted(p.name for p in (tmp_path / "out").iterdir())
    assert nombres == ["123456-DDC Prestar libros.puml", "123456-DDS Prestar libros.puml"]


def test_sobrescribir_protege(dis, d_dis, tmp_path):
    assert correr_dis(dis, d_dis, tmp_path)[0] == 0
    codigo, salida = correr_dis(dis, d_dis, tmp_path)
    assert codigo == 1 and "sobrescribir" in salida
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == ["DDC Prestar libros.puml",
                                                                   "DDS Prestar libros.puml"]


def test_dds_sin_estereotipos_y_base_al_final(dis, d_dis):
    dds = dis.construir(d_dis)[0].texto.splitlines()
    declaraciones = [l for l in dds if l.split(" ")[0] in ("actor", "boundary", "control", "entity", "database")]
    assert not any("<<" in l for l in declaraciones)
    assert declaraciones[-1].startswith("database ")


def test_dds_jerarquia_de_participantes(dis, d_dis):
    tipos = [l.split(" ")[0] for l in dis.construir(d_dis)[0].texto.splitlines() if l.split(" ")[0] in
             ("actor", "boundary", "control", "entity", "database")]
    assert tipos == ["actor", "actor", "boundary", "control", "entity", "entity", "entity", "database"]


def test_puml_generado_valida(dis, d_dis, tmp_path):
    assert correr_dis(dis, d_dis, tmp_path)[0] == 0
    for nombre in sorted((tmp_path / "out").iterdir()):
        assert v.analizar(nombre.read_text(encoding="utf-8")) == [], nombre
    ds = next(p for p in (tmp_path / "out").iterdir() if p.name.startswith("DDS"))
    dc = next(p for p in (tmp_path / "out").iterdir() if p.name.startswith("DDC"))
    assert v.coherencia_diseno(ds.read_text(encoding="utf-8"), dc.read_text(encoding="utf-8")) == []


# Prellenado --desde

def test_prellenado(dis, tmp_path):
    destino = tmp_path / "diseno.json"
    r = dis.prellenar([str(destino), "--desde", str(SKILLS / "rup-diagrama-secuencias" / "assets" / "ejemplo.json")])
    assert r == 0
    d = json.loads(destino.read_text(encoding="utf-8"))
    firmas = [m["firma"] for m in d["contenido"]["clases"][0]["metodos"]]
    assert firmas == ["obtenerPrestamos()", "validarUsuario(usuario)", "registrarPrestamo(usuario, libros)",
                      "obtenerPrestamo(id)"]
    base = next(c for c in d["contenido"]["clases"] if c["nombre"] == "BDPrestamos")
    assert all("[PENDIENTE: argumentos]" in m["firma"] for m in base["metodos"])


def test_prellenado_deja_analisis_intacto(tmp_path):
    analisis = SKILLS / "rup-diagrama-secuencias" / "assets" / "ejemplo.json"
    antes = analisis.read_bytes()
    destino = tmp_path / "diseno.json"
    from conftest import cargar_generador
    dis = cargar_generador("rup-diagrama-secuencias-diseno")
    assert dis.prellenar([str(destino), "--desde", str(analisis)]) == 0
    assert analisis.read_bytes() == antes


def test_prellenado_no_pisa(tmp_path):
    destino = tmp_path / "diseno.json"
    destino.write_text("{}")
    from conftest import cargar_generador
    dis = cargar_generador("rup-diagrama-secuencias-diseno")
    assert dis.prellenar([str(destino), "--desde", str(SKILLS / "rup-diagrama-secuencias" / "assets" / "ejemplo.json")]) == 1
    assert destino.read_text(encoding="utf-8") == "{}"


def con_ref_dis(d_dis):
    c = d_dis["contenido"]
    s = copy.deepcopy(c["subflujos"][0])
    s["nombre"], s["flujo"] = "Otro", "Otro"
    c["subflujos"][0]["mensajes"].append({"ref": "Otro", "sobre": ["Pantalla Préstamos", "Control Préstamos"]})
    c["subflujos"].append(s)
    return d_dis


@pytest.mark.parametrize("matricula,prefijo", [(None, ""), ("123456", "123456-")])
def test_un_archivo_por_subflujo_en_el_dds(dis, d_dis, tmp_path, matricula, prefijo):
    if matricula:
        d_dis["matricula"] = matricula
    codigo, salida = correr_dis(dis, con_ref_dis(d_dis), tmp_path)
    assert codigo == 0, salida
    assert sorted(p.name for p in (tmp_path / "out").iterdir()) == [
        f"{prefijo}DDC Prestar libros.puml", f"{prefijo}DDS Prestar libros - Otro.puml", f"{prefijo}DDS Prestar libros.puml"]


def test_ref_a_un_subflujo_en_el_dds(dis, d_dis):
    c = con_ref_dis(d_dis)["contenido"]
    assert dis.validar({"proyecto": {"nombre": "x"}, "contenido": c}) == []
    archivos = dis.construir(d_dis)
    assert [a.nombre for a in archivos] == ["DDS Prestar libros", "DDS Prestar libros - Otro", "DDC Prestar libros"]
    caso = archivos[0].texto.splitlines()
    assert "== Otro ==" in caso and not any(l.strip().startswith("ref ") for l in caso)
    assert v.analizar(archivos[0].texto, v.DISENO_SEC) == []
    assert not any(v.errores(v.analizar(a.texto, a.tipo)) for a in archivos)


def test_el_actor_que_inicia_va_primero_en_el_dds(dis, d_dis):
    c = d_dis["contenido"]
    c["participantes"].insert(2, {"nombre": "Supervisor", "tipo": "actor"})
    c["subflujos"] = [{"nombre": "Revisar", "flujo": "principal", "mensajes": [
        {"de": "Supervisor", "a": "Pantalla Préstamos", "texto": "Revisar préstamos"}]}]
    assert dis.construir(d_dis)[0].texto.splitlines()[4] == "actor Supervisor"
