"""Diagrama de paquetes (práctica 10): generador y validador."""
import copy
import json

import pytest
from conftest import SKILLS, cargar_generador, ejemplo

from rup_comun import diagramas, entrada, validar_puml as v

REPO = SKILLS.parents[1]


@pytest.fixture(scope="session")
def paq():
    return cargar_generador("rup-diagrama-paquetes")


@pytest.fixture
def d_paq(monkeypatch):
    monkeypatch.chdir(REPO)
    return copy.deepcopy(ejemplo("rup-diagrama-paquetes"))


def correr(modulo, datos, tmp_path, *extra, registro=True):
    datos = copy.deepcopy(datos)
    datos["redaccion"] = {"humanizer_aplicado": True}
    entrada_json = tmp_path / "e.json"
    entrada_json.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    if registro:
        titulo = modulo.TIPO.seccion_registro(datos)
        (tmp_path / "preguntas-respuestas.md").write_text(f"## {titulo}\n\nSin preguntas.\n", encoding="utf-8")
    salida = tmp_path / "out"
    return diagramas.ejecutar(modulo.TIPO, [str(entrada_json), "--salida", str(salida), *extra]), salida


def errores_json(modulo, datos):
    with pytest.raises(entrada.ErrorEntrada) as e:
        diagramas.validar_entrada(modulo.TIPO, datos)
    return "\n".join(e.value.errores)


def texto(modulo, datos):
    return modulo.construir(datos)[0].texto


def reglas(texto_puml):
    return {(p.regla, p.nivel) for p in v.analizar(texto_puml)}


# --- Generador ---------------------------------------------------------------

def test_ejemplo_genera_sin_errores_ni_avisos(paq, d_paq, tmp_path, capsys):
    codigo, salida = correr(paq, d_paq, tmp_path)
    assert codigo == 0
    archivo = salida / "DP Sistema de Biblioteca.puml"
    assert archivo.is_file()
    assert "Avisos" not in capsys.readouterr().out
    assert v.analizar(archivo.read_text(encoding="utf-8")) == []


def test_texto_exacto_de_paquete_nota_y_dependencias(paq, d_paq):
    t = texto(paq, d_paq)
    assert 'package "Sistema de Biblioteca" as SistemadeBiblioteca {' in t
    assert '  package "Préstamos" as Prestamos {\n  }\n  note bottom of Prestamos\n    + Multa\n    + Prestamo\n  end note' in t
    assert 'package "Sistema de Inscripción" as SistemadeInscripcion <<sistema externo>> {\n}' in t
    assert "Prestamos ..> Catalogo : <<import>>" in t
    assert "Usuarios ..> SistemadeInscripcion : <<access>>" in t
    assert t.startswith("@startuml\ntitle DP Sistema de Biblioteca\n") and t.endswith("@enduml\n")


def test_externo_fuera_del_sistema_y_sin_nota(paq, d_paq):
    t = texto(paq, d_paq)
    cierre = t.index("\n}\n")
    assert t.index("Sistema de Inscripción\" as") > cierre
    assert "note bottom of SistemadeInscripcion" not in t


def test_visibilidad_por_defecto_es_publica(paq, d_paq):
    for clase in d_paq["contenido"]["paquetes"][0]["clases"]:
        clase.pop("visibilidad")
    assert "    + Libro\n" in texto(paq, d_paq)


def test_orden_publicas_primero_y_luego_por_tipo(paq, d_paq):
    d_paq["contenido"]["paquetes"][0]["clases"] = [
        {"nombre": "BDLibros"}, {"nombre": "ControlLibros", "visibilidad": "-"},
        {"nombre": "PantallaLibros", "visibilidad": "-"}, {"nombre": "Libro"},
        {"nombre": "ControlAutores", "visibilidad": "#"}]
    t = texto(paq, d_paq)
    assert "    + Libro\n    + BDLibros\n    # ControlAutores\n    - PantallaLibros\n    - ControlLibros\n" in t
    assert texto(paq, d_paq) == t


def test_generalizacion(paq, d_paq):
    d_paq["contenido"]["generalizaciones"] = [{"especifico": "Préstamos", "general": "Catálogo"}]
    t = texto(paq, d_paq)
    assert "Prestamos --|> Catalogo" in t
    assert ("P10-DEFINIDO", v.ERROR) not in reglas(t)


def test_nombre_con_matricula(paq, d_paq, tmp_path):
    d_paq["matricula"] = "123456"
    codigo, salida = correr(paq, d_paq, tmp_path)
    assert codigo == 0
    assert (salida / "123456-DP Sistema de Biblioteca.puml").is_file()


def test_carpeta_por_defecto(paq, d_paq):
    assert paq.construir(d_paq)[0].carpeta == "docs/diagrama-paquetes"


def test_no_sobrescribe_sin_opcion(paq, d_paq, tmp_path):
    assert correr(paq, d_paq, tmp_path)[0] == 0
    archivo = tmp_path / "out" / "DP Sistema de Biblioteca.puml"
    archivo.write_text("original", encoding="utf-8")
    assert correr(paq, d_paq, tmp_path)[0] == 1
    assert archivo.read_text(encoding="utf-8") == "original"
    assert correr(paq, d_paq, tmp_path, "--sobrescribir")[0] == 0
    assert archivo.read_text(encoding="utf-8") != "original"


# --- Reglas del JSON ---------------------------------------------------------

def test_paquete_vacio(paq, d_paq):
    d_paq["contenido"]["paquetes"][0]["clases"] = []
    assert "Catálogo" in errores_json(paq, d_paq)


def test_clase_repetida(paq, d_paq):
    d_paq["contenido"]["paquetes"][0]["clases"].append({"nombre": "Multa"})
    e = errores_json(paq, d_paq)
    assert "Multa" in e and "Catálogo" in e and "Préstamos" in e


def test_visibilidad_invalida(paq, d_paq):
    d_paq["contenido"]["paquetes"][0]["clases"][0]["visibilidad"] = "~"
    assert "visibilidad" in errores_json(paq, d_paq)


def test_tipo_de_dependencia_no_permitido(paq, d_paq):
    d_paq["contenido"]["dependencias"][0]["tipo"] = "use"
    assert "Préstamos a Catálogo" in errores_json(paq, d_paq)


def test_paquete_inexistente(paq, d_paq):
    d_paq["contenido"]["dependencias"][0]["a"] = "Revistas"
    assert "«Revistas» no existe" in errores_json(paq, d_paq)


def test_dependencia_sin_clases(paq, d_paq):
    d_paq["contenido"]["dependencias"][0].pop("clases")
    assert "no cita las clases" in errores_json(paq, d_paq)


def test_dependencia_a_externo_no_cita_clases(paq, d_paq):
    diagramas.validar_entrada(paq.TIPO, d_paq)


def test_clase_citada_ausente(paq, d_paq):
    d_paq["contenido"]["dependencias"][0]["clases"] = ["Revista"]
    assert "«Revista» no está en «Catálogo»" in errores_json(paq, d_paq)


def test_clase_citada_privada(paq, d_paq):
    d_paq["contenido"]["paquetes"][0]["clases"][0]["visibilidad"] = "-"
    e = errores_json(paq, d_paq)
    assert "«Libro» no es pública" in e and "Préstamos a Catálogo" in e


def test_ciclo_con_ruta_completa(paq, d_paq):
    d_paq["contenido"]["dependencias"].append({"de": "Catálogo", "a": "Préstamos", "tipo": "import", "clases": ["Prestamo"]})
    e = errores_json(paq, d_paq)
    assert "ciclo" in e and ("Catálogo → Préstamos → Catálogo" in e or "Préstamos → Catálogo → Préstamos" in e)


def test_generalizacion_a_paquete_inexistente(paq, d_paq):
    d_paq["contenido"]["generalizaciones"] = [{"especifico": "Préstamos", "general": "Pagos"}]
    assert "«Pagos» no existe" in errores_json(paq, d_paq)


# --- Cobertura contra las fuentes ---------------------------------------------

def _dc(tmp_path, nombre, clases):
    lineas = ["@startuml"] + [f"class {c} <<{t}>>" for c, t in clases] + ["@enduml"]
    (tmp_path / f"DC {nombre}.puml").write_text("\n".join(lineas), encoding="utf-8")


def test_cobertura_clase_sin_paquete(paq, d_paq, tmp_path):
    _dc(tmp_path, "Prestar libros", [("PantallaPrestamos", "boundary")])
    d_paq["fuentes"]["clases"] = [str(tmp_path / "DC *.puml")]
    hallazgos = paq.cruces(d_paq)
    assert any(h.fragmento == "PantallaPrestamos" and "DC Prestar libros" in h.mensaje for h in hallazgos)


def test_cobertura_clase_del_dominio_sin_paquete(paq, d_paq):
    d_paq["contenido"]["paquetes"][1]["clases"].pop()  # Multa
    hallazgos = paq.cruces(d_paq)
    assert any(h.fragmento == "Multa" and "Modelo de dominio" in h.mensaje for h in hallazgos)


def test_cobertura_clase_inventada(paq, d_paq):
    d_paq["contenido"]["paquetes"][0]["clases"].append({"nombre": "Revista"})
    hallazgos = paq.cruces(d_paq)
    assert any(h.fragmento == "Revista" and "no se inventan" in h.mensaje for h in hallazgos)


def test_cobertura_completa_con_dc(paq, d_paq, tmp_path):
    _dc(tmp_path, "Prestar libros", [("PantallaPrestamos", "boundary"), ("BDPrestamos", "entity")])
    d_paq["fuentes"]["clases"] = [str(tmp_path / "DC *.puml")]
    d_paq["contenido"]["paquetes"][1]["clases"] += [{"nombre": "PantallaPrestamos", "visibilidad": "-"},
                                                    {"nombre": "BDPrestamos"}]
    assert paq.cruces(d_paq) == []


def test_sin_fuentes_es_aviso(paq, d_paq):
    d_paq.pop("fuentes")
    hallazgos = paq.cruces(d_paq)
    assert [(h.regla, h.nivel) for h in hallazgos] == [("P10-COBERTURA", "avisa")]


def test_patron_sin_clases_bloquea(paq, d_paq, tmp_path):
    d_paq["fuentes"]["clases"] = [str(tmp_path / "nada *.puml")]
    assert any(h.regla == "FUENTE" for h in paq.cruces(d_paq))


# --- Validador de .puml ------------------------------------------------------

BASE = """@startuml
title DP S
package "S" as S {
  package "A" as A {
  }
  note bottom of A
    + Uno
  end note
  package "B" as B {
  }
  note bottom of B
    + Dos
  end note
}
A ..> B : <<import>>
@enduml
"""


def test_detecta_paquetes():
    assert v.detectar(BASE) == v.PAQUETES


def test_no_confunde_otros_tipos():
    assert v.detectar("@startuml\nclass A\npackage P {\n}\nnote bottom of P\n+ A\nend note\n@enduml\n") == v.CLASES
    assert v.detectar("@startuml\n[*] --> A\nA --> [*]\n@enduml\n") == v.ESTADOS


def test_base_sin_problemas():
    assert v.analizar(BASE) == []


def test_paquete_sin_nota_con_linea():
    t = BASE.replace("  note bottom of B\n    + Dos\n  end note\n", "")
    problemas = [p for p in v.analizar(t) if p.regla == "P10-NOTA"]
    assert len(problemas) == 1 and problemas[0].linea == 9 and "«B»" in problemas[0].motivo


def test_estereotipo_incorrecto():
    t = BASE.replace(": <<import>>", ": <<use>>")
    assert ("P10-ESTEREOTIPO", v.ERROR) in reglas(t)


def test_access_y_guillemets_validos():
    assert reglas(BASE.replace("<<import>>", "«access»")) == set()


def test_flecha_solida_es_error():
    assert ("P10-ESTEREOTIPO", v.ERROR) in reglas(BASE.replace("A ..> B : <<import>>", "A --> B"))


def test_ciclo_en_puml():
    t = BASE.replace("@enduml", "B ..> A : <<import>>\n@enduml")
    problemas = [p for p in v.analizar(t) if p.regla == "P10-CICLO"]
    assert problemas and "A → B → A" in problemas[0].motivo


def test_clase_repetida_en_puml():
    t = BASE.replace("    + Dos\n", "    + Dos\n    + Uno\n")
    problemas = [p for p in v.analizar(t) if p.regla == "P10-REPETIDA"]
    assert problemas and "«Uno»" in problemas[0].motivo and "A, B" in problemas[0].motivo


def test_externo_con_clases():
    t = BASE.replace("@enduml", 'package "X" as X <<sistema externo>> {\n}\nnote bottom of X\n+ Tres\nend note\n@enduml')
    assert ("P10-EXTERNO", v.ERROR) in reglas(t)


def test_sin_visibilidad_es_aviso():
    assert ("P10-VISIBILIDAD", v.AVISO) in reglas(BASE.replace("+ Dos", "Dos"))


def test_paquete_no_definido():
    assert ("P10-DEFINIDO", v.ERROR) in reglas(BASE.replace("A ..> B", "A ..> C"))


def test_acoplamiento():
    paquetes = "".join(f'  package "{n}" as {n} {{\n  }}\n  note bottom of {n}\n    + C{n}\n  end note\n' for n in "ABCDE")
    flechas = "".join(f"A ..> {n} : <<import>>\n" for n in "BCD")
    t = f"@startuml\npackage \"S\" as S {{\n{paquetes}}}\n{flechas}@enduml\n"
    problemas = [p for p in v.analizar(t) if p.regla == "P10-ACOPLAMIENTO"]
    assert len(problemas) == 1 and "«A»" in problemas[0].motivo and problemas[0].nivel == v.AVISO


def test_sistema_pequeno_sin_aviso_de_acoplamiento():
    t = BASE.replace("@enduml", "")
    t = t.replace("}\nA ..>", '  package "C" as C {\n  }\n  note bottom of C\n    + Tres\n  end note\n}\nA ..>')
    t += "A ..> C : <<import>>\n@enduml\n"
    assert ("P10-ACOPLAMIENTO", v.AVISO) not in reglas(t)


def test_validador_no_modifica(tmp_path):
    import subprocess
    import sys
    archivo = tmp_path / "x.puml"
    archivo.write_text(BASE.replace("+ Dos", "Dos"), encoding="utf-8")
    antes = archivo.read_bytes()
    r = subprocess.run([sys.executable, str(SKILLS / "_rup-comun" / "validar_puml.py"), str(archivo), "--tipo", "paquetes"],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "P10-VISIBILIDAD" in r.stdout
    assert archivo.read_bytes() == antes
