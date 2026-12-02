"""Revisa un .puml contra las reglas de las prácticas, sin dibujarlo.

Comprueba el subconjunto de PlantUML que usan las skills. Una línea que no
reconoce es un aviso, porque PlantUML admite más sintaxis.
"""
import re
import unicodedata
from collections import deque
from dataclasses import dataclass

ERROR = "error"
AVISO = "aviso"
SECUENCIA = "secuencia"
CLASES = "clases"
ESTADOS = "estados"
PAQUETES = "paquetes"
DESPLIEGUE = "despliegue"
DISENO_SEC = "diseno-secuencia"
DISENO_CLASES = "diseno-clases"

# Orden de izquierda a derecha en DS y DDS: monitos (actores y sistemas externos), GUI, control, entidades, BD.
JERARQUIA = {"actor": 0, "externo": 0, "boundary": 1, "control": 2, "entity": 3, "basedatos": 4}
PERMITIDOS = {
    "actor": {"boundary"},
    "boundary": {"actor", "control", "boundary"},
    "control": {"boundary", "control", "entity", "basedatos", "externo"},
    "entity": {"control", "entity", "externo", "basedatos"},
    "basedatos": {"control", "entity"},
    "externo": {"entity", "control"},
}
COMUNES = re.compile(r"^(title|hide|show|skinparam|scale|autonumber|left to right|top to bottom|header|footer|legend|"
                     r"end legend|caption|!)\b", re.I)
PARTICIPANTE = re.compile(
    r'^(actor|boundary|control|entity|participant|database|collections|queue)\s+'
    r'(?:"([^"]+)"(?:\s+as\s+(\S+))?|(\S+)(?:\s+as\s+"?([^"<]+?)"?)?)\s*(<<\s*[^>]+\s*>>)?(?:\s+#\S+)?$', re.I)
MENSAJE = re.compile(r'^("[^"]+"|[\w.]+)\s*(<?-{1,2}>{0,2}[xo]?)\s*("[^"]+"|[\w.]+)\s*(?:[+-]{2})?\s*(?::\s*(.*))?$')
BLOQUE = re.compile(r"^(alt|opt|loop|par|break|critical|group|ref)\b", re.I)
MULTIPLICIDAD = re.compile(r"^(\*|\d+(\.\.(\d+|\*))?)(\s*,\s*(\*|\d+(\.\.(\d+|\*))?))*$")
RELACION = re.compile(
    r'^("[^"]+"|[\w.]+)\s+(?:"([^"]*)"\s+)?(<\|--|--\|>|\*--|--\*|o--|--o|\.\.>|<\.\.|-->|<--|--|\.\.)\s+'
    r'(?:"([^"]*)"\s+)?("[^"]+"|[\w.]+)(?:\s*:\s*(.*))?$')
CLASE = re.compile(r'^(?:abstract\s+class|abstract|class|interface|enum)\s+("[^"]+"|[\w.]+)\s*(?:<<\s*(\w+)\s*>>)?\s*(\{)?\s*(\})?$',
                   re.I)
TRANSICION = re.compile(r"^(\[\*\]|\w+)\s*-+(?:\w+-+)?>\s*(\[\*\]|\w+)(?:\s*:\s*(.*))?$")
ESTADO = re.compile(r'^state\s+(?:"([^"]+)"\s+as\s+(\w+)|(\w+))\s*(\{)?\s*$', re.I)
DESCRIPCION_ESTADO = re.compile(r"^\w+\s*:\s*.+$")
CLASE_DE_INTERFAZ = re.compile(r"^(GUI|UI|Pantalla|Ventana|Formulario|Bot[oó]n|Men[uú]|Interfaz|Vista)", re.I)
CLASE_DE_SISTEMA = re.compile(r"^(Sistema|SGI|SGP)$", re.I)
SINGULARES_EN_S = {"mes", "país", "pais", "tesis", "análisis", "analisis", "crisis", "lunes", "martes", "miércoles",
                   "jueves", "viernes", "gas", "autobús", "estatus", "status"}

# Reglas de escritura: ver _rup-comun/reglas-diagramas.md.
_MAY = "A-ZÁÉÍÓÚÑÜ"
_LETRA = "A-Za-zÁÉÍÓÚÑÜáéíóúñü"
PASCAL = re.compile(rf"^[{_MAY}][{_LETRA}0-9]*$")
CAMEL = re.compile(rf"^[a-záéíóúñü][{_LETRA}0-9]*$")
PRIMERA_PALABRA = re.compile(r"^[a-záéíóúñü]+")
FIRMA = re.compile(rf"^([{_LETRA}_][\w]*)\s*\((.*)\)\s*(?::\s*(\S.*))?$")
ESTEREOTIPO_MENSAJE = re.compile(r"^<<\s*(create|destroy)\s*>>\s*", re.I)
SEPARADOR = re.compile(r"^(--|\.\.|==|__)")
MODIFICADOR = re.compile(r"\{(static|abstract|classifier|field|method)\}\s*", re.I)
VISIBILIDAD = re.compile(r"^[+\-#~]\s*")
SNAKE = re.compile(r"^[a-záéíóúñü_][a-záéíóúñü0-9_]*[?!]?$")
BOOLEANOS = {"booleano", "boolean", "bool", "logico", "lógico"}
VERBOS_BOOLEANOS = {"es", "esta", "está", "estan", "están", "tiene", "puede", "ha", "hay", "debe", "requiere", "permite",
                    "incluye", "acepta", "admite", "cuenta", "usa", "contiene", "existe", "fue", "son"}
ASOCIACIONES = {"--", "-->", "<--"}
AGREGACIONES = {"o--", "--o", "*--", "--*"}
ETIQUETA = re.compile(r"^(?P<evento>[^\[\]/]*?)\s*(?:\[(?P<condicion>[^\[\]]*)\])?\s*(?:(?P<barra>/)\s*(?P<accion>.*))?$")
ACCION_DE_ESTADO = re.compile(r"^(entry|exit)\b", re.I)
ACCION_DE_ESTADO_VALIDA = re.compile(r"^(entry|exit)\s*/\s*(\S.*)$", re.I)


@dataclass(frozen=True)
class Problema:
    linea: int
    regla: str
    motivo: str
    nivel: str

    def __str__(self):
        return f"línea {self.linea} [{self.regla}] {self.motivo}"


def errores(problemas):
    return [p for p in problemas if p.nivel == ERROR]


def avisos(problemas):
    return [p for p in problemas if p.nivel == AVISO]


def _limpiar(nombre):
    return nombre.strip().strip('"')


def _lineas(texto):
    """Produce (número, línea) sin vacías, comentarios, el contenido de notas ni bloques <style>."""
    en_nota = en_estilo = False
    for numero, cruda in enumerate(texto.splitlines(), 1):
        linea = cruda.strip()
        if en_estilo or linea.lower() == "<style>":
            en_estilo = linea.lower() != "</style>"
            continue
        if en_nota:
            en_nota = not re.match(r"^end\s*r?h?note$", linea, re.I)
            continue
        if not linea or linea.startswith("'"):
            continue
        if re.match(r"^[rh]?note\b", linea, re.I):
            en_nota = ":" not in linea
            continue
        yield numero, linea


def _estructura(texto):
    lineas = list(_lineas(texto))
    problemas = []
    inicios = [n for n, l in lineas if l.lower().startswith("@startuml")]
    finales = [n for n, l in lineas if l.lower().startswith("@enduml")]
    if not inicios:
        problemas.append(Problema(1, "ESTRUCTURA", "Falta @startuml", ERROR))
    if not finales:
        problemas.append(Problema(lineas[-1][0] if lineas else 1, "ESTRUCTURA", "Falta @enduml", ERROR))
    if len(inicios) > 1 or len(finales) > 1:
        problemas.append(Problema(1, "ESTRUCTURA", "Hay más de un diagrama en el archivo", ERROR))
    return problemas, [(n, l) for n, l in lineas if not l.startswith("@")]


def detectar(texto):
    if re.search(r"^\s*node\s+", texto, re.M | re.I):
        return DESPLIEGUE
    if (re.search(r"^\s*package\s", texto, re.M | re.I) and re.search(r"^\s*note\s+\w+\s+of\s", texto, re.M | re.I)
            and not re.search(r"^\s*(abstract\s+)?class\s", texto, re.M | re.I)):
        return PAQUETES
    if re.search(r"^title .*\bDDS\b", texto, re.M | re.I):
        return DISENO_SEC
    if re.search(r"^title .*\bDDC\b", texto, re.M | re.I):
        return DISENO_CLASES
    if re.search(r"^\s*(boundary|control|entity|database|participant|actor)\s", texto, re.M | re.I):
        return SECUENCIA
    if re.search(r"^\s*(\[\*\]\s*-|state\s)|-->\s*\[\*\]", texto, re.M | re.I):
        return ESTADOS
    if re.search(r"^\s*(abstract\s+)?class\s", texto, re.M | re.I):
        return CLASES
    return SECUENCIA


def _revisar_participante(numero, m, participantes):
    problemas = []
    tipo = m.group(1).lower()
    visible = m.group(2) or m.group(5) or m.group(4)
    ident = m.group(3) or m.group(4) or m.group(2)
    clase = visible.split(":")[-1].strip()
    estereotipo = (m.group(6) or "").lower()
    if tipo == "actor" and "sistema" in estereotipo:
        tipo = "externo"
    if tipo == "database":
        tipo = "basedatos"
    elif tipo in ("collections", "queue"):
        problemas.append(Problema(numero, "P7-ENTIDAD", f"«{visible}» usa {tipo}: declara una entidad con entity", ERROR))
        tipo = "entity"
    elif tipo == "participant":
        problemas.append(Problema(numero, "P7-ESTEREOTIPO",
                                  f"«{visible}» no tiene estereotipo: usa actor, boundary, control o entity", ERROR))
        tipo = "desconocido"
    if tipo == "boundary" and not re.match(r"^(GUI\S+|Pantalla \S.*)$", clase):
        problemas.append(Problema(numero, "P7-LIMITE", f"El límite «{clase}» debe llamarse «Pantalla <Nombre>» o GUI<Nombre>", ERROR))
    if tipo == "control" and not re.match(r"^Control ?\S.*$", clase):
        problemas.append(Problema(numero, "P7-CONTROL", f"El control «{clase}» debe llamarse «Control <Nombre>»", ERROR))
    if not participantes and tipo != "actor":
        problemas.append(Problema(numero, "P7-ORDEN", f"«{visible}» va primero: el actor que inicia debe ir a la izquierda",
                                  ERROR))
    anterior = next(reversed(participantes.items()), None)
    if (anterior and anterior[1] in JERARQUIA and anterior[1] != "basedatos" and tipo in JERARQUIA
            and JERARQUIA[tipo] < JERARQUIA[anterior[1]]):
        problemas.append(Problema(numero, "P7-ORDEN", f"«{visible}» va después de «{anterior[0]}»: el orden es actores, GUI, "
                                  "control, entidades y base de datos", ERROR))
    participantes[_limpiar(ident)] = tipo
    return problemas


def _revisar_mensaje(numero, m, participantes):
    origen, destino, _ = _sentido(m)
    problemas = [Problema(numero, "P7-DECLARADO", f"«{n}» se usa sin declararse", ERROR)
                 for n in (origen, destino) if n not in participantes]
    if problemas or origen == destino:
        return problemas
    tipo_origen, tipo_destino = participantes[origen], participantes[destino]
    if tipo_origen in PERMITIDOS and tipo_destino not in PERMITIDOS[tipo_origen] and tipo_destino != "desconocido":
        problemas.append(Problema(numero, "P7-COMUNICACION",
                                  f"{tipo_origen} «{origen}» no se comunica con {tipo_destino} «{destino}»", ERROR))
    return problemas


def _sentido(m):
    izquierda, flecha, derecha = _limpiar(m.group(1)), m.group(2), _limpiar(m.group(3))
    origen, destino = (derecha, izquierda) if flecha.startswith("<") else (izquierda, derecha)
    return origen, destino, "--" in flecha


def _revisar_mensaje_texto(numero, origen, destino, es_respuesta, texto, participantes):
    """M2 a M6: la forma del texto según quién envía y quién recibe."""
    texto = ESTEREOTIPO_MENSAJE.sub("", texto).strip()
    if _pendiente(texto):
        return []
    tipos = (participantes[origen], participantes[destino])
    if "actor" in tipos:
        regla = "M6" if es_respuesta and tipos[1] == "actor" else "M2"
        citado = len(texto) > 2 and texto[0] == texto[-1] == '"'
        if not texto or "(" in texto or not (citado or texto[0].isupper()):
            return [Problema(numero, regla, f"El mensaje «{texto}» con un actor debe ser prosa corta con mayúscula, o un texto "
                                            "entre comillas, sin paréntesis, como «Crear horario»", ERROR)]
        return []
    if es_respuesta:
        if not texto or "(" in texto:
            return [Problema(numero, "M5", f"La respuesta «{texto}» debe ser prosa corta sin paréntesis, como «lista de "
                                           "inmuebles» u «OK»", ERROR)]
        return []
    if tipos[1] == "basedatos":
        if not texto or "(" in texto or not texto[0].islower():
            return [Problema(numero, "M14", f"El mensaje «{texto}» a la base de datos debe ser prosa en minúsculas y sin "
                                            "paréntesis, como «consultar inmuebles»", ERROR)]
        return []
    regla = "M4" if "externo" in tipos else "M3"
    m = FIRMA.match(texto)
    if not m or not CAMEL.match(m.group(1)):
        return [Problema(numero, regla, f"El mensaje «{texto}» debe ser una firma en forma Camel, como «validarCursos(cursos)»",
                         ERROR)]
    return []


def _revisar_respuesta(numero, origen, destino, pila):
    """M7: la respuesta vuelve a quien hizo la llamada pendiente más reciente."""
    for i in range(len(pila) - 1, -1, -1):
        if pila[i][1] == origen:
            llamador = pila[i][0]
            del pila[i:]
            if llamador != destino:
                return [Problema(numero, "M7", f"«{origen}» responde a «{destino}», pero la llamada vino de «{llamador}»", ERROR)]
            return []
    return [Problema(numero, "M7", f"La respuesta de «{origen}» a «{destino}» no tiene una llamada pendiente", AVISO)]


def _revisar_escritura(numero, m, participantes, pila, primero, revisar_texto=_revisar_mensaje_texto):
    origen, destino, es_respuesta = _sentido(m)
    if origen not in participantes or destino not in participantes:
        return []
    problemas = []
    if primero and participantes[origen] != "actor":
        problemas.append(Problema(numero, "M1", f"El primer mensaje sale de «{origen}»: debe enviarlo el actor que inicia", ERROR))
    problemas += revisar_texto(numero, origen, destino, es_respuesta, (m.group(4) or "").strip(), participantes)
    if es_respuesta:
        problemas += _revisar_respuesta(numero, origen, destino, pila)
    elif origen != destino:
        pila.append((origen, destino))
    return problemas


def _revisar_orden_base(numero, m, participantes, diseno):
    """Una sola base, siempre a la derecha del todo; el DDS no lleva estereotipos."""
    problemas = []
    if "basedatos" in participantes.values():
        if m.group(1).lower() == "database":
            problemas.append(Problema(numero, "P7-BD-UNICA", "El sistema usa una sola base de datos", ERROR))
        else:
            problemas.append(Problema(numero, "P7-BD-ULTIMA", "La base de datos va al final, a la derecha del todo", ERROR))
    if diseno and m.group(6):
        problemas.append(Problema(numero, "DD-ESTEREOTIPO", f"El DDS no lleva estereotipos: quita {m.group(6)}", ERROR))
    return problemas


def _externos_sin_estereotipo(lineas):
    """El DDS no lleva <<sistema>>: un actor que habla con el control o una entidad, y nunca con la pantalla, es externo."""
    tipos = {}
    for _, linea in lineas:
        m = PARTICIPANTE.match(re.sub(r"^create\s+", "", linea, flags=re.I))
        if m:
            tipos[_limpiar(m.group(3) or m.group(4) or m.group(2))] = m.group(1).lower()
    externos, con_pantalla = set(), set()
    for _, linea in lineas:
        m = MENSAJE.match(linea)
        if m:
            origen, destino, _ = _sentido(m)
            for actor, otro in ((origen, destino), (destino, origen)):
                if tipos.get(actor) == "actor" and tipos.get(otro) in ("control", "entity"):
                    externos.add(actor)
                elif tipos.get(actor) == "actor" and tipos.get(otro) == "boundary":
                    con_pantalla.add(actor)
    return externos - con_pantalla


def _secuencia(lineas, revisar_texto=_revisar_mensaje_texto, diseno=False):
    problemas, participantes, bloques, pila = [], {}, [], []
    externos = _externos_sin_estereotipo(lineas) if diseno else set()
    primero = True
    for numero, linea in lineas:
        creacion = re.match(r"^create\s+(.+)$", linea, re.I)
        if creacion:
            m = PARTICIPANTE.match(creacion.group(1))
            if m:
                problemas += _revisar_participante(numero, m, participantes)
            elif _limpiar(creacion.group(1)) not in participantes:
                participantes[_limpiar(creacion.group(1))] = "desconocido"
            continue
        m = PARTICIPANTE.match(linea)
        if m:
            problemas += _revisar_orden_base(numero, m, participantes, diseno)
            problemas += _revisar_participante(numero, m, participantes)
            ident = _limpiar(m.group(3) or m.group(4) or m.group(2))
            if participantes[ident] == "actor" and ident in externos:
                participantes[ident] = "externo"
        elif BLOQUE.match(linea):
            if not linea.lower().startswith("ref"):
                bloques.append((numero, linea.split()[0], list(pila)))
        elif re.match(r"^else\b", linea, re.I):
            if not bloques:
                problemas.append(Problema(numero, "ESTRUCTURA", "else fuera de un bloque", ERROR))
            else:
                pila[:] = bloques[-1][2]
        elif re.match(r"^end$", linea, re.I):
            if bloques:
                bloques.pop()
            else:
                problemas.append(Problema(numero, "ESTRUCTURA", "end sin bloque abierto", ERROR))
        elif re.match(r"^(activate|deactivate|destroy|return|==|\.\.\.|\|\|\||newpage|box|end box)\b|^(==|\.\.\.|\|\|\|)", linea, re.I) \
                or COMUNES.match(linea):
            continue
        else:
            m = MENSAJE.match(linea)
            if m:
                problemas += _revisar_mensaje(numero, m, participantes)
                problemas += _revisar_escritura(numero, m, participantes, pila, primero, revisar_texto)
                primero = False
            else:
                problemas.append(Problema(numero, "SINTAXIS", f"Línea no reconocida: {linea[:60]}", AVISO))
    problemas += [Problema(n, "ESTRUCTURA", f"El bloque {b} no tiene end", ERROR) for n, b, _ in bloques]
    return problemas


def _parece_plural(nombre):
    n = nombre.lower()
    return len(n) > 3 and n.endswith("s") and n not in SINGULARES_EN_S


def _revisar_clase_de_dominio(numero, nombre):
    if CLASE_DE_SISTEMA.match(nombre):
        return [Problema(numero, "P6-SISTEMA", f"«{nombre}» representa el sistema completo: elimínala", ERROR)]
    if CLASE_DE_INTERFAZ.match(nombre):
        return [Problema(numero, "P6-INTERFAZ", f"«{nombre}» es de interfaz de usuario: elimínala", ERROR)]
    return []


def _pascal(texto):
    """Sugiere la forma Pascal de un texto: «Con adeudo» da «ConAdeudo»."""
    return "".join(p[:1].upper() + p[1:] for p in re.split(r"[\s_]+", texto.strip()) if p)


def _pendiente(texto):
    return "[PENDIENTE" in texto.upper()


def _revisar_nombre_de_clase(numero, nombre):
    if PASCAL.match(nombre):
        return []
    return [Problema(numero, "N1", f"La clase «{nombre}» debe estar en forma Pascal, sin espacios: «{_pascal(nombre)}»", ERROR)]


def _revisar_atributo(numero, texto, clases):
    """Devuelve (problemas, nombre) de un atributo `nombre : Tipo [min..max]`."""
    if ":" not in texto:
        return [Problema(numero, "N3", f"El atributo «{texto}» no tiene tipo: escribe «{texto} : Tipo»", ERROR)], texto
    nombre, resto = (x.strip() for x in texto.split(":", 1))
    problemas = []
    if not CAMEL.match(nombre):
        problemas.append(Problema(numero, "N3", f"El atributo «{nombre}» debe estar en forma Camel, como «fechaDeInicio»", ERROR))
    m = re.match(r"^(\S+?)\s*(?:\[([^\]]*)\])?$", resto)
    if not m:
        return problemas + [Problema(numero, "N3", f"El atributo «{texto}» debe escribirse «nombre : Tipo [min..max]»", ERROR)], nombre
    tipo, multiplicidad = m.group(1), m.group(2)
    if multiplicidad is not None and not MULTIPLICIDAD.match(multiplicidad.strip()):
        problemas.append(Problema(numero, "N3", f"Multiplicidad inválida en el atributo «{nombre}»: «{multiplicidad}»", ERROR))
    inicio = PRIMERA_PALABRA.match(nombre)
    primera = inicio.group() if inicio else nombre.lower()
    if tipo.lower() in BOOLEANOS:
        if primera not in VERBOS_BOOLEANOS:
            problemas.append(Problema(numero, "N4", f"El booleano «{nombre}» debe empezar por un verbo: «es{_pascal(nombre)}»",
                                      ERROR))
    elif _parece_plural(primera):
        problemas.append(Problema(numero, "N5", f"El atributo «{nombre}» parece plural: usa el singular y una multiplicidad",
                                  AVISO))
    if not PASCAL.match(tipo):
        problemas.append(Problema(numero, "N6", f"El tipo «{tipo}» de «{nombre}» debe estar en forma Pascal, como «Texto»", AVISO))
    elif tipo in clases:
        problemas.append(Problema(numero, "N6", f"El tipo de «{nombre}» es la clase «{tipo}»: modélalo como asociación", AVISO))
    return problemas, nombre


def _revisar_operacion(numero, texto):
    m = FIRMA.match(texto)
    if not m:
        return [Problema(numero, "N7", f"La operación «{texto}» debe escribirse «nombre(parametros) : Tipo»", ERROR)]
    if not CAMEL.match(m.group(1)):
        return [Problema(numero, "N7", f"La operación «{m.group(1)}» debe estar en forma Camel, como «renovar»", ERROR)]
    return []


def _revisar_miembros(miembros, clases):
    """Revisa los miembros de cada clase. Devuelve (problemas, {clase: atributos})."""
    problemas, atributos = [], {}
    for clase, lista in miembros.items():
        atributos[clase] = set()
        for numero, cruda in lista:
            texto = VISIBILIDAD.sub("", MODIFICADOR.sub("", cruda)).strip()
            if not texto or SEPARADOR.match(texto) or _pendiente(texto):
                continue
            if "(" in texto:
                problemas += _revisar_operacion(numero, texto)
            else:
                encontrados, nombre = _revisar_atributo(numero, texto, clases)
                problemas += encontrados
                atributos[clase].add(nombre)
    return problemas, atributos


def _revisar_relacion(numero, linea, m, clases):
    izquierda, mult_i, flecha, mult_d, derecha = (_limpiar(m.group(1)), m.group(2), m.group(3), m.group(4), _limpiar(m.group(5)))
    problemas = [Problema(numero, "P6-CLASE", f"La relación «{linea[:60]}» usa la clase «{n}», que no existe", ERROR)
                 for n in (izquierda, derecha) if n not in clases]
    if "|" in flecha or ".." in flecha:
        return problemas
    if not mult_i or not mult_d:
        problemas.append(Problema(numero, "P6-MULTIPLICIDAD", f"La relación «{linea[:60]}» necesita multiplicidad en ambos extremos",
                                  ERROR))
    for valor in (mult_i, mult_d):
        if valor and not valor.startswith("[PENDIENTE") and not MULTIPLICIDAD.match(valor):
            problemas.append(Problema(numero, "P6-MULTIPLICIDAD", f"Multiplicidad inválida: «{valor}»", ERROR))
        elif valor and any(parte.strip() == "*" for parte in valor.split(",")):
            problemas.append(Problema(numero, "N11", f"Multiplicidad «{valor}»: escribe el rango, como «0..*»", AVISO))
    nombre = _nombre_de_relacion(m)
    if nombre and flecha in ASOCIACIONES and not _pendiente(nombre) and not PASCAL.match(nombre):
        problemas.append(Problema(numero, "N8", f"La asociación «{nombre}» debe ser un verbo en forma Pascal: «{_pascal(nombre)}»",
                                  ERROR))
    if nombre and flecha in AGREGACIONES:
        problemas.append(Problema(numero, "N10", f"La agregación o composición «{nombre}» ya tiene nombre predefinido: quítalo",
                                  AVISO))
    return problemas


def _nombre_de_relacion(m):
    return (m.group(6) or "").strip().strip("<>").strip()


def _revisar_modelo(relaciones, miembros, atributos):
    """N12, N13 y N14: reglas que miran varias relaciones a la vez."""
    problemas, pares = [], {}
    for numero, _, m in relaciones:
        izquierda, flecha, derecha = _limpiar(m.group(1)), m.group(3), _limpiar(m.group(5))
        if flecha in ASOCIACIONES:
            pares.setdefault(frozenset((izquierda, derecha)), []).append((numero, _nombre_de_relacion(m)))
        if flecha in ("<|--", "--|>"):
            padre, hija = (izquierda, derecha) if flecha == "<|--" else (derecha, izquierda)
            if hija in atributos and not miembros.get(hija):
                problemas.append(Problema(numero, "N13", f"La subclase «{hija}» no tiene atributos ni operaciones propios", AVISO))
            for atributo in sorted(atributos.get(hija, set()) & atributos.get(padre, set())):
                problemas.append(Problema(numero, "N14", f"«{hija}» repite el atributo «{atributo}» de «{padre}»", AVISO))
    for par, lista in pares.items():
        if len(lista) > 1:
            problemas += [Problema(n, "N12", f"Hay varias asociaciones entre {' y '.join(sorted(par))}: cada una necesita nombre",
                                   AVISO) for n, nombre in lista if not nombre]
    return problemas


def _clases(lineas):
    problemas, clases, estereotipos, relaciones, miembros = [], {}, set(), [], {}
    actual = None
    for numero, linea in lineas:
        if actual:
            if linea.startswith("}"):
                actual = None
            else:
                miembros[actual].append((numero, linea))
            continue
        m = CLASE.match(linea)
        if m:
            nombre = _limpiar(m.group(1))
            clases[nombre] = numero
            miembros.setdefault(nombre, [])
            if m.group(2):
                estereotipos.add(m.group(2).lower())
            if m.group(3) and not m.group(4):
                actual = nombre
            continue
        m = RELACION.match(linea)
        if m:
            relaciones.append((numero, linea, m))
        elif not COMUNES.match(linea):
            problemas.append(Problema(numero, "SINTAXIS", f"Línea no reconocida: {linea[:60]}", AVISO))
    con_relacion = set()
    for numero, linea, m in relaciones:
        problemas += _revisar_relacion(numero, linea, m, clases)
        con_relacion |= {_limpiar(m.group(1)), _limpiar(m.group(5))}
    encontrados, atributos = _revisar_miembros(miembros, clases)
    problemas += encontrados + _revisar_modelo(relaciones, miembros, atributos)
    realizacion = bool(estereotipos & {"boundary", "control", "entity"})
    for nombre, numero in clases.items():
        problemas += _revisar_nombre_de_clase(numero, nombre)
        if not realizacion:
            problemas += _revisar_clase_de_dominio(numero, nombre)
            if _parece_plural(nombre):
                problemas.append(Problema(numero, "P6-SINGULAR", f"«{nombre}» parece plural: usa el singular", AVISO))
        if nombre not in con_relacion:
            problemas.append(Problema(numero, "P6-AISLADA", f"La clase «{nombre}» no participa en ninguna relación", AVISO))
    return problemas


def _es_infinitivo(palabra):
    base = unicodedata.normalize("NFD", palabra.lower())
    base = "".join(c for c in base if unicodedata.category(c) != "Mn")
    return len(base) > 3 and base.endswith(("ar", "er", "ir"))


def _primera(texto):
    partes = texto.split()
    return partes[0] if partes else ""


def _revisar_estado(numero, nombre):
    """T1: adjetivo o complemento en forma Pascal."""
    if not PASCAL.match(nombre):
        return [Problema(numero, "T1", f"El estado «{nombre}» debe estar en forma Pascal, sin espacios: «{_pascal(nombre)}»",
                         ERROR)]
    if _es_infinitivo(nombre):
        return [Problema(numero, "T1", f"El estado «{nombre}» parece una acción: usa un adjetivo, como «Registrado»", AVISO)]
    return []


def _revisar_accion(numero, accion):
    if accion and not _pendiente(accion) and not _es_infinitivo(_primera(accion)):
        return [Problema(numero, "T6", f"La acción «{accion}» debe empezar por un verbo en infinitivo, como «generar multa»",
                         AVISO)]
    return []


def _revisar_etiqueta(numero, etiqueta):
    """T3, T4 y T6. Devuelve (problemas, evento, condición)."""
    m = ETIQUETA.match(etiqueta)
    if not m or (m.group("barra") and not m.group("accion").strip()) or m.group("condicion") == "":
        return [Problema(numero, "T3", f"La transición «{etiqueta}» debe escribirse «evento [condición] / acción»", ERROR)], "", ""
    evento, condicion = m.group("evento").strip(), (m.group("condicion") or "").strip()
    problemas = []
    if evento and not _pendiente(evento):
        if _es_infinitivo(_primera(evento)):
            problemas.append(Problema(numero, "T4", f"El evento «{evento}» parece una acción: usa un sustantivo, como "
                                                    "«solicitud de baja»", AVISO))
        elif evento[0].isupper():
            problemas.append(Problema(numero, "T4", f"El evento «{evento}» va en minúsculas", AVISO))
    problemas += _revisar_accion(numero, (m.group("accion") or "").strip())
    return problemas, evento.lower(), condicion.lower()


def _revisar_descripcion(numero, linea):
    """T8: `Estado : entry / acción` y `Estado : exit / acción`."""
    texto = linea.split(":", 1)[1].strip()
    if not ACCION_DE_ESTADO.match(texto):
        return []
    m = ACCION_DE_ESTADO_VALIDA.match(texto)
    if not m:
        return [Problema(numero, "T8", f"«{texto}» debe escribirse «entry / acción» o «exit / acción»", ERROR)]
    return _revisar_accion(numero, m.group(2).strip())


def _revisar_transiciones(transiciones):
    """T3, T4, T6 y T7 sobre todas las transiciones."""
    problemas, vistas = [], set()
    for numero, a, _, etiqueta in transiciones:
        if not etiqueta:
            continue
        encontrados, evento, condicion = _revisar_etiqueta(numero, etiqueta)
        problemas += encontrados
        if a == "[*]" or not evento:
            continue
        clave = (a, evento, condicion)
        if clave in vistas:
            problemas.append(Problema(numero, "T7", f"«{a}» tiene dos transiciones con el evento «{evento}» y la misma "
                                                    "condición: deben ser distintas", ERROR))
        vistas.add(clave)
    return problemas


def _estados(lineas):
    problemas, declarados, transiciones = [], {}, []
    for numero, linea in lineas:
        m = ESTADO.match(linea)
        if m:
            declarados[m.group(2) or m.group(3)] = numero
            problemas += _revisar_estado(numero, m.group(1) or m.group(3))
            if m.group(4):
                problemas.append(Problema(numero, "SINTAXIS", "Estado compuesto sin revisar", AVISO))
            continue
        m = TRANSICION.match(linea)
        if m:
            transiciones.append((numero, m.group(1), m.group(2), (m.group(3) or "").strip()))
        elif DESCRIPCION_ESTADO.match(linea):
            problemas += _revisar_descripcion(numero, linea)
        elif not (COMUNES.match(linea) or linea == "}"):
            problemas.append(Problema(numero, "SINTAXIS", f"Línea no reconocida: {linea[:60]}", AVISO))
    problemas += _revisar_transiciones(transiciones)
    sin_declarar = {}
    for numero, a, b, _ in transiciones:
        for estado in (a, b):
            if estado != "[*]" and estado not in declarados:
                sin_declarar.setdefault(estado, numero)
    for estado, numero in sin_declarar.items():
        problemas += _revisar_estado(numero, estado)
    usados = {e for _, a, b, _ in transiciones for e in (a, b) if e != "[*]"}
    if declarados:
        for numero, a, b, _ in transiciones:
            for estado in (a, b):
                if estado != "[*]" and estado not in declarados:
                    problemas.append(Problema(numero, "P9-DEFINIDO", f"El estado «{estado}» no está definido", ERROR))
    estados = usados | set(declarados)
    if len(estados) == 1:
        problemas.append(Problema(1, "P9-CLASE", "Solo hay un estado: esta clase no necesita diagrama de estados", ERROR))
    iniciales = [b for _, a, b, _ in transiciones if a == "[*]"]
    if not iniciales:
        problemas.append(Problema(1, "P9-INICIAL", "Falta el estado inicial", ERROR))
    if not any(b == "[*]" for _, _, b, _ in transiciones):
        problemas.append(Problema(1, "P9-FINAL", "Falta el estado final", ERROR))
    for numero, a, b, etiqueta in transiciones:
        if "[*]" not in (a, b) and (not etiqueta or etiqueta[0] in "[/"):
            problemas.append(Problema(numero, "P9-EVENTO", f"La transición de «{a}» a «{b}» no tiene evento", ERROR))
    alcanzados, pendientes = set(iniciales), deque(iniciales)
    while pendientes:
        actual = pendientes.popleft()
        for _, a, b, _ in transiciones:
            if a == actual and b != "[*]" and b not in alcanzados:
                alcanzados.add(b)
                pendientes.append(b)
    if iniciales:
        for estado in sorted(estados - alcanzados):
            problemas.append(Problema(declarados.get(estado, 1), "P9-ALCANZABLE", f"El estado «{estado}» es inalcanzable", ERROR))
    con_salida = {a for _, a, _, _ in transiciones}
    for estado in sorted(estados - con_salida):
        problemas.append(Problema(declarados.get(estado, 1), "P9-SALIDA", f"El estado «{estado}» no tiene salida", AVISO))
    return problemas


PAQUETE = re.compile(r'^package\s+(?:"([^"]+)"(?:\s+as\s+(\w+))?|(\w+))\s*(?:<<\s*([^>]+?)\s*>>)?\s*(\{)?\s*(\})?$',
                     re.I)
NOTA_DE = re.compile(r"^note\s+(?:top|bottom|left|right)\s+of\s+(\w+)\s*$", re.I)
CLASE_EN_NOTA = re.compile(r"^([+#\-~])?\s*([\wÁÉÍÓÚÑÜáéíóúñü]+)$")
DEPENDENCIA = re.compile(r'^(\w+)\s*\.\.>\s*(\w+)(?:\s*:\s*(.*))?$')
GENERALIZACION = re.compile(r'^(\w+)\s*(--\|>|<\|--)\s*(\w+)$')
FLECHA_SOLIDA = re.compile(r'^(\w+)\s*(-->|<--|--|\.\.)\s*(\w+)(?:\s*:.*)?$')
ESTEREOTIPO_DEPENDENCIA = re.compile(r"^(?:<<|«)\s*(import|access)\s*(?:>>|»)$", re.I)
NODO_DD = re.compile(r'^node\s+(?:"([^"]+)"(?:\s+as\s+(\w+))?|(\w+))\s*(?:<<\s*([^>]+?)\s*>>)?\s*(\{)?\s*$', re.I)
CONTENIDO_DD = re.compile(r'^(?:artifact|component)\s+(?:"([^"]+)"(?:\s+as\s+(\w+))?|(\w+))\s*(?:<<\s*([^>]+?)\s*>>)?\s*(\{)?\s*$', re.I)
CLASE_COMPONENTE_DD = re.compile(r'^class\s+(?:"([^"]+)"(?:\s+as\s+(\w+))?|(\w+))\s*<<\s*component\s*>>\s*$', re.I)
PORTO_DD = re.compile(r'^port\s+(?:"([^"]+)"(?:\s+as\s+(\w+))?|(\w+))\s*$', re.I)
ENLACE_DD = re.compile(r'^(\w+)\s*\.\.>\s*(\w+)(?:\s*:\s*(.*))?$')
CONECTOR_DD = re.compile(r"^(\w+)\s*--\s*(\w+)(?:\s*:\s*(.*))?$")


def _ciclo_paquetes(aristas):
    estado, pila = {}, []

    def visitar(nodo):
        estado[nodo] = 1
        pila.append(nodo)
        for siguiente in sorted(aristas.get(nodo, ())):
            if estado.get(siguiente) == 1:
                return pila[pila.index(siguiente):] + [siguiente]
            if siguiente not in estado:
                ruta = visitar(siguiente)
                if ruta:
                    return ruta
        pila.pop()
        estado[nodo] = 2
        return None

    for nodo in sorted(aristas):
        if nodo not in estado:
            ruta = visitar(nodo)
            if ruta:
                return ruta
    return None


def _paquetes(texto):
    """Reglas de la práctica 10 sobre un diagrama de paquetes."""
    problemas = []
    paquetes = {}     # id -> {"nombre", "linea", "externo", "padre"}
    pila = []         # ids de los paquetes abiertos
    notas = {}        # id -> [(linea, visibilidad, clase)]
    dependencias = [] # (linea, de, a)
    en_nota = None
    for numero, cruda in enumerate(texto.splitlines(), 1):
        linea = cruda.strip()
        if en_nota is not None:
            if re.match(r"^end\s*note$", linea, re.I):
                en_nota = None
                continue
            if not linea:
                continue
            m = CLASE_EN_NOTA.match(linea)
            if not m:
                problemas.append(Problema(numero, "P10-NOTA", f"«{linea[:60]}» no es un nombre de clase", AVISO))
                continue
            if not m.group(1):
                problemas.append(Problema(numero, "P10-VISIBILIDAD", f"«{m.group(2)}» no indica visibilidad (+, # o -)", AVISO))
            notas.setdefault(en_nota, []).append((numero, m.group(1) or "+", m.group(2)))
            continue
        if not linea or linea.startswith("'") or linea.startswith("@"):
            continue
        m = PAQUETE.match(linea)
        if m:
            ident = m.group(2) or m.group(3) or _limpiar(m.group(1))
            externo = "externo" in (m.group(4) or "").lower()
            paquetes[ident] = {"nombre": m.group(1) or m.group(3), "linea": numero, "externo": externo,
                               "padre": pila[-1] if pila else None}
            if m.group(5) and not m.group(6):
                pila.append(ident)
            continue
        if linea == "}":
            if pila:
                pila.pop()
            continue
        m = NOTA_DE.match(linea)
        if m:
            en_nota = m.group(1)
            notas.setdefault(en_nota, [])
            notas[en_nota].append((numero, None, None))
            continue
        m = DEPENDENCIA.match(linea)
        if m:
            etiqueta = (m.group(3) or "").strip()
            if not ESTEREOTIPO_DEPENDENCIA.match(etiqueta):
                problemas.append(Problema(numero, "P10-ESTEREOTIPO", f"La dependencia de «{m.group(1)}» a «{m.group(2)}» "
                                                                     "debe llevar «import» o «access»", ERROR))
            dependencias.append((numero, m.group(1), m.group(2)))
            continue
        m = GENERALIZACION.match(linea)
        if m:
            dependencias.append((numero, None, None))
            for ident in (m.group(1), m.group(3)):
                if ident not in paquetes:
                    problemas.append(Problema(numero, "P10-DEFINIDO", f"El paquete «{ident}» no está definido", ERROR))
            continue
        m = FLECHA_SOLIDA.match(linea)
        if m:
            problemas.append(Problema(numero, "P10-ESTEREOTIPO", f"Entre «{m.group(1)}» y «{m.group(3)}» use una "
                                                                 "dependencia punteada ..> con «import» o «access»", ERROR))
            continue
        if not COMUNES.match(linea):
            problemas.append(Problema(numero, "SINTAXIS", f"Línea no reconocida: {linea[:60]}", AVISO))
    if en_nota is not None:
        problemas.append(Problema(len(texto.splitlines()), "ESTRUCTURA", "Una nota no tiene «end note»", ERROR))
    contenedores = {p["padre"] for p in paquetes.values() if p["padre"]}
    duenos = {}
    for ident, entradas in notas.items():
        primera = entradas[0][0]
        clases = [e for e in entradas if e[2]]
        if ident not in paquetes:
            problemas.append(Problema(primera, "P10-NOTA", f"La nota es de «{ident}», que no es un paquete definido", ERROR))
            continue
        if paquetes[ident]["externo"] and clases:
            problemas.append(Problema(primera, "P10-EXTERNO", f"«{paquetes[ident]['nombre']}» es un sistema externo y no "
                                                              "debe tener clases", ERROR))
        for numero, _, clase in clases:
            duenos.setdefault(clase, []).append((numero, ident))
    for ident, p in paquetes.items():
        if p["externo"] or ident in contenedores:
            continue
        if not [e for e in notas.get(ident, []) if e[2]]:
            problemas.append(Problema(p["linea"], "P10-NOTA", f"El paquete «{p['nombre']}» no tiene una nota con sus clases",
                                      ERROR))
    for clase, lugares in duenos.items():
        if len({i for _, i in lugares}) > 1:
            nombres = ", ".join(paquetes[i]["nombre"] for _, i in lugares)
            problemas.append(Problema(lugares[1][0], "P10-REPETIDA", f"La clase «{clase}» está en varios paquetes: {nombres}",
                                      ERROR))
    aristas = {}
    for numero, de, a in dependencias:
        if de is None:
            continue
        for ident in (de, a):
            if ident not in paquetes:
                problemas.append(Problema(numero, "P10-DEFINIDO", f"El paquete «{ident}» no está definido", ERROR))
        aristas.setdefault(de, set()).add(a)
    ruta = _ciclo_paquetes(aristas)
    if ruta:
        primera = min(n for n, de, a in dependencias if de in ruta and a in ruta)
        nombres = " → ".join(paquetes.get(i, {"nombre": i})["nombre"] for i in ruta)
        problemas.append(Problema(primera, "P10-CICLO", f"Las dependencias forman un ciclo: {nombres}", ERROR))
    internos = [i for i, p in paquetes.items() if not p["externo"] and i not in contenedores]
    for ident in internos:
        destinos = {a for a in aristas.get(ident, ()) if a in internos}
        if len(internos) >= 4 and len(destinos) > (len(internos) - 1) / 2:
            problemas.append(Problema(paquetes[ident]["linea"], "P10-ACOPLAMIENTO",
                                      f"«{paquetes[ident]['nombre']}» depende de {len(destinos)} de {len(internos) - 1} "
                                      "paquetes: considere reubicar sus clases", AVISO))
    return problemas


# Realización de casos de uso de diseño (práctica 8): firmas Java en camelCase.

def _norm_firma(texto):
    return re.sub(r"\s+", "", VISIBILIDAD.sub("", texto))


def _revisar_mensaje_texto_diseno(numero, origen, destino, es_respuesta, texto, participantes):
    """DD1: entre objetos el mensaje es una firma Java; con un actor y en las respuestas, prosa."""
    texto = ESTEREOTIPO_MENSAJE.sub("", texto).strip()
    if _pendiente(texto):
        return []
    tipos = (participantes[origen], participantes[destino])
    if "actor" in tipos:
        regla = "M6" if es_respuesta and tipos[1] == "actor" else "M2"
        citado = len(texto) > 2 and texto[0] == texto[-1] == '"'
        if not texto or "(" in texto or not (citado or texto[0].isupper()):
            return [Problema(numero, regla, f"El mensaje «{texto}» con un actor debe ser prosa corta con mayúscula, o un texto "
                                            "entre comillas, sin paréntesis, como «Confirmar préstamo»", ERROR)]
        return []
    if es_respuesta:
        if not texto or "(" in texto:
            return [Problema(numero, "M5", f"La respuesta «{texto}» debe ser prosa corta sin paréntesis, como «lista de "
                                           "préstamos» u «OK»", ERROR)]
        return []
    m = FIRMA.match(texto)
    if not m or not CAMEL.match(m.group(1)):
        return [Problema(numero, "DD1", f"El mensaje «{texto}» debe ser una firma Java en camelCase, como "
                                        "«registrarPrestamo(usuario, libros)»", ERROR)]
    return []


CLASE_DIS = re.compile(r'^class\s+"([^"]+)"\s+as\s+(\w+)\s*(?:<<\s*(\w+)\s*>>)?\s*(\{)?\s*$', re.I)
ATRIBUTO_DIS = re.compile(r"^([^:\]]+?)\s*(?::\s*(\S+))?\s*(?:\[([^\]]*)\])?$")


def _revisar_miembro_diseno(numero, texto):
    """DD2 y DD3: método o atributo de una clase de diseño, en Java."""
    if _pendiente(texto) or SEPARADOR.match(texto):
        return []
    texto = VISIBILIDAD.sub("", MODIFICADOR.sub("", texto)).strip()
    if not texto:
        return []
    if "(" in texto:
        m = FIRMA.match(texto)
        if not m or not CAMEL.match(m.group(1)):
            return [Problema(numero, "DD2", f"El método «{texto}» debe ser una firma Java con visibilidad, como "
                                            "«+ registrarPrestamo(usuario, libros)»", ERROR)]
        return []
    m = ATRIBUTO_DIS.match(texto)
    if not m or not CAMEL.match(m.group(1).strip()):
        return [Problema(numero, "DD3", f"El atributo «{texto}» debe escribirse «nombre : Tipo [min..max]» en camelCase, "
                                        "como «- titulo : String»", ERROR)]
    problemas = []
    if not m.group(2) or _pendiente(m.group(2)):
        if not m.group(2):
            problemas.append(Problema(numero, "DD3", f"El atributo «{m.group(1)}» no tiene tipo: «- {m.group(1)} : String» o "
                                                     "[PENDIENTE: tipo]", ERROR))
    elif not PASCAL.match(m.group(2)):
        problemas.append(Problema(numero, "DD3", f"El tipo «{m.group(2)}» de «{m.group(1)}» debe ser una clase de Java o del "
                                                 "dominio en forma Pascal", AVISO))
    if m.group(3) is not None and m.group(3).strip() and not MULTIPLICIDAD.match(m.group(3).strip()):
        problemas.append(Problema(numero, "DD6", f"Multiplicidad inválida en el atributo «{m.group(1)}»: «{m.group(3)}»", ERROR))
    elif m.group(3) and m.group(3).strip() == "*":
        problemas.append(Problema(numero, "DD6", f"Multiplicidad «*» en «{m.group(1)}»: escribe el rango, como «0..*»", AVISO))
    return problemas


def _clases_diseno(lineas):
    """DDC: clases `class "Nombre" as Id <<estereotipo>>` con métodos y atributos Java."""
    problemas, clases, relaciones, miembros = [], {}, [], {}
    actual = None
    for numero, linea in lineas:
        if actual:
            if linea.startswith("}"):
                actual = None
            else:
                miembros[actual].append((numero, linea))
            continue
        m = CLASE_DIS.match(linea)
        if m:
            nombre, ident, estereotipo, abre = m.group(1), m.group(2), m.group(3), m.group(4)
            if not estereotipo:
                problemas.append(Problema(numero, "P7-ESTEREOTIPO", f"La clase «{nombre}» no tiene estereotipo: usa boundary, "
                                                                    "control o entity", ERROR))
            clases[ident] = (nombre, numero)
            miembros.setdefault(ident, [])
            if abre:
                actual = ident
            continue
        m = RELACION.match(linea)
        if m:
            relaciones.append((numero, linea, m))
        elif not COMUNES.match(linea):
            problemas.append(Problema(numero, "SINTAXIS", f"Línea no reconocida: {linea[:60]}", AVISO))
    con_relacion = set()
    for numero, linea, m in relaciones:
        problemas += _revisar_relacion(numero, linea, m, clases)
        con_relacion |= {_limpiar(m.group(1)), _limpiar(m.group(5))}
    for ident, lista in miembros.items():
        for numero, cruda in lista:
            problemas += _revisar_miembro_diseno(numero, cruda)
    for ident, (nombre, numero) in clases.items():
        if ident not in con_relacion:
            problemas.append(Problema(numero, "P6-AISLADA", f"La clase «{nombre}» no participa en ninguna relación", AVISO))
    return problemas


def llamadas_recibidas(texto):
    """DDS: [(clase, firma)] con las llamadas que recibe cada clase, sin repetir."""
    participantes, visibles, recibidas = {}, {}, []
    for _, linea in _lineas(texto):
        creacion = re.match(r"^create\s+(.+)$", linea, re.I)
        if creacion:
            m = PARTICIPANTE.match(creacion.group(1))
            if m:
                _revisar_participante(1, m, participantes)
            continue
        m = PARTICIPANTE.match(linea)
        if m:
            _revisar_participante(1, m, participantes)
            ident = _limpiar(m.group(3) or m.group(4) or m.group(2))
            visibles[ident] = _limpiar(m.group(2) or m.group(5) or m.group(4)).split(":")[-1].strip()
            continue
        m = MENSAJE.match(linea)
        if not m:
            continue
        origen, destino, es_respuesta = _sentido(m)
        if origen not in participantes or destino not in participantes:
            continue
        if es_respuesta or origen == destino or "actor" in (participantes[origen], participantes[destino]):
            continue
        if participantes[destino] == "externo":
            continue  # el sistema externo no es una clase del DDC
        texto_m = ESTEREOTIPO_MENSAJE.sub("", (m.group(4) or "")).strip()
        if texto_m and not _pendiente(texto_m):
            recibidas.append((visibles.get(destino, destino), _norm_firma(texto_m), texto_m))
    return list(dict.fromkeys(recibidas))


def coherencia_diseno(ds, dc):
    """DD4 y DD5 entre un DDS y un DDC."""
    problemas, metodos, actual = [], {}, None
    for numero, linea in _lineas(dc):
        m = CLASE_DIS.match(linea)
        if m:
            actual = m.group(1)
            metodos.setdefault(actual, [])
            continue
        if actual:
            if linea.startswith("}"):
                actual = None
            elif "(" in linea:
                firma = _norm_firma(linea)
                coincidencia = FIRMA.match(firma)
                if coincidencia and CAMEL.match(coincidencia.group(1)):
                    metodos[actual].append((numero, firma))
    for clase, firma, texto in llamadas_recibidas(ds):
        if clase not in metodos:
            problemas.append(Problema(1, "DD4", f"«{clase}» recibe «{texto}» y no tiene clase en el DDC", ERROR))
        elif firma not in {f for _, f in metodos[clase]}:
            problemas.append(Problema(1, "DD4", f"«{clase}» recibe «{texto}» y no lo declara como método", ERROR))
    recibidas = llamadas_recibidas(ds)
    for clase, lista in metodos.items():
        for numero, firma in lista:
            if not any(c == clase and f == firma for c, f, _ in recibidas):
                problemas.append(Problema(numero, "DD5", f"El método «{firma}» de «{clase}» no recibe llamadas en las "
                                                         "secuencias de diseño", AVISO))
    return problemas


def entidades_diseno(texto):
    """[(nombre, línea)] de las líneas de vida `entity` declaradas en un DDS."""
    entidades = []
    for numero, linea in _lineas(texto):
        m = PARTICIPANTE.match(linea)
        if m and m.group(1).lower() == "entity":
            visible = m.group(2) or m.group(5) or m.group(4)
            entidades.append((_limpiar(visible.split(":")[-1].strip()), numero))
    return entidades


def cobertura_entidades_diseno(ds, dc):
    """DD7: cada entidad del DDS se declara como clase `<<entity>>` en el DDC."""
    declaradas = set()
    for _, linea in _lineas(dc):
        m = CLASE_DIS.match(linea)
        if m and (m.group(3) or "").lower() == "entity":
            declaradas.add(m.group(1))
    return [Problema(linea, "DD7", f"La entidad «{nombre}» del DDS no tiene clase <<entity>> en el DDC", ERROR)
            for nombre, linea in entidades_diseno(ds) if nombre not in declaradas]


def _despliegue(texto):
    """Reglas D de la práctica 11 sobre un diagrama de despliegue."""
    problemas = []
    nodos_declarados = {}
    nodos_abiertos = []
    componentes_abiertos = []
    declarados = set()
    for numero, cruda in enumerate(texto.splitlines(), 1):
        linea = cruda.strip()
        if not linea or linea.startswith("'") or linea.startswith("@"):
            continue
        m = NODO_DD.match(linea)
        if m:
            ident = m.group(2) or m.group(3) or _limpiar(m.group(1))
            estereotipo = (m.group(4) or "").strip().lower()
            if estereotipo not in ("processor", "device", "node"):
                problemas.append(Problema(numero, "D2", f"El nodo «{ident}» no dice si es procesador, dispositivo o nodo",
                                          ERROR))
            nodos_declarados[ident] = numero
            declarados.add(ident)
            if m.group(5):
                nodos_abiertos.append(ident)
            continue
        if linea == "}":
            if componentes_abiertos:
                componentes_abiertos.pop()
            elif nodos_abiertos:
                nodos_abiertos.pop()
            continue
        m = CONTENIDO_DD.match(linea) or CLASE_COMPONENTE_DD.match(linea)
        if m:
            ident = m.group(2) or m.group(3) or _limpiar(m.group(1))
            if not nodos_abiertos:
                problemas.append(Problema(numero, "D6", f"El elemento «{ident}» no está dentro de un nodo", ERROR))
            declarados.add(ident)
            if m.re is CONTENIDO_DD and m.group(5):
                componentes_abiertos.append(ident)
            continue
        m = PORTO_DD.match(linea)
        if m:
            ident = m.group(2) or m.group(3) or _limpiar(m.group(1))
            if not componentes_abiertos:
                problemas.append(Problema(numero, "D6", f"El puerto «{ident}» no está dentro de un componente", ERROR))
            declarados.add(ident)
            continue
        m = ENLACE_DD.match(linea)
        if m:
            for ident in (m.group(1), m.group(2)):
                if ident not in declarados:
                    problemas.append(Problema(numero, "D1", f"«{ident}» no está declarado", ERROR))
            continue
        m = CONECTOR_DD.match(linea)
        if m:
            de, a, protocolo = m.group(1), m.group(2), (m.group(3) or "").strip()
            for ident in (de, a):
                if ident not in nodos_declarados:
                    problemas.append(Problema(numero, "D1", f"«{ident}» no es un nodo declarado", ERROR))
            if not protocolo:
                problemas.append(Problema(numero, "D5", f"El conector entre «{de}» y «{a}» no lleva protocolo", ERROR))
            continue
        if not COMUNES.match(linea):
            problemas.append(Problema(numero, "SINTAXIS", f"Línea no reconocida: {linea[:60]}", AVISO))
    if not nodos_declarados:
        problemas.append(Problema(1, "D1", "El diagrama no tiene nodos", ERROR))
    return problemas


def analizar(texto, tipo=None):
    """Devuelve los problemas del texto, ordenados por línea."""
    problemas, lineas = _estructura(texto)
    tipo = tipo or detectar(texto)
    if tipo == PAQUETES:
        return sorted(problemas + _paquetes(texto), key=lambda p: p.linea)
    if tipo == DESPLIEGUE:
        return sorted(problemas + _despliegue(texto), key=lambda p: p.linea)
    revisar = {SECUENCIA: _secuencia, CLASES: _clases, ESTADOS: _estados,
               DISENO_SEC: lambda ls: _secuencia(ls, _revisar_mensaje_texto_diseno, True), DISENO_CLASES: _clases_diseno}[tipo]
    return sorted(problemas + revisar(lineas), key=lambda p: p.linea)
