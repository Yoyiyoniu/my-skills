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

PERMITIDOS = {
    "actor": {"boundary"},
    "boundary": {"actor", "control", "boundary"},
    "control": {"boundary", "control", "entity"},
    "entity": {"control", "entity", "externo"},
    "externo": {"entity"},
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
RESPUESTA = re.compile(rf"^[a-záéíóúñü][{_LETRA}0-9]*(\s*=\s*[a-záéíóúñü][{_LETRA}0-9]*)?$")
ESTEREOTIPO_MENSAJE = re.compile(r"^<<\s*(create|destroy)\s*>>\s*", re.I)
SEPARADOR = re.compile(r"^(--|\.\.|==|__)")
MODIFICADOR = re.compile(r"\{(static|abstract|classifier|field|method)\}\s*", re.I)
VISIBILIDAD = re.compile(r"^[+\-#~]\s*")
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
    """Produce (número, línea) sin vacías, comentarios ni el contenido de notas."""
    en_nota = False
    for numero, cruda in enumerate(texto.splitlines(), 1):
        linea = cruda.strip()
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
    if tipo in ("database", "collections", "queue"):
        problemas.append(Problema(numero, "P7-ENTIDAD", f"«{visible}» usa {tipo}: declara una entidad con entity", ERROR))
        tipo = "entity"
    elif tipo == "participant":
        problemas.append(Problema(numero, "P7-ESTEREOTIPO",
                                  f"«{visible}» no tiene estereotipo: usa actor, boundary, control o entity", ERROR))
        tipo = "desconocido"
    if tipo == "boundary" and not re.match(r"^GUI[^\s]+$", clase):
        problemas.append(Problema(numero, "P7-LIMITE", f"El límite «{clase}» debe llamarse GUI<Nombre>", ERROR))
    if tipo == "control" and not re.match(r"^Control[^\s]+$", clase):
        problemas.append(Problema(numero, "P7-CONTROL", f"El control «{clase}» debe llamarse Control<Nombre>", ERROR))
    if not participantes and tipo != "actor":
        problemas.append(Problema(numero, "P7-ORDEN", f"«{visible}» va primero: el actor que inicia debe ir a la izquierda",
                                  ERROR))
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
        if not texto or not texto[0].isupper() or "(" in texto:
            return [Problema(numero, regla, f"El mensaje «{texto}» con un actor debe ser prosa corta con mayúscula y sin "
                                            "paréntesis, como «Crear horario»", ERROR)]
        return []
    if es_respuesta:
        if not RESPUESTA.match(texto):
            return [Problema(numero, "M5", f"La respuesta «{texto}» debe ser un nombre en forma Camel, como «datosDelUsuario», "
                                           "o «destino = nombre»", ERROR)]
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


def _revisar_escritura(numero, m, participantes, pila, primero):
    origen, destino, es_respuesta = _sentido(m)
    if origen not in participantes or destino not in participantes:
        return []
    problemas = []
    if primero and participantes[origen] != "actor":
        problemas.append(Problema(numero, "M1", f"El primer mensaje sale de «{origen}»: debe enviarlo el actor que inicia", ERROR))
    problemas += _revisar_mensaje_texto(numero, origen, destino, es_respuesta, (m.group(4) or "").strip(), participantes)
    if es_respuesta:
        problemas += _revisar_respuesta(numero, origen, destino, pila)
    elif origen != destino:
        pila.append((origen, destino))
    return problemas


def _secuencia(lineas):
    problemas, participantes, bloques, pila = [], {}, [], []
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
            problemas += _revisar_participante(numero, m, participantes)
        elif BLOQUE.match(linea):
            if not linea.lower().startswith("ref"):
                bloques.append((numero, linea.split()[0]))
        elif re.match(r"^else\b", linea, re.I):
            if not bloques:
                problemas.append(Problema(numero, "ESTRUCTURA", "else fuera de un bloque", ERROR))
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
                problemas += _revisar_escritura(numero, m, participantes, pila, primero)
                primero = False
            else:
                problemas.append(Problema(numero, "SINTAXIS", f"Línea no reconocida: {linea[:60]}", AVISO))
    problemas += [Problema(n, "ESTRUCTURA", f"El bloque {b} no tiene end", ERROR) for n, b in bloques]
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


def analizar(texto, tipo=None):
    """Devuelve los problemas del texto, ordenados por línea."""
    problemas, lineas = _estructura(texto)
    revisar = {SECUENCIA: _secuencia, CLASES: _clases, ESTADOS: _estados}[tipo or detectar(texto)]
    return sorted(problemas + revisar(lineas), key=lambda p: p.linea)
