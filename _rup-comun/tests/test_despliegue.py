"""Diagrama de despliegue (práctica 11): generador y validador."""
import copy
import json

import pytest
from conftest import cargar_generador, ejemplo

from rup_comun import diagramas, entrada, validar_puml as v


@pytest.fixture(scope="session")
def dd():
    return cargar_generador("rup-diagrama-despliegue")


@pytest.fixture
def d_dd():
    return copy.deepcopy(ejemplo("rup-diagrama-despliegue"))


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


def reglas(contenido):
    return {(p.regla, p.nivel) for p in v.analizar(contenido, v.DESPLIEGUE)}


# --- Generador ---------------------------------------------------------------

def test_ejemplo_genera_sin_errores_ni_avisos(dd, d_dd, tmp_path, capsys):
    codigo, salida = correr(dd, d_dd, tmp_path)
    assert codigo == 0
    archivo = salida / "DD Sistema bibliotecario.puml"
    assert archivo.is_file()
    assert "Avisos" not in capsys.readouterr().out
    assert v.analizar(archivo.read_text(encoding="utf-8"), v.DESPLIEGUE) == []


def test_texto_exacto_de_nodos_artefactos_y_conectores(dd, d_dd):
    t = texto(dd, d_dd)
    assert 'node "Servidor de aplicaciones" as Servidordeaplicaciones <<processor>> {' in t
    assert '  artifact "Sistema de Biblioteca" as SistemadeBiblioteca <<artifact>>' in t
    assert 'node "Lector de código de barras" as Lectordecodigodebarras <<device>> {' in t
    assert "Servidordeaplicaciones -- Terminaldelbibliotecario : HTTPS" in t
    assert t.startswith("@startuml\ntitle DD Sistema bibliotecario\n") and t.endswith("@enduml\n")


def test_carpeta_por_defecto(dd, d_dd):
    assert dd.construir(d_dd)[0].carpeta == "docs/diagrama-despliegue"


def test_nombre_con_matricula(dd, d_dd, tmp_path):
    d_dd["matricula"] = "123456"
    assert correr(dd, d_dd, tmp_path)[0] == 0
    assert (tmp_path / "out" / "123456-DD Sistema bibliotecario.puml").is_file()


def test_no_sobrescribe_sin_opcion(dd, d_dd, tmp_path):
    assert correr(dd, d_dd, tmp_path)[0] == 0
    archivo = tmp_path / "out" / "DD Sistema bibliotecario.puml"
    archivo.write_text("original", encoding="utf-8")
    assert correr(dd, d_dd, tmp_path)[0] == 1
    assert archivo.read_text(encoding="utf-8") == "original"
    assert correr(dd, d_dd, tmp_path, "--sobrescribir")[0] == 0
    assert archivo.read_text(encoding="utf-8") != "original"


def test_registro_ausente_bloquea_la_version_final(dd, d_dd, tmp_path):
    codigo, salida = correr(dd, d_dd, tmp_path, registro=False)
    assert codigo == 1
    assert not (salida / "DD Sistema bibliotecario.puml").exists()


def test_pendientes_solo_generan_borrador(dd, d_dd, tmp_path):
    d_dd["contenido"]["descripcion"] = "[PENDIENTE: confirmar la descripción]"
    assert correr(dd, d_dd, tmp_path)[0] == 1
    assert correr(dd, d_dd, tmp_path, "--borrador")[0] == 0


# --- Reglas del JSON ---------------------------------------------------------

def test_tipo_de_nodo_no_permitido(dd, d_dd):
    d_dd["contenido"]["nodos"][0]["tipo"] = "servidor"
    assert "D2" in errores_json(dd, d_dd)


def test_tipo_nodo_genera_estereotipo_node(dd, d_dd):
    d_dd["contenido"]["nodos"][0]["tipo"] = "nodo"
    diagramas.validar_entrada(dd.TIPO, d_dd)
    assert 'node "Servidor de aplicaciones" as Servidordeaplicaciones <<node>> {' in texto(dd, d_dd)


def test_conector_sin_protocolo_se_rechaza(dd, d_dd):
    d_dd["contenido"]["conectores"][0].pop("protocolo")
    assert "contenido.conectores[0].protocolo" in errores_json(dd, d_dd)


def test_extremo_de_conector_sin_nodo_se_rechaza(dd, d_dd):
    d_dd["contenido"]["conectores"][0]["a"] = "Impresora inexistente"
    assert "D1" in errores_json(dd, d_dd)


# --- Validador de puml escrito a mano ----------------------------------------

def test_nodo_sin_estereotipo_informa_D2():
    t = '@startuml\nnode "Servidor" as Servidor\n@enduml\n'
    assert ("D2", v.ERROR) in reglas(t)


def test_nodo_con_estereotipo_node_no_informa_D2():
    t = '@startuml\nnode "Servidor" as Servidor <<node>>\n@enduml\n'
    assert "D2" not in {regla for regla, _ in reglas(t)}


def test_artefacto_fuera_de_nodo_informa_D6():
    t = '@startuml\nnode "Servidor" as Servidor <<processor>>\nartifact "App" as App\n@enduml\n'
    assert ("D6", v.ERROR) in reglas(t)


def test_conector_sin_protocolo_informa_D5():
    t = '@startuml\nnode "A" as A <<processor>>\nnode "B" as B <<device>>\nA -- B\n@enduml\n'
    assert ("D5", v.ERROR) in reglas(t)


def test_extremo_de_conector_sin_nodo_informa_D1():
    t = '@startuml\nnode "A" as A <<processor>>\nA -- B : HTTP\n@enduml\n'
    assert ("D1", v.ERROR) in reglas(t)


def test_ejemplo_se_detecta_como_despliegue(dd, d_dd):
    assert v.detectar(texto(dd, d_dd)) == v.DESPLIEGUE


def test_componente_dentro_del_nodo(dd, d_dd):
    d_dd["contenido"]["nodos"][0]["componentes"] = [{"nombre": "Gestión de contratos"}]
    t = texto(dd, d_dd)
    assert '  component "Gestión de contratos" as Gestiondecontratos <<component>>' in t
    assert v.analizar(t, v.DESPLIEGUE) == []


def test_componente_fuera_de_nodo_informa_D6():
    t = '@startuml\nclass "Gestión de contratos" as Gestiondecontratos <<component>>\n@enduml\n'
    assert ("D6", v.ERROR) in reglas(t)


def test_componente_repetido_se_rechaza(dd, d_dd):
    d_dd["contenido"]["nodos"][0]["componentes"] = [{"nombre": "Cobros"}, {"nombre": "Cobros"}]
    assert "Cobros" in errores_json(dd, d_dd)


def test_puerto_dentro_de_componente(dd, d_dd):
    d_dd["contenido"]["nodos"][0]["componentes"] = [
        {"nombre": "Pagos y cobros", "puertos": [{"nombre": "iPagoRenta"}]}]
    t = texto(dd, d_dd)
    assert '  component "Pagos y cobros" as Pagosycobros <<component>> {' in t
    assert '    port "iPagoRenta" as iPagoRenta' in t
    assert v.analizar(t, v.DESPLIEGUE) == []


def test_enlace_a_puerto(dd, d_dd):
    d_dd["contenido"]["nodos"][0]["componentes"] = [
        {"nombre": "Pagos y cobros", "puertos": [{"nombre": "iPagoRenta"}]}]
    d_dd["contenido"]["enlaces"] = [
        {"de": "Terminal del bibliotecario", "a": "iPagoRenta", "etiqueta": "pago"}]
    t = texto(dd, d_dd)
    assert "Terminaldelbibliotecario ..> iPagoRenta : pago" in t
    assert v.analizar(t, v.DESPLIEGUE) == []


def test_puerto_fuera_de_componente_informa_D6():
    t = '@startuml\nnode "A" as A <<processor>>\nport "iPago" as iPago\n@enduml\n'
    assert ("D6", v.ERROR) in reglas(t)


def test_vista_general_omite_componentes_y_enlaces(dd, d_dd):
    d_dd["vista"] = "general"
    d_dd["contenido"]["nodos"][0]["componentes"] = [{"nombre": "Pagos y cobros"}]
    d_dd["contenido"]["enlaces"] = [
        {"de": "Terminal del bibliotecario", "a": "Pagos y cobros"}]
    t = texto(dd, d_dd)
    assert "artifact " in t
    assert "component " not in t and "..>" not in t


def test_vista_componentes_solo_nodos_con_componentes(dd, d_dd):
    d_dd["vista"] = "componentes"
    d_dd["contenido"]["nodos"][0]["componentes"] = [
        {"nombre": "Pagos y cobros", "puertos": [{"nombre": "iPago"}]}]
    d_dd["contenido"]["enlaces"] = [
        {"de": "Servidor de aplicaciones", "a": "iPago"}]
    t = texto(dd, d_dd)
    assert "component " in t and "port " in t and "..>" in t
    assert "Terminal del bibliotecario" not in t
    assert dd.construir(d_dd)[0].nombre.endswith(" - Componentes")
