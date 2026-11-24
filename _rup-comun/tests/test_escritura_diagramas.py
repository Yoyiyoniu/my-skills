"""Reglas de escritura de los diagramas: ver _rup-comun/reglas-diagramas.md."""
import pytest

from rup_comun import validar_puml as v


def reglas(texto, tipo):
    return {(p.regla, p.nivel) for p in v.analizar(texto, tipo)}


def clase(*miembros, extra=""):
    cuerpo = "\n".join(f"  {m}" for m in miembros)
    return f"@startuml\nclass Contrato {{\n{cuerpo}\n}}\nclass Otra\nContrato \"1\" -- \"1\" Otra : Tiene\n{extra}\n@enduml\n"


# Modelo de clases

def test_clase_correcta_sin_hallazgos():
    texto = clase("fechaDeInicio : Fecha", "foto : Imagen [1..*]", "esVigente : Booleano", "renovar(fecha : Fecha) : Booleano",
                  "cancelar()")
    assert v.analizar(texto, v.CLASES) == []


@pytest.mark.parametrize("nombre", ["contratoVigente", '"Contrato vigente"', "Contrato_Vigente"])
def test_n1_clase_no_pascal(nombre):
    texto = f"@startuml\nclass {nombre}\nclass B\n{nombre} \"1\" -- \"1\" B : Tiene\n@enduml\n"
    assert ("N1", v.ERROR) in reglas(texto, v.CLASES)


def test_n1_nombre_correcto():
    texto = '@startuml\nclass CantidadDeDinero\nclass B\nCantidadDeDinero "1" -- "1" B : Tiene\n@enduml\n'
    assert not [p for p in v.analizar(texto, v.CLASES) if p.regla == "N1"]


def test_n1_aplica_en_la_realizacion():
    texto = '@startuml\nclass controlPago <<control>>\nclass GUIPago <<boundary>>\nGUIPago "1" -- "1" controlPago\n@enduml\n'
    assert ("N1", v.ERROR) in reglas(texto, v.CLASES)


@pytest.mark.parametrize("miembro", ["direccion", "Direccion : Texto", "fecha_inicio : Fecha", "foto : Imagen [varios]"])
def test_n3_atributo_mal_escrito(miembro):
    assert ("N3", v.ERROR) in reglas(clase(miembro), v.CLASES)


def test_n4_booleano_sin_verbo():
    problemas = [p for p in v.analizar(clase("vigente : Booleano"), v.CLASES) if p.regla == "N4"]
    assert problemas and problemas[0].nivel == v.ERROR and "esVigente" in problemas[0].motivo


def test_n4_booleano_con_verbo():
    assert ("N4", v.ERROR) not in reglas(clase("tieneAdeudo : Booleano"), v.CLASES)


def test_n5_atributo_plural():
    assert ("N5", v.AVISO) in reglas(clase("fotos : Imagen [1..*]"), v.CLASES)


def test_n6_tipo_no_pascal():
    assert ("N6", v.AVISO) in reglas(clase("precio : dinero"), v.CLASES)


def test_n6_tipo_es_una_clase():
    problemas = [p for p in v.analizar(clase("otra : Otra"), v.CLASES) if p.regla == "N6"]
    assert problemas and problemas[0].nivel == v.AVISO and "asociación" in problemas[0].motivo


@pytest.mark.parametrize("miembro", ["Renovar()", "renovar_contrato()", "renovar() extra"])
def test_n7_operacion_mal_escrita(miembro):
    assert ("N7", v.ERROR) in reglas(clase(miembro), v.CLASES)


def test_pendiente_en_miembro_no_es_error():
    assert not v.errores(v.analizar(clase("direccion : [PENDIENTE: tipo]"), v.CLASES))


def test_n8_asociacion_no_pascal():
    texto = '@startuml\nclass A\nclass B\nA "1" -- "0..*" B : solicita\n@enduml\n'
    assert ("N8", v.ERROR) in reglas(texto, v.CLASES)


def test_n8_asociacion_con_direccion():
    texto = '@startuml\nclass A\nclass B\nA "1" -- "0..*" B : Solicita >\n@enduml\n'
    assert ("N8", v.ERROR) not in reglas(texto, v.CLASES)


def test_n10_agregacion_con_nombre():
    texto = '@startuml\nclass A\nclass B\nA "1" o-- "0..*" B : Incluye\n@enduml\n'
    assert ("N10", v.AVISO) in reglas(texto, v.CLASES)


def test_n11_asterisco_solo():
    texto = '@startuml\nclass A\nclass B\nA "1" -- "*" B : Tiene\n@enduml\n'
    assert ("N11", v.AVISO) in reglas(texto, v.CLASES)
    assert ("N11", v.AVISO) not in reglas(texto.replace('"*"', '"0..*"'), v.CLASES)


def test_n12_dos_asociaciones_sin_nombre():
    texto = '@startuml\nclass A\nclass B\nA "1" -- "1" B\nA "1" -- "0..*" B\n@enduml\n'
    assert ("N12", v.AVISO) in reglas(texto, v.CLASES)


def test_n12_dos_asociaciones_con_nombre():
    texto = '@startuml\nclass A\nclass B\nA "1" -- "1" B : Tiene\nA "1" -- "0..*" B : Solicita\n@enduml\n'
    assert ("N12", v.AVISO) not in reglas(texto, v.CLASES)


def test_n13_subclase_sin_miembros():
    texto = "@startuml\nclass Usuario {\n  nombre : Texto\n}\nclass Docente\nUsuario <|-- Docente\n@enduml\n"
    assert ("N13", v.AVISO) in reglas(texto, v.CLASES)


def test_n14_atributo_repetido():
    texto = ("@startuml\nclass Usuario {\n  nombre : Texto\n}\nclass Docente {\n  nombre : Texto\n}\n"
             "Usuario <|-- Docente\n@enduml\n")
    assert ("N14", v.AVISO) in reglas(texto, v.CLASES)
    assert ("N13", v.AVISO) not in reglas(texto, v.CLASES)


# Realización de casos de uso

SEC = "@startuml\nactor A\nboundary GUIx\ncontrol Controlx\nentity E\nactor S <<sistema>>\n{}\n@enduml\n"


def sec(*mensajes):
    return SEC.format("\n".join(mensajes))


def test_secuencia_correcta_sin_hallazgos():
    texto = sec("A -> GUIx : Registrar préstamo", "GUIx -> Controlx : registrarPrestamo(usuario)",
                "Controlx -> Controlx : validarAdeudos()", "Controlx -> E : <<create>> crear(usuario)",
                "E -> S : consultarUsuario(id)", "S --> E : datosDelUsuario", "E --> Controlx : prestamo = crear",
                "Controlx --> GUIx : prestamo", "GUIx --> A : Mostrar confirmación")
    assert v.analizar(texto, v.SECUENCIA) == []


def test_m1_primer_mensaje_de_un_objeto():
    assert ("M1", v.ERROR) in reglas(sec("Controlx -> E : consultar()"), v.SECUENCIA)


def test_m1_primer_mensaje_del_actor():
    assert ("M1", v.ERROR) not in reglas(sec("A -> GUIx : Consultar"), v.SECUENCIA)


@pytest.mark.parametrize("mensaje", ["A -> GUIx : registrarPrestamo()", "A -> GUIx : crear horario"])
def test_m2_mensaje_del_actor(mensaje):
    assert ("M2", v.ERROR) in reglas(sec(mensaje), v.SECUENCIA)


def test_m2_prosa_correcta():
    assert not v.analizar(sec("A -> GUIx : Crear horario"), v.SECUENCIA)


@pytest.mark.parametrize("texto", ["Validar los cursos", "ValidarCursos()", "validar cursos()"])
def test_m3_mensaje_entre_objetos(texto):
    assert ("M3", v.ERROR) in reglas(sec("A -> GUIx : Validar", f"GUIx -> Controlx : {texto}"), v.SECUENCIA)


def test_m3_revisa_la_firma_tras_el_estereotipo():
    base = ("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()")
    assert ("M3", v.ERROR) not in reglas(sec(*base, "Controlx -> E : <<create>> crear(usuario)"), v.SECUENCIA)
    assert ("M3", v.ERROR) in reglas(sec(*base, "Controlx -> E : <<create>> Crear usuario"), v.SECUENCIA)
    assert ("M3", v.ERROR) in reglas(sec(*base, "Controlx -> E : <<destroy>> eliminar"), v.SECUENCIA)


def test_m4_mensaje_con_sistema_externo():
    base = ("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()", "Controlx -> E : consultar()")
    assert ("M4", v.ERROR) in reglas(sec(*base, "E -> S : consultar el usuario"), v.SECUENCIA)
    assert ("M4", v.ERROR) not in reglas(sec(*base, "E -> S : consultarUsuario(id)"), v.SECUENCIA)


@pytest.mark.parametrize("texto", ["ok()", "registrar(datos)"])
def test_m5_respuesta_entre_objetos(texto):
    assert ("M5", v.ERROR) in reglas(sec("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()",
                                         f"Controlx --> GUIx : {texto}"), v.SECUENCIA)


@pytest.mark.parametrize("texto", ["préstamo registrado", "OK", "lista de inmuebles"])
def test_m5_respuesta_en_prosa(texto):
    assert ("M5", v.ERROR) not in reglas(sec("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()",
                                             f"Controlx --> GUIx : {texto}"), v.SECUENCIA)


def test_m5_respuesta_con_asignacion():
    assert ("M5", v.ERROR) not in reglas(sec("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()",
                                             "Controlx --> GUIx : prestamo = registrar"), v.SECUENCIA)


def test_m6_firma_hacia_un_actor():
    assert ("M6", v.ERROR) in reglas(sec("A -> GUIx : Registrar", "GUIx --> A : mostrarConfirmacion()"), v.SECUENCIA)


def test_m7_respuesta_correcta():
    texto = sec("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()", "Controlx -> E : guardar()",
                "E --> Controlx : prestamo", "Controlx --> GUIx : prestamo")
    assert not [p for p in v.analizar(texto, v.SECUENCIA) if p.regla == "M7"]


def test_m7_respuesta_a_otro_objeto():
    texto = sec("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()", "Controlx -> E : guardar()",
                "E --> GUIx : prestamo")
    assert ("M7", v.ERROR) in reglas(texto, v.SECUENCIA)


def test_m7_respuesta_sin_llamada_pendiente():
    texto = sec("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()", "Controlx --> GUIx : prestamo",
                "Controlx --> GUIx : otro")
    assert ("M7", v.AVISO) in reglas(texto, v.SECUENCIA)


def test_m7_flecha_invertida():
    texto = sec("A -> GUIx : Registrar", "GUIx -> Controlx : registrar()", "GUIx <-- Controlx : prestamo")
    assert not [p for p in v.analizar(texto, v.SECUENCIA) if p.regla == "M7"]


# Diagrama de estados

def estados(*lineas):
    return "@startuml\nstate Activo\nstate Vencido\n[*] --> Activo\n" + "\n".join(lineas) + "\nVencido --> [*]\n@enduml\n"


def test_estados_correctos_sin_hallazgos():
    texto = estados("Activo --> Vencido : vencimiento del plazo [sin renovación] / generar multa",
                    "Activo : entry / registrar fecha", "Vencido : exit / cerrar expediente")
    assert v.analizar(texto, v.ESTADOS) == []


def test_t1_estado_con_espacio():
    texto = '@startuml\nstate "Con adeudo" as Conadeudo\nstate Pagado\n[*] --> Conadeudo\nConadeudo --> Pagado : pago\nPagado --> [*]\n@enduml\n'
    problemas = [p for p in v.analizar(texto, v.ESTADOS) if p.regla == "T1"]
    assert problemas and problemas[0].nivel == v.ERROR and "ConAdeudo" in problemas[0].motivo


def test_t1_estado_en_infinitivo():
    texto = "@startuml\n[*] --> Registrar\nRegistrar --> Activo : alta\nActivo --> [*]\n@enduml\n"
    assert ("T1", v.AVISO) in reglas(texto, v.ESTADOS)


@pytest.mark.parametrize("etiqueta", ["vencimiento [x] extra", "vencimiento /", "vencimiento []"])
def test_t3_transicion_mal_escrita(etiqueta):
    assert ("T3", v.ERROR) in reglas(estados(f"Activo --> Vencido : {etiqueta}"), v.ESTADOS)


def test_t4_evento_en_infinitivo():
    problemas = [p for p in v.analizar(estados("Activo --> Vencido : renovar"), v.ESTADOS) if p.regla == "T4"]
    assert problemas and problemas[0].nivel == v.AVISO and "sustantivo" in problemas[0].motivo


def test_t4_evento_en_mayusculas():
    assert ("T4", v.AVISO) in reglas(estados("Activo --> Vencido : Vencimiento"), v.ESTADOS)


def test_t6_accion_sin_verbo():
    assert ("T6", v.AVISO) in reglas(estados("Activo --> Vencido : vencimiento / multa"), v.ESTADOS)


def test_t6_accion_de_estado_sin_verbo():
    assert ("T6", v.AVISO) in reglas(estados("Activo --> Vencido : vencimiento", "Activo : entry / fecha"), v.ESTADOS)


def test_t7_transiciones_ambiguas():
    texto = estados("Activo --> Vencido : vencimiento [x]", "Activo --> Activo : vencimiento [x]")
    assert ("T7", v.ERROR) in reglas(texto, v.ESTADOS)


def test_t7_condiciones_distintas():
    texto = estados("Activo --> Vencido : vencimiento [sin renovación]", "Activo --> Activo : vencimiento [con renovación]")
    assert ("T7", v.ERROR) not in reglas(texto, v.ESTADOS)


@pytest.mark.parametrize("linea", ["Activo : entry registrar fecha", "Activo : exit /"])
def test_t8_accion_de_estado_mal_escrita(linea):
    assert ("T8", v.ERROR) in reglas(estados("Activo --> Vencido : vencimiento", linea), v.ESTADOS)


# Catálogo común

import re  # noqa: E402

from conftest import SKILLS  # noqa: E402

CATALOGO = SKILLS / "_rup-comun" / "reglas-diagramas.md"
SKILLS_DIAGRAMAS = ["rup-diagrama-dominio", "rup-diagrama-secuencias", "rup-diagrama-estados"]
ID_REGLA = re.compile(r"^\| ([NMT]\d+) \|")


def filas(ruta):
    """Devuelve {ID: (fuente, control)} de las tablas de reglas del archivo."""
    resultado = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if ID_REGLA.match(linea):
            celdas = [c.strip() for c in linea.strip("|").split("|")]
            resultado[celdas[0]] = (celdas[-2], celdas[-1])
    return resultado


def test_catalogo_tiene_fuentes_conflictos_y_limites():
    texto = CATALOGO.read_text(encoding="utf-8")
    assert all(s in texto for s in ("## Fuentes", "## Conflictos entre fuentes", "## Lo que no se pudo verificar"))


@pytest.mark.parametrize("skill", SKILLS_DIAGRAMAS)
def test_ids_citados_existen_en_el_catalogo(skill):
    catalogo = filas(CATALOGO)
    propias = filas(SKILLS / skill / "references" / "reglas-escritura.md")
    assert propias
    for regla, (fuente, control) in propias.items():
        assert regla in catalogo, regla
        assert catalogo[regla] == (fuente, control), regla
    texto = (SKILLS / skill / "references" / "negative-prompt.md").read_text(encoding="utf-8")
    for regla in re.findall(r"\b([NMT]\d+)\b", texto):
        assert regla in catalogo, regla


def test_fuentes_citadas_existen():
    texto = CATALOGO.read_text(encoding="utf-8")
    definidas = set(re.findall(r"^\| (F\d+) \|", texto, re.M))
    for fuente, _ in filas(CATALOGO).values():
        for f in re.findall(r"\bF\d+\b", fuente):
            assert f in definidas, f


def test_reglas_con_control_estan_en_el_validador():
    codigo = (SKILLS / "_rup-comun" / "rup_comun" / "validar_puml.py").read_text(encoding="utf-8")
    controladas = [r for r, (_, control) in filas(CATALOGO).items() if control in ("Error", "Aviso")]
    assert len(controladas) > 20
    faltan = [r for r in controladas if f'"{r}"' not in codigo]
    assert not faltan, faltan



# Forma de la referencia

REF = ('@startuml\nactor A\nboundary "Pantalla Inmuebles" as UI\ncontrol "Control Inmuebles" as CTRL\n'
       'database "BD Inmuebles" as BD\nactor S <<sistema>>\n{}\n@enduml\n')


def ref(*mensajes):
    return REF.format("\n".join(mensajes))


def test_referencia_sin_hallazgos():
    texto = ref("A -> UI : Ingresar a sección de inmuebles", "UI -> CTRL : obtenerInmuebles()", "CTRL -> BD : consultar inmuebles",
                "BD --> CTRL : lista de inmuebles", "CTRL --> UI : lista de inmuebles", "UI --> A : Mostrar listado y opciones",
                "alt Registrar propiedad", 'A -> UI : Seleccionar "Agregar propiedad"', "UI --> A : Mostrar formulario de registro",
                "A -> UI : Ingresar información del inmueble", "UI -> CTRL : validarDatos(inmueble)",
                "alt Datos incompletos o inválidos", "CTRL --> UI : errores de validación", "UI --> A : Indicar datos a corregir",
                "else Datos válidos", "CTRL --> UI : datos válidos", "A -> UI : Confirmar registro",
                "UI -> CTRL : registrarInmueble(inmueble)", "CTRL -> BD : insertar inmueble", "BD --> CTRL : OK",
                "CTRL --> UI : registro exitoso", 'UI --> A : "Propiedad registrada correctamente"', "end",
                "else Consultar propiedad", "A -> UI : Seleccionar propiedad del listado", "UI -> CTRL : obtenerInmueble(id)",
                "CTRL -> BD : consultar inmueble", "BD --> CTRL : datos del inmueble", "CTRL --> UI : datos del inmueble",
                "UI --> A : Mostrar información de la propiedad", "end")
    assert v.analizar(texto, v.SECUENCIA) == []


def test_pantalla_hacia_la_base():
    assert ("P7-COMUNICACION", v.ERROR) in reglas(ref("A -> UI : Ver", "UI -> BD : consultar inmuebles"), v.SECUENCIA)


def test_control_hacia_sistema_externo():
    texto = ref("A -> UI : Pagar", "UI -> CTRL : pagar()", "CTRL -> S : cobrar(monto, metodo)", "S --> CTRL : resultado")
    assert v.analizar(texto, v.SECUENCIA) == []


@pytest.mark.parametrize("texto", ["insertarInmueble()", "Insertar inmueble"])
def test_m14_mensaje_a_la_base(texto):
    assert ("M14", v.ERROR) in reglas(ref("A -> UI : Ver", "UI -> CTRL : ver()", f"CTRL -> BD : {texto}"), v.SECUENCIA)


def test_m14_prosa_correcta():
    assert ("M14", v.ERROR) not in reglas(ref("A -> UI : Ver", "UI -> CTRL : ver()", "CTRL -> BD : insertar inmueble"), v.SECUENCIA)


def test_m6_texto_entre_comillas():
    assert not v.analizar(ref("A -> UI : Ver", 'UI --> A : "Propiedad registrada correctamente"'), v.SECUENCIA)


def test_m7_misma_llamada_en_dos_ramas():
    texto = ref("A -> UI : Registrar", "UI -> CTRL : validarDatos(inmueble)", "alt Datos inválidos",
                "CTRL --> UI : errores de validación", "else Datos válidos", "CTRL --> UI : datos válidos", "end")
    assert not [p for p in v.analizar(texto, v.SECUENCIA) if p.regla == "M7"]


def test_m7_sin_ramas_sigue_avisando():
    texto = ref("A -> UI : Registrar", "UI -> CTRL : validarDatos(inmueble)", "CTRL --> UI : errores",
                "CTRL --> UI : datos válidos")
    assert ("M7", v.AVISO) in reglas(texto, v.SECUENCIA)


def test_referencia_de_la_profesora_sin_hallazgos():
    from conftest import SKILLS
    texto = (SKILLS / "rup-diagrama-secuencias" / "assets" / "referencia.puml").read_text(encoding="utf-8")
    assert v.analizar(texto, v.SECUENCIA) == []
