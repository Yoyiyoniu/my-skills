"""Diagramas: base común, validador y las tres skills."""
import copy
import json
import os
import subprocess
import sys

import pytest
from conftest import SKILLS, cargar_generador, ejemplo

from rup_comun import diagramas, puml, validar_puml as v


@pytest.fixture(scope="session")
def dom():
    return cargar_generador("rup-diagrama-dominio")


@pytest.fixture(scope="session")
def sec():
    return cargar_generador("rup-diagrama-secuencias")


@pytest.fixture(scope="session")
def est():
    return cargar_generador("rup-diagrama-estados")


@pytest.fixture
def d_dom():
    return copy.deepcopy(ejemplo("rup-diagrama-dominio"))


@pytest.fixture
def d_sec():
    return copy.deepcopy(ejemplo("rup-diagrama-secuencias"))


@pytest.fixture
def d_est():
    return copy.deepcopy(ejemplo("rup-diagrama-estados"))


def correr(modulo, datos, tmp_path, *extra, registro=True):
    """Ejecuta el generador con su registro y devuelve (código, carpeta)."""
    datos = copy.deepcopy(datos)
    datos["redaccion"] = {"humanizer_aplicado": True}
    entrada_json = tmp_path / "e.json"
    entrada_json.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    if registro:
        titulo = modulo.TIPO.seccion_registro(datos)
        (tmp_path / "preguntas-respuestas.md").write_text(f"## {titulo}\n\nSin preguntas.\n", encoding="utf-8")
    salida = tmp_path / "out"
    return diagramas.ejecutar(modulo.TIPO, [str(entrada_json), "--salida", str(salida), *extra]), salida


def reglas(texto, tipo=None):
    return {(p.regla, p.nivel) for p in v.analizar(texto, tipo)}


SEC = "@startuml\nactor A\nboundary GUIx\ncontrol Controlx\nentity E\nactor S <<sistema>>\n{}\n@enduml\n"


# Base común

def test_paquete_sin_python_docx():
    codigo = (f"import sys; sys.path.insert(0, {str(SKILLS / '_rup-comun')!r}); "
              "from rup_comun import diagramas, validar_puml; assert 'docx' not in sys.modules")
    assert subprocess.run([sys.executable, "-I", "-c", codigo]).returncode == 0


@pytest.mark.parametrize("skill", ["rup-diagrama-dominio", "rup-diagrama-secuencias", "rup-diagrama-estados"])
def test_funciona_sin_herramientas_y_sin_imagenes(skill, tmp_path):
    vacia = tmp_path / "bin"
    vacia.mkdir()
    r = subprocess.run([sys.executable, "-I", str(SKILLS / skill / "scripts" / "generar.py"),
                        str(SKILLS / skill / "assets" / "ejemplo.json"), "--borrador", "--salida", str(tmp_path / "o")],
                       env={"PATH": str(vacia)}, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    archivos = list((tmp_path / "o").iterdir())
    assert archivos and all(a.suffix == ".puml" for a in archivos)


def test_nombre_con_y_sin_matricula():
    assert puml.nombre_archivo("DS Prestar libros", "123") == "123-DS Prestar libros.puml"
    assert puml.nombre_archivo("DS Prestar libros") == "DS Prestar libros.puml"


def test_matricula_en_la_salida(dom, d_dom, tmp_path):
    d_dom["matricula"] = "123"
    codigo, salida = correr(dom, d_dom, tmp_path)
    assert codigo == 0 and (salida / "123-Modelo clase dominio.puml").exists()


def test_campo_ausente_no_escribe(dom, d_dom, tmp_path, capsys):
    del d_dom["contenido"]["clases"][0]["nombre"]
    codigo, salida = correr_sin_titulo(dom, d_dom, tmp_path)
    assert codigo == 1 and "nombre" in capsys.readouterr().out and not salida.exists()


def correr_sin_titulo(modulo, datos, tmp_path):
    ruta = tmp_path / "e.json"
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return diagramas.ejecutar(modulo.TIPO, [str(ruta), "--salida", str(tmp_path / "out")]), tmp_path / "out"


def test_no_sobrescribe(dom, d_dom, tmp_path):
    assert correr(dom, d_dom, tmp_path)[0] == 0
    archivo = tmp_path / "out" / "Modelo clase dominio.puml"
    archivo.write_text("original", encoding="utf-8")
    assert correr(dom, d_dom, tmp_path)[0] == 1
    assert archivo.read_text(encoding="utf-8") == "original"
    assert correr(dom, d_dom, tmp_path, "--sobrescribir")[0] == 0


def test_todo_o_nada_con_varios_archivos(sec, d_sec, tmp_path):
    salida = tmp_path / "out"
    salida.mkdir()
    (salida / "DC Prestar libros.puml").write_text("original", encoding="utf-8")
    assert correr(sec, d_sec, tmp_path)[0] == 1
    assert [a.name for a in salida.iterdir()] == ["DC Prestar libros.puml"]


def test_error_en_diagrama_deja_intacto_el_destino(dom, d_dom, tmp_path):
    assert correr(dom, d_dom, tmp_path)[0] == 0
    archivo = tmp_path / "out" / "Modelo clase dominio.puml"
    antes = archivo.read_text(encoding="utf-8")
    d_dom["contenido"]["relaciones"][2]["mult_a"] = "varios"
    assert correr(dom, d_dom, tmp_path, "--sobrescribir")[0] == 1
    assert archivo.read_text(encoding="utf-8") == antes


def test_pendiente_solo_en_borrador(dom, d_dom, tmp_path):
    d_dom["contenido"]["relaciones"][2]["mult_a"] = "[PENDIENTE: multiplicidad]"
    assert correr(dom, d_dom, tmp_path)[0] == 1
    assert correr(dom, d_dom, tmp_path, "--borrador")[0] == 0


def test_registro_obligatorio(dom, d_dom, tmp_path, capsys):
    assert correr(dom, d_dom, tmp_path, registro=False)[0] == 1
    assert "registro" in capsys.readouterr().out
    assert correr(dom, d_dom, tmp_path, "--borrador", registro=False)[0] == 0


def test_humanizer_obligatorio_con_descripciones(dom, d_dom, tmp_path, capsys):
    ruta = tmp_path / "e.json"
    d_dom["redaccion"]["humanizer_aplicado"] = False
    ruta.write_text(json.dumps(d_dom, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "preguntas-respuestas.md").write_text("## Modelo clase dominio\n\nSin preguntas.\n", encoding="utf-8")
    assert diagramas.ejecutar(dom.TIPO, [str(ruta), "--solo-lint"]) == 1
    assert "humanizer" in capsys.readouterr().out


def test_solo_lint_no_escribe(dom, d_dom, tmp_path):
    codigo, salida = correr(dom, d_dom, tmp_path, "--solo-lint")
    assert codigo == 0 and not salida.exists()


# Validador

def test_falta_enduml():
    assert ("ESTRUCTURA", v.ERROR) in reglas("@startuml\nactor A\n", v.SECUENCIA)


def test_falta_startuml():
    assert ("ESTRUCTURA", v.ERROR) in reglas("actor A\n@enduml\n", v.SECUENCIA)


def test_alt_sin_end():
    assert ("ESTRUCTURA", v.ERROR) in reglas(SEC.format("alt x\nA -> GUIx : m"), v.SECUENCIA)


def test_end_sin_bloque():
    assert ("ESTRUCTURA", v.ERROR) in reglas(SEC.format("end"), v.SECUENCIA)


def test_linea_desconocida_es_aviso():
    assert ("SINTAXIS", v.AVISO) in reglas(SEC.format("algo raro %%"), v.SECUENCIA)


def test_problema_indica_linea_regla_y_motivo():
    p = v.analizar(SEC.format("A -> Controlx : m"), v.SECUENCIA)[0]
    assert p.linea == 7 and "P7-COMUNICACION" in str(p) and "Controlx" in str(p)


def test_cli_no_modifica_el_archivo(tmp_path):
    archivo = tmp_path / "x.puml"
    archivo.write_text("@startuml\ndatabase BD\n@enduml\n", encoding="utf-8")
    antes = archivo.read_bytes()
    r = subprocess.run([sys.executable, "-I", str(SKILLS / "_rup-comun" / "validar_puml.py"), str(archivo)],
                       capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    assert r.returncode == 1 and "línea 2" in r.stdout and "P7-ENTIDAD" in r.stdout
    assert archivo.read_bytes() == antes


# Dominio

@pytest.mark.parametrize("relacion,texto", [
    ({"de": "A", "a": "B", "tipo": "asociacion", "mult_de": "1", "mult_a": "0..*", "nombre": "Tiene"}, 'A "1" -- "0..*" B : Tiene'),
    ({"de": "A", "a": "B", "tipo": "agregacion", "mult_de": "0..*", "mult_a": "0..4"}, 'A "0..*" o-- "0..4" B'),
    ({"de": "A", "a": "B", "tipo": "composicion", "mult_de": "1", "mult_a": "1..*"}, 'A "1" *-- "1..*" B'),
    ({"de": "A", "a": "B", "tipo": "generalizacion"}, "A <|-- B"),
    ({"de": "A", "a": "B", "tipo": "dependencia"}, "A ..> B"),
])
def test_tipos_de_relacion(dom, relacion, texto):
    datos = {"proyecto": {"nombre": "S"}, "contenido": {"clases": [
        {"nombre": "A", "descripcion": "a"}, {"nombre": "B", "descripcion": "b"}], "relaciones": [relacion]}}
    salida = dom.construir(datos)[0]
    assert texto in salida.texto.splitlines()
    assert not v.errores(v.analizar(salida.texto, v.CLASES))


def test_titulo_y_salida_de_dominio(dom, d_dom):
    a = dom.construir(d_dom)[0]
    assert "title Clases dominio Sistema de Biblioteca" in a.texto
    assert (a.carpeta, a.nombre) == ("docs/diagrama-clases", "Modelo clase dominio")


CLA = "@startuml\nclass A\nclass B\n{}\n@enduml\n"


@pytest.mark.parametrize("linea", ['A -- B', 'A "1" -- B', 'A -- "1" B'])
def test_falta_multiplicidad(linea):
    assert ("P6-MULTIPLICIDAD", v.ERROR) in reglas(CLA.format(linea), v.CLASES)


@pytest.mark.parametrize("valor", ["1", "0..*", "1..*", "0..1", "2..4", "1..3, 5", "*"])
def test_multiplicidades_validas(valor):
    assert not v.errores(v.analizar(CLA.format(f'A "{valor}" -- "1" B'), v.CLASES))


def test_multiplicidad_invalida():
    assert ("P6-MULTIPLICIDAD", v.ERROR) in reglas(CLA.format('A "varios" -- "1" B'), v.CLASES)


def test_relacion_con_clase_inexistente():
    assert ("P6-CLASE", v.ERROR) in reglas(CLA.format('A "1" -- "1" C'), v.CLASES)


def test_generalizacion_sin_multiplicidad():
    assert not v.errores(v.analizar(CLA.format("A <|-- B"), v.CLASES))


@pytest.mark.parametrize("nombre,regla", [("PantallaPago", "P6-INTERFAZ"), ("GUIPago", "P6-INTERFAZ"), ("Sistema", "P6-SISTEMA")])
def test_clases_que_no_son_de_dominio(nombre, regla):
    assert (regla, v.ERROR) in reglas(f"@startuml\nclass {nombre}\n@enduml\n", v.CLASES)


def test_plural_es_aviso():
    assert ("P6-SINGULAR", v.AVISO) in reglas("@startuml\nclass Inmuebles\n@enduml\n", v.CLASES)


def test_singular_en_s_sin_aviso():
    assert ("P6-SINGULAR", v.AVISO) not in reglas("@startuml\nclass Mes\n@enduml\n", v.CLASES)


def test_clase_aislada_es_aviso():
    assert ("P6-AISLADA", v.AVISO) in reglas("@startuml\nclass A\n@enduml\n", v.CLASES)


def test_clase_sin_descripcion(dom, d_dom, tmp_path, capsys):
    del d_dom["contenido"]["clases"][0]["descripcion"]
    assert correr_sin_titulo(dom, d_dom, tmp_path)[0] == 1
    assert "descripcion" in capsys.readouterr().out


def test_tipo_de_relacion_invalido(dom, d_dom, tmp_path, capsys):
    d_dom["contenido"]["relaciones"][0]["tipo"] = "herencia"
    assert correr_sin_titulo(dom, d_dom, tmp_path)[0] == 1
    assert "herencia" in capsys.readouterr().out


# Secuencias

def test_un_ds_por_subflujo_y_un_dc(sec, d_sec):
    s = copy.deepcopy(d_sec["contenido"]["subflujos"][0])
    s["nombre"] = "Otro"
    d_sec["contenido"]["subflujos"].append(s)
    nombres = [a.nombre for a in sec.construir(d_sec)]
    assert nombres == ["DS Prestar libros - Registrar préstamo", "DS Prestar libros - Otro", "DC Prestar libros"]


def test_texto_de_mensajes(sec, d_sec):
    texto = sec.construir(d_sec)[0].texto
    assert "title DS Prestar libros: Registrar préstamo" in texto
    assert "SistemadeInscripcion --> Usuario : datosDelUsuario" in texto
    assert "ControlPrestamo -> ControlPrestamo : validarAdeudos()" in texto
    assert "create entity Prestamo\nControlPrestamo -> Prestamo : <<create>> crear(usuario, libros)" in texto
    assert 'actor "Sistema de Inscripción" as SistemadeInscripcion <<sistema>>' in texto


def test_destruir(sec, d_sec):
    d_sec["contenido"]["subflujos"][0]["mensajes"].append(
        {"de": "ControlPrestamo", "a": "Usuario", "texto": "liberar()", "tipo": "destruir"})
    texto = sec.construir(d_sec)[0].texto
    assert "ControlPrestamo -> Usuario : <<destroy>> liberar()\ndestroy Usuario" in texto
    assert not v.errores(v.analizar(texto, v.SECUENCIA))


def test_objeto_con_nombre(sec, d_sec):
    d_sec["contenido"]["participantes"][3]["objeto"] = "u"
    assert 'entity "u : Usuario" as Usuario' in sec.construir(d_sec)[0].texto


def test_participante_de_otro_subflujo_no_aparece(sec, d_sec):
    d_sec["contenido"]["participantes"].insert(4, {"nombre": "Multa", "tipo": "entity"})
    assert "Multa" not in sec.construir(d_sec)[0].texto


def test_dc_contiene_las_clases_de_los_ds(sec, d_sec):
    archivos = sec.construir(d_sec)
    dc = archivos[-1].texto
    for nombre in ("GUIPrestarLibro", "ControlPrestamo", "Usuario", "Prestamo"):
        assert nombre in archivos[0].texto and f"class {nombre} <<" in dc
    assert "Bibliotecario" not in dc
    assert 'GUIPrestarLibro "1" -- "1" ControlPrestamo' in dc
    assert not v.errores(v.analizar(dc, v.CLASES))


def test_dc_con_operaciones_derivadas(sec, d_sec):
    mensajes = d_sec["contenido"]["subflujos"][0]["mensajes"]
    mensajes.append(dict(mensajes[2]))
    dc = sec.construir(d_sec)[-1].texto
    control = dc.split("class ControlPrestamo <<control>> {\n")[1].split("}")[0]
    assert control.splitlines() == ["  registrarPrestamo(usuario, libros)", "  validarAdeudos()"]
    usuario = dc.split("class Usuario <<entity>> {\n")[1].split("}")[0]
    assert usuario.splitlines() == ["  confirmarVigencia()"]
    assert "crear(usuario, libros)" in dc.split("class Prestamo <<entity>> {\n")[1]
    assert "vigencia" not in dc.replace("confirmarVigencia", "") and "Registrar préstamo" not in dc
    assert "class GUIPrestarLibro <<boundary>>\n" in dc


def test_dc_no_aplica_reglas_de_dominio():
    assert not v.errores(v.analizar('@startuml\nclass GUIx <<boundary>>\nclass Controlx <<control>>\nGUIx "1" -- "1" Controlx\n@enduml\n', v.CLASES))


def test_database_es_error():
    assert ("P7-ENTIDAD", v.ERROR) in reglas('@startuml\nactor A\ndatabase "BD" as BD\n@enduml\n', v.SECUENCIA)


def test_participant_sin_estereotipo():
    assert ("P7-ESTEREOTIPO", v.ERROR) in reglas('@startuml\nactor A\nparticipant "X" as X\n@enduml\n', v.SECUENCIA)


def test_limite_mal_nombrado():
    assert ("P7-LIMITE", v.ERROR) in reglas('@startuml\nactor A\nboundary "Pantalla Pagos" as UI\n@enduml\n', v.SECUENCIA)


def test_control_mal_nombrado():
    assert ("P7-CONTROL", v.ERROR) in reglas('@startuml\nactor A\ncontrol "Pagos" as C\n@enduml\n', v.SECUENCIA)


def test_objeto_con_clase_valida():
    assert not v.errores(v.analizar('@startuml\nactor A\nboundary "g : GUIPago" as G\n@enduml\n', v.SECUENCIA))


def test_actor_no_va_primero():
    assert ("P7-ORDEN", v.ERROR) in reglas("@startuml\nboundary GUIx\nactor A\n@enduml\n", v.SECUENCIA)


def test_sin_declarar():
    assert ("P7-DECLARADO", v.ERROR) in reglas(SEC.format("A -> Fantasma : m"), v.SECUENCIA)


@pytest.mark.parametrize("de,a", [("A", "GUIx"), ("GUIx", "A"), ("GUIx", "Controlx"), ("Controlx", "GUIx"), ("Controlx", "E"),
                                  ("E", "Controlx"), ("E", "S"), ("S", "E"), ("E", "E"), ("Controlx", "Controlx")])
def test_comunicacion_permitida(de, a):
    assert ("P7-COMUNICACION", v.ERROR) not in reglas(SEC.format(f"{de} -> {a} : m"), v.SECUENCIA)


@pytest.mark.parametrize("de,a", [("A", "Controlx"), ("A", "E"), ("A", "S"), ("GUIx", "E"), ("GUIx", "S"), ("Controlx", "A"),
                                  ("Controlx", "S"), ("E", "A"), ("E", "GUIx"), ("S", "A"), ("S", "GUIx"), ("S", "Controlx")])
def test_comunicacion_prohibida(de, a):
    assert ("P7-COMUNICACION", v.ERROR) in reglas(SEC.format(f"{de} -> {a} : m"), v.SECUENCIA)


def test_flecha_invertida_revisa_el_sentido_real():
    assert ("P7-COMUNICACION", v.ERROR) in reglas(SEC.format("GUIx <- A : ok\nE <- A : mal"), v.SECUENCIA)


def test_mensaje_con_participante_inexistente(sec, d_sec, tmp_path, capsys):
    d_sec["contenido"]["subflujos"][0]["mensajes"][0]["a"] = "Fantasma"
    assert correr_sin_titulo(sec, d_sec, tmp_path)[0] == 1
    salida = capsys.readouterr().out
    assert "Fantasma" in salida and "Registrar préstamo" in salida


def test_comunicacion_invalida_en_json(sec, d_sec, tmp_path, capsys):
    d_sec["contenido"]["subflujos"][0]["mensajes"][0]["a"] = "ControlPrestamo"
    assert correr(sec, d_sec, tmp_path)[0] == 1
    assert "P7-COMUNICACION" in capsys.readouterr().out


UCS = str(SKILLS.parents[1] / "docs" / "rup" / "fuentes" / "UCS Solicitar cita.json")


def base_cita(flujo):
    return {"proyecto": {"nombre": "S"}, "fuentes": {"caso_de_uso": UCS}, "contenido": {
        "caso_de_uso": "Solicitar cita",
        "participantes": [{"nombre": "Cliente potencial", "tipo": "actor"}, {"nombre": "GUICita", "tipo": "boundary"}],
        "subflujos": [{"nombre": flujo, "flujo": flujo, "mensajes": [{"de": "Cliente potencial", "a": "GUICita", "texto": "m"}]}],
        "relaciones": []}}


@pytest.mark.skipif(not os.path.exists(UCS), reason="solo en SGPM")
def test_cruce_con_el_caso_de_uso(sec):
    assert not sec.cruces(base_cita("Solicitud cancelada"))
    assert not sec.cruces(base_cita("principal"))
    assert any(h.regla == "P7-FLUJO" for h in sec.cruces(base_cita("Flujo inventado")))


@pytest.mark.skipif(not os.path.exists(UCS), reason="solo en SGPM")
def test_cruce_con_actor_inexistente(sec):
    d = base_cita("principal")
    d["contenido"]["participantes"][0]["nombre"] = "Bibliotecario"
    assert any(h.regla == "P7-ACTOR" for h in sec.cruces(d))


def test_cruce_con_el_dominio(sec, d_sec, tmp_path):
    ruta = tmp_path / "dominio.json"
    ruta.write_text(json.dumps({"contenido": {"clases": [{"nombre": "Usuario"}]}}), encoding="utf-8")
    d_sec["fuentes"] = {"dominio": str(ruta)}
    hallazgos = sec.cruces(d_sec)
    assert [h.fragmento for h in hallazgos if h.regla == "P7-ENTIDAD-DOMINIO"] == ["Prestamo"]


def test_base_de_datos_no_se_exige_en_el_dominio(sec, d_sec, tmp_path):
    ruta = tmp_path / "dominio.json"
    ruta.write_text(json.dumps({"contenido": {"clases": [{"nombre": "Usuario"}, {"nombre": "Prestamo"}]}}), encoding="utf-8")
    d_sec["fuentes"] = {"dominio": str(ruta)}
    d_sec["contenido"]["participantes"].insert(5, {"nombre": "BaseDeDatos", "tipo": "entity"})
    d_sec["contenido"]["participantes"].insert(6, {"nombre": "Archivo", "tipo": "entity"})
    faltan = [h.fragmento for h in sec.cruces(d_sec) if h.regla == "P7-ENTIDAD-DOMINIO"]
    assert faltan == ["Archivo"]


def test_fuente_inexistente_bloquea(sec, d_sec):
    d_sec["fuentes"] = {"dominio": "no-existe.json"}
    assert any(h.regla == "FUENTE" for h in sec.cruces(d_sec))


def test_salidas_de_la_realizacion(sec, d_sec):
    a = sec.construir(d_sec)
    assert a[0].carpeta == "docs/diagramas-secuencia" and a[-1].carpeta == "docs/diagrama-clases"


# Estados

def test_texto_de_estados(est, d_est):
    d_est["contenido"]["estados"][0].update({"entrada": "registrar fecha", "salida": "cerrar expediente"})
    a = est.construir(d_est)[0]
    lineas = a.texto.splitlines()
    assert "title DE Prestamo" in lineas
    assert "state ConAdeudo" in lineas and "state Activo" in lineas
    assert "[*] --> Activo : registro de préstamo" in lineas
    assert "Activo --> Renovado : solicitud de renovación [el Usuario es Docente]" in lineas
    assert "Vencido --> ConAdeudo : devolución de libros / generar multa" in lineas
    assert "Devuelto --> [*]" in lineas
    assert "Activo : entry / registrar fecha" in lineas and "Activo : exit / cerrar expediente" in lineas
    assert (a.carpeta, a.nombre) == ("docs/diagramas-estados", "DE Prestamo")
    assert not v.errores(v.analizar(a.texto, v.ESTADOS))


EST = "@startuml\n[*] --> A\n{}\n@enduml\n"


def test_sin_estado_final():
    assert ("P9-FINAL", v.ERROR) in reglas(EST.format("A --> B : e"), v.ESTADOS)


def test_sin_estado_inicial():
    assert ("P9-INICIAL", v.ERROR) in reglas("@startuml\nA --> B : e\nB --> [*]\n@enduml\n", v.ESTADOS)


def test_transicion_sin_evento():
    assert ("P9-EVENTO", v.ERROR) in reglas(EST.format("A --> B\nB --> [*]"), v.ESTADOS)


def test_transicion_solo_con_condicion():
    assert ("P9-EVENTO", v.ERROR) in reglas(EST.format("A --> B : [x]\nB --> [*]"), v.ESTADOS)


def test_estado_inalcanzable():
    assert ("P9-ALCANZABLE", v.ERROR) in reglas(EST.format("A --> [*]\nC --> A : e"), v.ESTADOS)


def test_estado_sin_salida_es_aviso():
    assert ("P9-SALIDA", v.AVISO) in reglas(EST.format("A --> B : e\nA --> [*]"), v.ESTADOS)


def test_un_solo_estado():
    assert ("P9-CLASE", v.ERROR) in reglas(EST.format("A --> [*]"), v.ESTADOS)


def test_estado_no_definido():
    texto = '@startuml\nstate "A" as A\nstate "B" as B\n[*] --> A\nA --> C : e\nA --> B : f\nB --> [*]\nC --> [*]\n@enduml\n'
    assert ("P9-DEFINIDO", v.ERROR) in reglas(texto, v.ESTADOS)


def test_transicion_con_estado_inexistente_en_json(est, d_est, tmp_path, capsys):
    d_est["contenido"]["transiciones"][0]["a"] = "Fantasma"
    assert correr_sin_titulo(est, d_est, tmp_path)[0] == 1
    assert "Fantasma" in capsys.readouterr().out


def test_un_solo_estado_en_json(est, d_est, tmp_path, capsys):
    d_est["contenido"].update({"estados": [{"nombre": "Activo"}], "inicial": "Activo", "finales": ["Activo"], "transiciones": []})
    assert correr(est, d_est, tmp_path)[0] == 1
    assert "no necesita" in capsys.readouterr().out


def test_cruce_de_clase_con_dominio(est, d_est, tmp_path):
    ruta = tmp_path / "dominio.json"
    ruta.write_text(json.dumps({"contenido": {"clases": [{"nombre": "Libro"}]}}), encoding="utf-8")
    d_est["fuentes"] = {"dominio": str(ruta)}
    assert any(h.regla == "P9-CLASE-DOMINIO" for h in est.cruces(d_est))


# Ejemplos y documentación

@pytest.mark.parametrize("modulo,datos", [("dom", "d_dom"), ("sec", "d_sec"), ("est", "d_est")])
def test_ejemplos_sin_errores_ni_avisos(modulo, datos, request):
    m, d = request.getfixturevalue(modulo), request.getfixturevalue(datos)
    for archivo in m.construir(d):
        assert v.analizar(archivo.texto, archivo.tipo) == []


@pytest.mark.parametrize("skill", ["rup-diagrama-dominio", "rup-diagrama-secuencias", "rup-diagrama-estados"])
def test_documentacion_de_la_skill(skill):
    texto = (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
    assert texto.startswith(f"---\nname: {skill}\n")
    assert all(x in texto for x in ("negative-prompt.md", "reglas.md", "preguntas-respuestas.md", "validar_puml.py"))
    assert (SKILLS / skill / "references" / "negative-prompt.md").exists()
