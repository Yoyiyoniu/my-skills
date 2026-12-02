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
        terminos = modulo.TIPO.terminos_registro(datos) if modulo.TIPO.terminos_registro else []
        respuestas = "".join(f"| {i} | hoy | ¿Dónde se guarda? | {n} |\n" for i, n in enumerate(terminos, 1))
        (tmp_path / "preguntas-respuestas.md").write_text(f"## {titulo}\n\nSin preguntas.\n{respuestas}", encoding="utf-8")
    salida = tmp_path / "out"
    return diagramas.ejecutar(modulo.TIPO, [str(entrada_json), "--salida", str(salida), *extra]), salida


def reglas(texto, tipo=None):
    return {(p.regla, p.nivel) for p in v.analizar(texto, tipo)}


SEC = "@startuml\nactor A\nactor S <<sistema>>\nboundary GUIx\ncontrol Controlx\nentity E\n{}\n@enduml\n"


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
    archivo.write_text("@startuml\ncollections BD\n@enduml\n", encoding="utf-8")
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
    s["nombre"], s["flujo"] = "Otro", "Otro"
    d_sec["contenido"]["subflujos"].append(s)
    nombres = [a.nombre for a in sec.construir(d_sec)]
    assert nombres == ["DS Prestar libros", "DS Prestar libros - Otro", "DC Prestar libros"]


def con_ref(d_sec, nombre="Otro"):
    """El flujo básico llama con ref al subflujo «Otro», que va en su propio diagrama."""
    c = d_sec["contenido"]
    s = copy.deepcopy(c["subflujos"][0])
    s["nombre"], s["flujo"] = "Otro", "Otro"
    c["subflujos"][0]["mensajes"].append({"ref": nombre, "sobre": ["Pantalla Préstamos", "Control Préstamos"]})
    c["subflujos"].append(s)
    return d_sec


def test_el_ds_del_caso_une_los_subflujos_con_separador(sec, d_sec):
    archivos = sec.construir(con_ref(d_sec))
    assert [a.nombre for a in archivos] == ["DS Prestar libros", "DS Prestar libros - Otro", "DC Prestar libros"]
    caso = archivos[0].texto.splitlines()
    assert caso[0] == "@startuml DS01_Prestar_libros"
    assert "== Otro ==" in caso and not any(l.strip().startswith("ref ") for l in caso)
    # el flujo básico y el subflujo, uno tras otro
    assert sum(l.strip() == "Bibliotecario -> UI : Ingresar a préstamos" for l in caso) == 2
    assert archivos[1].texto.splitlines()[0] == "@startuml DS01_Prestar_libros_Otro"
    for a in archivos:
        assert v.analizar(a.texto, a.tipo) == []


def test_bloque_de_estilo_sin_avisos():
    texto = ('@startuml\n<style>\nsequenceDiagram {\n  separator {\n    LineStyle 4-4\n  }\n}\n</style>\nactor A\n'
             'boundary "Pantalla Pagos" as UI\nA -> UI : Pagar\n@enduml\n')
    assert v.analizar(texto, v.SECUENCIA) == []


def test_ref_a_un_subflujo_inexistente(sec, d_sec):
    assert any("«Fantasma»" in e for e in sec.validar(con_ref(d_sec, "Fantasma")))


def ucs_con_subflujos(tmp_path, d_sec):
    ruta = tmp_path / "ucs.json"
    ruta.write_text(json.dumps({"contenido": {"actores": ["Bibliotecario"], "subflujos": [{"nombre": "Otro"}],
                                              "flujos_alternos": [{"nombre": "Usuario con adeudo"}]}}), encoding="utf-8")
    d_sec["fuentes"] = {"caso_de_uso": str(ruta)}
    return d_sec


def test_subflujo_del_caso_de_uso(sec, d_sec, tmp_path):
    d = ucs_con_subflujos(tmp_path, con_ref(d_sec))
    for r in sec.ramas_de(d["contenido"]["subflujos"][0]["mensajes"]):
        r["flujo"] = "Usuario con adeudo" if r["condicion"] == "Usuario con adeudo" else None
    assert not [h for h in sec.cruces(d) if h.regla in ("P7-FLUJO", "P7-COBERTURA")]


def test_subflujo_del_caso_de_uso_sin_diagrama(sec, d_sec, tmp_path):
    hallazgos = sec.cruces(ucs_con_subflujos(tmp_path, d_sec))
    assert "Otro" in [h.fragmento for h in hallazgos if h.regla == "P7-COBERTURA"]


def test_un_solo_subflujo_genera_el_ds_del_caso(sec, d_sec):
    assert [a.nombre for a in sec.construir(d_sec)] == ["DS Prestar libros", "DC Prestar libros"]


def test_texto_como_la_referencia(sec, d_sec):
    lineas = sec.construir(d_sec)[0].texto.splitlines()
    assert lineas[:4] == ["@startuml DS01_Prestar_libros", "title SB - Prestar libros", "hide footbox", "autonumber"]
    for esperada in ['boundary "Pantalla Préstamos" as UI', 'control "Control Préstamos" as CTRL',
                     'database "BD Prestamos" as BD', 'actor "Sistema de Inscripción" as SistemadeInscripcion <<sistema>>',
                     "CTRL -> BD : consultar préstamos", "alt Registrar préstamo", "  alt Usuario con adeudo",
                     "  else Usuario vigente", "    CTRL -> BD : insertar préstamo", "else Consultar préstamo"]:
        assert esperada in lineas
    assert [l.strip() for l in lineas].count("end") == 2


def test_sin_siglas_ni_numero(sec, d_sec):
    del d_sec["proyecto"]["siglas"], d_sec["contenido"]["numero"]
    lineas = sec.construir(d_sec)[0].texto.splitlines()
    assert lineas[:2] == ["@startuml", "title DS Prestar libros"]


def test_dos_bases_es_error(sec, d_sec):
    d_sec["contenido"]["participantes"].insert(4, {"nombre": "BDUsuarios", "tipo": "basedatos"})
    assert any("una sola base" in e for e in sec.validar(d_sec))


def test_base_al_final(sec, d_sec):
    declaraciones = [l for l in sec.construir(d_sec)[0].texto.splitlines() if l.split(" ")[0] in
                     ("actor", "boundary", "control", "entity", "database")]
    assert declaraciones[-1] == 'database "BD Prestamos" as BD'


def test_jerarquia_de_participantes(sec, d_sec):
    tipos = [l.split(" ")[0] for l in sec.construir(d_sec)[0].texto.splitlines() if l.split(" ")[0] in
             ("actor", "boundary", "control", "entity", "database")]
    assert tipos == ["actor", "actor", "boundary", "control", "database"]


def test_destruir(sec, d_sec):
    c = d_sec["contenido"]
    c["participantes"].append({"nombre": "Sesion", "tipo": "entity"})
    c["subflujos"][0]["mensajes"].append({"de": "Control Préstamos", "a": "Sesion", "texto": "cerrar()", "tipo": "destruir"})
    texto = sec.construir(d_sec)[0].texto
    assert "CTRL -> Sesion : <<destroy>> cerrar()\ndestroy Sesion" in texto
    assert not v.errores(v.analizar(texto, v.SECUENCIA))


def test_crear_dentro_de_un_fragmento(sec, d_sec):
    c = d_sec["contenido"]
    c["participantes"].append({"nombre": "Ticket", "tipo": "entity"})
    rama = c["subflujos"][0]["mensajes"][6]["ramas"][1]["mensajes"]
    rama.insert(1, {"de": "Control Préstamos", "a": "Ticket", "texto": "crear(prestamo)", "tipo": "crear"})
    texto = sec.construir(d_sec)[0].texto
    assert "  create entity Ticket\n  CTRL -> Ticket : <<create>> crear(prestamo)" in texto
    assert not v.errores(v.analizar(texto, v.SECUENCIA))


VER = {"de": "Bibliotecario", "a": "Pantalla Préstamos", "texto": "Ver"}


@pytest.mark.parametrize("fragmento,error", [
    ({"fragmento": "alt", "ramas": [{"mensajes": [VER]}]}, "condición"),
    ({"fragmento": "par", "ramas": [{"condicion": "x", "mensajes": [VER]}]}, "debe ser uno de"),
    ({"fragmento": "opt", "ramas": [{"condicion": "a", "mensajes": [VER]}, {"condicion": "b", "mensajes": [VER]}]}, "una sola rama"),
    ({"fragmento": "alt", "ramas": [{"condicion": "x", "mensajes": []}]}, "al menos un mensaje"),
])
def test_fragmento_invalido(sec, d_sec, fragmento, error):
    d_sec["contenido"]["subflujos"][0]["mensajes"].append(copy.deepcopy(fragmento))
    assert any(error in e for e in sec.validar(d_sec))


def test_objeto_con_nombre(sec, d_sec):
    d_sec["contenido"]["participantes"][1]["objeto"] = "p"
    assert 'boundary "p : Pantalla Préstamos" as UI' in sec.construir(d_sec)[0].texto


def test_participante_de_otro_subflujo_no_aparece(sec, d_sec):
    d_sec["contenido"]["participantes"].insert(4, {"nombre": "Multa", "tipo": "entity"})
    assert "Multa" not in sec.construir(d_sec)[0].texto


def test_dc_contiene_las_clases_de_los_ds(sec, d_sec):
    dc = sec.construir(d_sec)[-1].texto
    for clase in ("PantallaPrestamos <<boundary>>", "ControlPrestamos <<control>>", "BDPrestamos <<entity>>"):
        assert f"class {clase}" in dc
    assert "Bibliotecario" not in dc and "Inscripcion" not in dc
    assert 'PantallaPrestamos "1" -- "1" ControlPrestamos' in dc
    assert not v.errores(v.analizar(dc, v.CLASES))


def test_dc_con_operaciones_derivadas(sec, d_sec):
    dc = sec.construir(d_sec)[-1].texto
    control = dc.split("class ControlPrestamos <<control>> {\n")[1].split("}")[0]
    assert control.splitlines() == ["  obtenerPrestamos()", "  validarUsuario(usuario)", "  registrarPrestamo(usuario, libros)",
                                    "  obtenerPrestamo(id)"]
    assert "class BDPrestamos <<entity>>\n" in dc and "consultar" not in dc


def test_dc_no_aplica_reglas_de_dominio():
    assert not v.errores(v.analizar('@startuml\nclass GUIx <<boundary>>\nclass Controlx <<control>>\nGUIx "1" -- "1" Controlx\n@enduml\n', v.CLASES))


def test_collections_es_error():
    assert ("P7-ENTIDAD", v.ERROR) in reglas('@startuml\nactor A\ncollections "BD" as BD\n@enduml\n', v.SECUENCIA)


def test_database_es_base_de_datos():
    texto = ('@startuml\nactor A\nboundary "Pantalla Pagos" as UI\ncontrol "Control Pagos" as CTRL\ndatabase "BD Pagos" as BD\n'
             'A -> UI : Pagar\nUI -> CTRL : pagar()\nCTRL -> BD : insertar pago\nBD --> CTRL : OK\nCTRL --> UI : pago exitoso\n'
             'UI --> A : "Pago registrado"\n@enduml\n')
    assert v.analizar(texto, v.SECUENCIA) == []


def test_dos_bases_en_el_puml():
    texto = '@startuml\nactor A\ncontrol "Control Pagos" as CTRL\ndatabase "BD A" as BDA\ndatabase "BD B" as BDB\n@enduml\n'
    assert ("P7-BD-UNICA", v.ERROR) in reglas(texto, v.SECUENCIA)


def test_base_que_no_va_al_final():
    texto = '@startuml\nactor A\ncontrol "Control Pagos" as CTRL\ndatabase "BD A" as BD\nactor S <<sistema>>\n@enduml\n'
    assert ("P7-BD-ULTIMA", v.ERROR) in reglas(texto, v.SECUENCIA)


def test_actor_secundario_despues_del_control():
    texto = '@startuml\nactor A\nboundary "Pantalla Pagos" as UI\ncontrol "Control Pagos" as CTRL\nactor Administrador\n@enduml\n'
    assert ("P7-ORDEN", v.ERROR) in reglas(texto, v.SECUENCIA)


def test_actor_secundario_junto_al_iniciador():
    texto = ('@startuml\nactor A\nactor Administrador\nboundary "Pantalla Pagos" as UI\ncontrol "Control Pagos" as CTRL\n'
             'database "BD SGI" as BD\nA -> UI : Pagar\nUI -> CTRL : pagar()\nCTRL -> BD : insertar pago\nBD --> CTRL : OK\n'
             'CTRL --> UI : pago exitoso\nUI --> A : "Pago registrado"\nUI -> Administrador : Notificar el pago\n@enduml\n')
    assert v.analizar(texto, v.SECUENCIA) == []


def test_participant_sin_estereotipo():
    assert ("P7-ESTEREOTIPO", v.ERROR) in reglas('@startuml\nactor A\nparticipant "X" as X\n@enduml\n', v.SECUENCIA)


def test_limite_mal_nombrado():
    assert ("P7-LIMITE", v.ERROR) in reglas('@startuml\nactor A\nboundary "Formulario Pagos" as UI\n@enduml\n', v.SECUENCIA)


def test_control_mal_nombrado():
    assert ("P7-CONTROL", v.ERROR) in reglas('@startuml\nactor A\ncontrol "Pagos" as C\n@enduml\n', v.SECUENCIA)


def test_objeto_con_clase_valida():
    assert not v.errores(v.analizar('@startuml\nactor A\nboundary "g : GUIPago" as G\n@enduml\n', v.SECUENCIA))


def test_actor_no_va_primero():
    assert ("P7-ORDEN", v.ERROR) in reglas("@startuml\nboundary GUIx\nactor A\n@enduml\n", v.SECUENCIA)


def test_sin_declarar():
    assert ("P7-DECLARADO", v.ERROR) in reglas(SEC.format("A -> Fantasma : m"), v.SECUENCIA)


@pytest.mark.parametrize("de,a", [("A", "GUIx"), ("GUIx", "A"), ("GUIx", "Controlx"), ("Controlx", "GUIx"), ("Controlx", "E"),
                                  ("E", "Controlx"), ("E", "S"), ("S", "E"), ("E", "E"), ("Controlx", "Controlx"),
                                  ("Controlx", "S"), ("S", "Controlx")])
def test_comunicacion_permitida(de, a):
    assert ("P7-COMUNICACION", v.ERROR) not in reglas(SEC.format(f"{de} -> {a} : m"), v.SECUENCIA)


@pytest.mark.parametrize("de,a", [("A", "Controlx"), ("A", "E"), ("A", "S"), ("GUIx", "E"), ("GUIx", "S"), ("Controlx", "A"),
                                  ("E", "A"), ("E", "GUIx"), ("S", "A"), ("S", "GUIx")])
def test_comunicacion_prohibida(de, a):
    assert ("P7-COMUNICACION", v.ERROR) in reglas(SEC.format(f"{de} -> {a} : m"), v.SECUENCIA)


def test_flecha_invertida_revisa_el_sentido_real():
    assert ("P7-COMUNICACION", v.ERROR) in reglas(SEC.format("GUIx <- A : ok\nE <- A : mal"), v.SECUENCIA)


def test_mensaje_con_participante_inexistente(sec, d_sec, tmp_path, capsys):
    d_sec["contenido"]["subflujos"][0]["mensajes"][0]["a"] = "Fantasma"
    assert correr_sin_titulo(sec, d_sec, tmp_path)[0] == 1
    salida = capsys.readouterr().out
    assert "Fantasma" in salida and "Ingresar a préstamos" in salida


def test_comunicacion_invalida_en_json(sec, d_sec, tmp_path, capsys):
    d_sec["contenido"]["subflujos"][0]["mensajes"][0]["a"] = "Control Préstamos"
    assert correr(sec, d_sec, tmp_path)[0] == 1
    assert "P7-COMUNICACION" in capsys.readouterr().out


UCS = str(SKILLS.parents[1] / "docs" / "rup" / "fuentes" / "UCS Solicitar cita.json")
ALTERNOS_CITA = ["Datos incompletos", "Solicitud cancelada", "Cita cancelada", "Cita reagendada"]


def base_cita(flujo, ramas=()):
    mensaje = {"de": "Cliente potencial", "a": "Pantalla Cita", "texto": "Ver"}
    mensajes = [mensaje]
    if ramas:
        mensajes.append({"fragmento": "alt", "ramas": [{"condicion": r, "flujo": r, "mensajes": [dict(mensaje)]} for r in ramas]})
    return {"proyecto": {"nombre": "S"}, "fuentes": {"caso_de_uso": UCS}, "contenido": {
        "caso_de_uso": "Solicitar cita",
        "participantes": [{"nombre": "Cliente potencial", "tipo": "actor"}, {"nombre": "Pantalla Cita", "tipo": "boundary"}],
        "subflujos": [{"nombre": flujo, "flujo": flujo, "mensajes": mensajes}],
        "relaciones": []}}


@pytest.mark.skipif(not os.path.exists(UCS), reason="solo en SGPM")
def test_cruce_con_el_caso_de_uso(sec):
    assert not [h for h in sec.cruces(base_cita("principal")) if h.regla == "P7-FLUJO"]
    assert any(h.regla == "P7-FLUJO" for h in sec.cruces(base_cita("Flujo inventado")))


@pytest.mark.skipif(not os.path.exists(UCS), reason="solo en SGPM")
def test_cobertura_de_los_flujos_alternos(sec):
    assert not sec.cruces(base_cita("principal", ALTERNOS_CITA))
    faltan = [h.fragmento for h in sec.cruces(base_cita("principal", ALTERNOS_CITA[:3])) if h.regla == "P7-COBERTURA"]
    assert faltan == ["Cita reagendada"]
    assert any(h.regla == "P7-FLUJO" and h.fragmento == "Flujo inventado"
               for h in sec.cruces(base_cita("principal", ALTERNOS_CITA + ["Flujo inventado"])))


@pytest.mark.skipif(not os.path.exists(UCS), reason="solo en SGPM")
def test_cruce_con_actor_inexistente(sec):
    d = base_cita("principal")
    d["contenido"]["participantes"][0]["nombre"] = "Bibliotecario"
    assert any(h.regla == "P7-ACTOR" for h in sec.cruces(d))


def con_base(sec, d_sec, nombre="BDPrestamos"):
    """Renombra la base de datos del ejemplo."""
    c = d_sec["contenido"]
    base = next(p for p in c["participantes"] if p["tipo"] == "basedatos")
    viejo, base["nombre"] = base["nombre"], nombre
    for x in [m for s in c["subflujos"] for m in sec.mensajes_de(s["mensajes"])] + c["relaciones"]:
        x["de"], x["a"] = (nombre if x["de"] == viejo else x["de"]), (nombre if x["a"] == viejo else x["a"])
    return d_sec


def test_base_de_datos_con_cilindro(sec, d_sec):
    archivos = sec.construir(d_sec)
    assert 'database "BD Prestamos" as BD' in archivos[0].texto.splitlines()
    assert "class BDPrestamos <<entity>>" in archivos[-1].texto
    for a in archivos:
        assert not v.errores(v.analizar(a.texto, a.tipo))


def test_base_de_datos_no_se_exige_en_el_dominio(sec, d_sec, tmp_path):
    ruta = tmp_path / "dominio.json"
    ruta.write_text(json.dumps({"contenido": {"clases": [{"nombre": "Prestamo"}]}}), encoding="utf-8")
    d_sec["fuentes"] = {"dominio": str(ruta)}
    d_sec["contenido"]["participantes"].append({"nombre": "Archivo", "tipo": "entity"})
    assert [h.fragmento for h in sec.cruces(d_sec) if h.regla == "P7-ENTIDAD-DOMINIO"] == ["Archivo"]


@pytest.mark.parametrize("nombre", ["BaseDeDatos", "BD", "Base_De_Datos", "database"])
def test_base_de_datos_con_nombre_generico(sec, d_sec, nombre):
    assert any("genérico" in e for e in sec.validar(con_base(sec, d_sec, nombre)))


def test_siglas_en_el_nombre_de_la_base(sec, d_sec):
    assert 'database "BD SGI" as BD' in sec.construir(con_base(sec, d_sec, "BDSGI"))[0].texto.splitlines()


def test_pantalla_que_habla_con_la_base(sec, d_sec):
    d_sec["contenido"]["subflujos"][0]["mensajes"].append(
        {"de": "Pantalla Préstamos", "a": "BDPrestamos", "texto": "consultar préstamos"})
    assert any("«Pantalla Préstamos» no puede hablar" in e for e in sec.validar(d_sec))


def test_cualquier_entidad_habla_con_la_base(sec, d_sec):
    d_sec["contenido"]["participantes"].append({"nombre": "Usuario", "tipo": "entity"})
    d_sec["contenido"]["subflujos"][0]["mensajes"].append({"de": "Usuario", "a": "BDPrestamos", "texto": "guardar usuario"})
    assert sec.validar(d_sec) == []


def test_control_habla_con_la_base(sec, d_sec):
    assert sec.validar(d_sec) == []


@pytest.mark.parametrize("indice", [2, 3])
def test_guarda_ya_no_se_usa(sec, d_sec, indice):
    d_sec["contenido"]["participantes"][indice]["guarda"] = ["Prestamo"]
    assert any("«guarda» ya no se usa" in e for e in sec.validar(d_sec))


@pytest.mark.parametrize("registro,codigo", [
    ("## DS Prestar libros\n\nSin preguntas.\n", 1),
    ("## DS Prestar libros\n\n| 1 | hoy | ¿Dónde se guarda Prestamo? | en BDPrestamos |\n", 0),
    ("## DS Prestar libros\n\nSin preguntas.\n\n## Bases de datos\n\n| 1 | hoy | ¿Prestamo? | BDPrestamos |\n", 0),
])
def test_nombre_de_la_base_en_el_registro(sec, d_sec, tmp_path, capsys, registro, codigo):
    ruta = tmp_path / "e.json"
    datos = copy.deepcopy(d_sec)
    datos["redaccion"] = {"humanizer_aplicado": True}
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    (tmp_path / "preguntas-respuestas.md").write_text(registro, encoding="utf-8")
    assert diagramas.ejecutar(sec.TIPO, [str(ruta), "--salida", str(tmp_path / "out")]) == codigo
    if codigo:
        assert "BDPrestamos" in capsys.readouterr().out
        assert diagramas.ejecutar(sec.TIPO, [str(ruta), "--salida", str(tmp_path / "b"), "--borrador"]) == 0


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


def test_flujo_basico_solo_con_refs(sec, d_sec):
    c = con_ref(d_sec)["contenido"]
    c["subflujos"][0]["mensajes"] = [{"ref": "Otro", "sobre": ["Bibliotecario", "Pantalla Préstamos", "Control Préstamos"]}]
    texto = sec.construir(d_sec)[0].texto
    assert "== Otro ==" in texto.splitlines()
    assert not v.errores(v.analizar(texto, v.SECUENCIA))


def test_el_actor_que_inicia_va_primero(sec, d_sec):
    c = d_sec["contenido"]
    c["participantes"].insert(2, {"nombre": "Supervisor", "tipo": "actor"})
    c["subflujos"] = [{"nombre": "Revisar", "flujo": "principal", "mensajes": [
        {"de": "Supervisor", "a": "Pantalla Préstamos", "texto": "Revisar préstamos"}]}]
    lineas = sec.construir(d_sec)[0].texto.splitlines()
    assert lineas[4] == "actor Supervisor"
