"""Módulo `gramaticas.py`: Modelo y simplificación de Gramáticas Independientes del Contexto (GIC).

Implementa exclusivamente los temas previos a Formas Normales (Práctica 5, alcance ajustado):
- Representación formal G = (V, Σ, P, S) compatible con archivos `.jff` de JFLAP 7.1 (`<type>grammar</type>`).
- Verificación de tipo de gramática (`verificar_tipo_gic`, equivalente a *Test for Grammar Type*):
  comprueba si toda producción tiene exactamente una variable en el lado izquierdo (Tipo 2 / GIC)
  y distingue si es o no regular (lineal derecha/izquierda).
- Simplificación paso a paso en el orden de JFLAP (*Transform Grammar* hasta antes de Forma Normal):
  1. Eliminación de producciones λ (`eliminar_producciones_lambda`).
  2. Eliminación de producciones unitarias (`eliminar_producciones_unitarias`).
  3. Eliminación de símbolos inútiles (`eliminar_simbolos_inutiles`): primero variables no
     generadoras y después símbolos inalcanzables desde S.
- Verificación de pertenencia por fuerza bruta (`analizar_fuerza_bruta` y
  `verificar_equivalencia_cadenas`, análogo a *Multiple Brute Force Parse*) entregando una
  derivación izquierda testigo cuando la cadena pertenece al lenguaje.

NOTA: Se omiten deliberadamente la Forma Normal de Chomsky, el algoritmo CYK, la Forma Normal
de Greibach y la Forma de Backus-Naur conforme al avance actual del curso.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from itertools import product
from pathlib import Path
import xml.etree.ElementTree as ET


@dataclass(frozen=True)
class Produccion:
    """Representa una regla de producción izquierda -> derecha ('' indica λ)."""

    izquierda: str
    derecha: str  # "" representa la palabra vacía λ

    def texto(self) -> str:
        der = "λ" if self.derecha == "" else self.derecha
        return f"{self.izquierda} -> {der}"


@dataclass
class GramaticaIC:
    """Gramática formal G = (V, Σ, P, S) con variables de un carácter (convención JFLAP 7.1)."""

    variables: list[str]
    terminales: list[str]
    inicial: str
    producciones: list[Produccion]

    def __post_init__(self) -> None:
        self.variables = list(dict.fromkeys(self.variables))
        self.terminales = list(dict.fromkeys(self.terminales))
        unicas: list[Produccion] = []
        vistas: set[Produccion] = set()
        for p in self.producciones:
            if p not in vistas:
                vistas.add(p)
                unicas.append(p)
        self.producciones = unicas

    def producciones_de(self, variable: str) -> list[str]:
        """Devuelve la lista de lados derechos de las producciones de `variable`."""
        return [p.derecha for p in self.producciones if p.izquierda == variable]

    def formatear_reglas(self) -> list[str]:
        """Devuelve líneas legibles agrupadas por variable (ej. `S -> A | D`)."""
        lineas: list[str] = []
        for v in self.variables:
            ders = self.producciones_de(v)
            if ders:
                rhs = " | ".join("λ" if d == "" else d for d in ders)
                lineas.append(f"{v} -> {rhs}")
        return lineas


@dataclass(frozen=True)
class ResultadoTipoGramatica:
    """Resultado de verificar si la gramática es Independiente del Contexto (Tipo 2)."""

    es_gic: bool
    es_regular: bool
    tipo_descripcion: str
    observaciones: list[str]


@dataclass
class EtapaEliminacionLambda:
    """Detalle de la Etapa 1: Eliminación de producciones λ."""

    anulables: list[str]
    rondas_anulables: list[list[str]]
    producciones_lambda_eliminadas: list[Produccion]
    genera_lambda_original: bool
    gramatica_resultante: GramaticaIC


@dataclass
class EtapaEliminacionUnitarias:
    """Detalle de la Etapa 2: Eliminación de producciones unitarias."""

    pares_unitarios: dict[str, list[str]]
    producciones_unitarias_eliminadas: list[Produccion]
    producciones_heredadas: list[Produccion]
    gramatica_resultante: GramaticaIC


@dataclass
class EtapaEliminacionInutiles:
    """Detalle de la Etapa 3: Eliminación de símbolos inútiles (no generadores e inalcanzables)."""

    variables_generadoras: list[str]
    variables_no_generadoras_eliminadas: list[str]
    gramatica_solo_generadoras: GramaticaIC
    simbolos_alcanzables: list[str]
    variables_inalcanzables_eliminadas: list[str]
    gramatica_resultante: GramaticaIC


@dataclass
class ResultadoSimplificacionGIC:
    """Resumen completo de las tres etapas de simplificación previas a Forma Normal."""

    original: GramaticaIC
    etapa_lambda: EtapaEliminacionLambda
    etapa_unitarias: EtapaEliminacionUnitarias
    etapa_inutiles: EtapaEliminacionInutiles
    simplificada: GramaticaIC


@dataclass(frozen=True)
class ResultadoAnalisisCadena:
    """Resultado de analizar una cadena mediante derivación por fuerza bruta."""

    cadena: str
    aceptada: bool
    derivacion: list[str]


# =============================================================================
# 1. SERIALIZACIÓN .JFF COMPATIBLE CON JFLAP 7.1 (<type>grammar</type>)
# =============================================================================

def exportar_gramatica_jff_texto(gramatica: GramaticaIC) -> str:
    """Serializa la gramática al formato XML `.jff` nativo de JFLAP 7.1."""
    estructura = ET.Element("structure")
    ET.SubElement(estructura, "type").text = "grammar"

    # En JFLAP 7.1 la variable de la primera producción define el símbolo inicial S.
    ordenadas = sorted(
        gramatica.producciones,
        key=lambda p: (0 if p.izquierda == gramatica.inicial else 1, gramatica.variables.index(p.izquierda) if p.izquierda in gramatica.variables else 999),
    )
    for prod in ordenadas:
        p_el = ET.SubElement(estructura, "production")
        ET.SubElement(p_el, "left").text = prod.izquierda
        r_el = ET.SubElement(p_el, "right")
        if prod.derecha != "":
            r_el.text = prod.derecha

    ET.indent(estructura, space="  ")
    cuerpo = ET.tostring(estructura, encoding="unicode")
    return '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<!--Created with JFLAP 7.1 compatible format.-->\n' + cuerpo + "\n"


def importar_gramatica_jff_texto(contenido: str) -> GramaticaIC:
    """Importa una gramática desde el texto XML de un archivo `.jff` de JFLAP 7.1."""
    raiz = ET.fromstring(contenido.strip())
    tipo_el = raiz.find("type")
    if tipo_el is None or (tipo_el.text or "").strip().lower() != "grammar":
        raise ValueError("El archivo .jff no corresponde a una gramática (<type>grammar</type>).")

    producciones: list[Produccion] = []
    variables: list[str] = []
    terminales: list[str] = []

    for p_el in raiz.findall("production"):
        l_el = p_el.find("left")
        r_el = p_el.find("right")
        izq = (l_el.text or "").strip() if l_el is not None else ""
        der = (r_el.text or "").strip() if r_el is not None else ""
        if der in ("λ", "ε", "lambda", "epsilon"):
            der = ""
        if izq:
            producciones.append(Produccion(izq, der))
            for ch in izq:
                if ch.isupper() and ch not in variables:
                    variables.append(ch)
            for ch in der:
                if ch.isupper():
                    if ch not in variables:
                        variables.append(ch)
                elif ch not in terminales:
                    terminales.append(ch)

    inicial = producciones[0].izquierda if producciones else (variables[0] if variables else "S")
    return GramaticaIC(
        variables=variables,
        terminales=terminales,
        inicial=inicial,
        producciones=producciones,
    )


def guardar_gramatica_jff(gramatica: GramaticaIC, ruta: str | Path) -> Path:
    """Guarda una gramática en formato `.jff` de JFLAP 7.1."""
    destino = Path(ruta)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(exportar_gramatica_jff_texto(gramatica), encoding="utf-8")
    return destino


def cargar_gramatica_jff(ruta: str | Path) -> GramaticaIC:
    """Carga una gramática desde un archivo `.jff` de JFLAP 7.1."""
    return importar_gramatica_jff_texto(Path(ruta).read_text(encoding="utf-8"))


# =============================================================================
# 2. VERIFICACIÓN DE TIPO DE GRAMÁTICA (EQUIVALENTE A TEST FOR GRAMMAR TYPE)
# =============================================================================

def verificar_tipo_gic(gramatica: GramaticaIC) -> ResultadoTipoGramatica:
    """Comprueba si la gramática es Independiente del Contexto (Tipo 2) y si es regular."""
    vars_set = set(gramatica.variables)
    obs: list[str] = []

    es_gic = True
    for p in gramatica.producciones:
        if len(p.izquierda) != 1 or p.izquierda not in vars_set:
            es_gic = False
            obs.append(f"La producción '{p.texto()}' no tiene una única variable en el lado izquierdo.")

    if not es_gic:
        return ResultadoTipoGramatica(
            es_gic=False,
            es_regular=False,
            tipo_descripcion="No es una Gramática Independiente del Contexto (Tipo 0 o Tipo 1).",
            observaciones=obs,
        )

    es_lin_der = True
    es_lin_izq = True
    for p in gramatica.producciones:
        der = p.derecha
        pos_vars = [i for i, ch in enumerate(der) if ch in vars_set]
        if len(pos_vars) > 1:
            es_lin_der = False
            es_lin_izq = False
        elif len(pos_vars) == 1:
            if pos_vars[0] != len(der) - 1:
                es_lin_der = False
            if pos_vars[0] != 0:
                es_lin_izq = False

    es_reg = es_lin_der or es_lin_izq
    if es_reg:
        desc = "Gramática Independiente del Contexto (y en particular Regular / Lineal)."
        obs.append("Todas las producciones satisfacen una forma lineal (derecha o izquierda).")
    else:
        desc = "Gramática Independiente del Contexto (Tipo 2, no regular)."
        obs.append(
            "Toda producción tiene la forma A -> α con A ∈ V y α ∈ (V ∪ Σ)*, y existen reglas no lineales."
        )

    return ResultadoTipoGramatica(
        es_gic=True,
        es_regular=es_reg,
        tipo_descripcion=desc,
        observaciones=obs,
    )


# =============================================================================
# 3. SIMPLIFICACIÓN PASO A PASO (ELIMINACIÓN DE λ, UNITARIAS E INÚTILES)
# =============================================================================

def eliminar_producciones_lambda(gramatica: GramaticaIC) -> EtapaEliminacionLambda:
    """Etapa 1: Elimina todas las producciones λ preservando L(G) \\ {λ}."""
    anulables: set[str] = set()
    rondas: list[list[str]] = []

    # Ronda 0: variables con A -> λ directa
    r0 = sorted(
        {p.izquierda for p in gramatica.producciones if p.derecha == ""},
        key=lambda x: gramatica.variables.index(x) if x in gramatica.variables else 999,
    )
    anulables.update(r0)
    rondas.append(list(r0))

    # Punto fijo: A -> X1 X2 ... Xk con todos los Xi anulables
    cambio = True
    while cambio:
        cambio = False
        nuevos: set[str] = set()
        for p in gramatica.producciones:
            if p.izquierda not in anulables and p.derecha != "" and all(ch in anulables for ch in p.derecha):
                nuevos.add(p.izquierda)
        if nuevos:
            anulables.update(nuevos)
            rondas.append(
                sorted(
                    anulables,
                    key=lambda x: gramatica.variables.index(x) if x in gramatica.variables else 999,
                )
            )
            cambio = True

    anulables_ord = sorted(
        anulables,
        key=lambda x: gramatica.variables.index(x) if x in gramatica.variables else 999,
    )
    lambda_elim = [p for p in gramatica.producciones if p.derecha == ""]

    nuevas_prods: list[Produccion] = []
    for p in gramatica.producciones:
        if p.derecha == "":
            continue
        pos_anul = [i for i, ch in enumerate(p.derecha) if ch in anulables]
        for mascara in product([True, False], repeat=len(pos_anul)):
            omitir = {pos_anul[k] for k, mantener in enumerate(mascara) if not mantener}
            candidato = "".join(ch for i, ch in enumerate(p.derecha) if i not in omitir)
            if candidato != "":
                nuevas_prods.append(Produccion(p.izquierda, candidato))

    g1 = GramaticaIC(
        variables=list(gramatica.variables),
        terminales=list(gramatica.terminales),
        inicial=gramatica.inicial,
        producciones=nuevas_prods,
    )
    return EtapaEliminacionLambda(
        anulables=anulables_ord,
        rondas_anulables=rondas,
        producciones_lambda_eliminadas=lambda_elim,
        genera_lambda_original=(gramatica.inicial in anulables),
        gramatica_resultante=g1,
    )


def eliminar_producciones_unitarias(gramatica: GramaticaIC) -> EtapaEliminacionUnitarias:
    """Etapa 2: Elimina todas las producciones unitarias A -> B (B ∈ V)."""
    vars_set = set(gramatica.variables)
    unitarias_orig = [p for p in gramatica.producciones if len(p.derecha) == 1 and p.derecha in vars_set]
    no_unitarias = [p for p in gramatica.producciones if not (len(p.derecha) == 1 and p.derecha in vars_set)]

    pares: dict[str, list[str]] = {}
    for v in gramatica.variables:
        alc: list[str] = [v]
        cola: deque[str] = deque([v])
        while cola:
            actual = cola.popleft()
            for p in unitarias_orig:
                if p.izquierda == actual and p.derecha not in alc:
                    alc.append(p.derecha)
                    cola.append(p.derecha)
        pares[v] = alc

    nuevas_prods: list[Produccion] = []
    heredadas: list[Produccion] = []
    set_orig = set(gramatica.producciones)

    for v in gramatica.variables:
        for destino in pares[v]:
            for p in no_unitarias:
                if p.izquierda == destino:
                    nueva = Produccion(v, p.derecha)
                    if nueva not in nuevas_prods:
                        nuevas_prods.append(nueva)
                        if nueva not in set_orig:
                            heredadas.append(nueva)

    g2 = GramaticaIC(
        variables=list(gramatica.variables),
        terminales=list(gramatica.terminales),
        inicial=gramatica.inicial,
        producciones=nuevas_prods,
    )
    return EtapaEliminacionUnitarias(
        pares_unitarios=pares,
        producciones_unitarias_eliminadas=unitarias_orig,
        producciones_heredadas=heredadas,
        gramatica_resultante=g2,
    )


def eliminar_simbolos_inutiles(gramatica: GramaticaIC) -> EtapaEliminacionInutiles:
    """Etapa 3: Elimina primero símbolos no generadores y después símbolos inalcanzables."""
    vars_set = set(gramatica.variables)
    terms_set = set(gramatica.terminales)

    # Paso 3a: Variables generadoras (derivan alguna cadena en Σ*)
    generadoras: set[str] = set()
    cambio = True
    while cambio:
        cambio = False
        for p in gramatica.producciones:
            if p.izquierda not in generadoras and all(
                (ch in terms_set) or (ch in generadoras) for ch in p.derecha
            ):
                generadoras.add(p.izquierda)
                cambio = True

    gen_ord = [v for v in gramatica.variables if v in generadoras]
    no_gen = [v for v in gramatica.variables if v not in generadoras]
    prods_gen = [
        p
        for p in gramatica.producciones
        if p.izquierda in generadoras and all((ch not in vars_set) or (ch in generadoras) for ch in p.derecha)
    ]
    g_gen = GramaticaIC(
        variables=gen_ord,
        terminales=[t for t in gramatica.terminales if any(t in p.derecha for p in prods_gen)],
        inicial=gramatica.inicial,
        producciones=prods_gen,
    )

    # Paso 3b: Símbolos alcanzables desde S
    alcanzables: set[str] = {gramatica.inicial} if gramatica.inicial in generadoras else set()
    cola: deque[str] = deque(alcanzables)
    while cola:
        actual = cola.popleft()
        for p in prods_gen:
            if p.izquierda == actual:
                for ch in p.derecha:
                    if ch not in alcanzables:
                        alcanzables.add(ch)
                        if ch in generadoras:
                            cola.append(ch)

    vars_final = [v for v in gen_ord if v in alcanzables]
    inalcanzables = [v for v in gen_ord if v not in alcanzables]
    terms_final = [t for t in gramatica.terminales if t in alcanzables]
    prods_final = [
        p
        for p in prods_gen
        if p.izquierda in alcanzables and all(ch in alcanzables for ch in p.derecha)
    ]
    alc_ord = vars_final + terms_final

    g_final = GramaticaIC(
        variables=vars_final,
        terminales=terms_final,
        inicial=gramatica.inicial,
        producciones=prods_final,
    )
    return EtapaEliminacionInutiles(
        variables_generadoras=gen_ord,
        variables_no_generadoras_eliminadas=no_gen,
        gramatica_solo_generadoras=g_gen,
        simbolos_alcanzables=alc_ord,
        variables_inalcanzables_eliminadas=inalcanzables,
        gramatica_resultante=g_final,
    )


def simplificar_gramatica(gramatica: GramaticaIC) -> ResultadoSimplificacionGIC:
    """Aplica secuencialmente: (1) eliminación λ, (2) unitarias, (3) símbolos inútiles."""
    e1 = eliminar_producciones_lambda(gramatica)
    e2 = eliminar_producciones_unitarias(e1.gramatica_resultante)
    e3 = eliminar_simbolos_inutiles(e2.gramatica_resultante)
    return ResultadoSimplificacionGIC(
        original=gramatica,
        etapa_lambda=e1,
        etapa_unitarias=e2,
        etapa_inutiles=e3,
        simplificada=e3.gramatica_resultante,
    )


# =============================================================================
# 4. ANÁLISIS POR FUERZA BRUTA (ANÁLOGO A MULTIPLE BRUTE FORCE PARSE DE JFLAP)
# =============================================================================

def analizar_fuerza_bruta(
    gramatica: GramaticaIC,
    cadena: str,
    max_estados: int = 20000,
) -> ResultadoAnalisisCadena:
    """Determina si `cadena` ∈ L(G) mediante derivación izquierda por anchura (BFS) con poda."""
    vars_set = set(gramatica.variables)
    terms_set = set(gramatica.terminales)
    if any(ch not in terms_set for ch in cadena):
        return ResultadoAnalisisCadena(cadena=cadena, aceptada=False, derivacion=[])

    n_obj = len(cadena)
    # Límite holgado de longitud de forma sentencial (cubre variables anulables intermedias)
    max_len_forma = max(n_obj + len(gramatica.variables) + 2, 6)

    inicio = gramatica.inicial
    cola: deque[tuple[str, list[str]]] = deque([(inicio, [inicio])])
    visitados: set[str] = {inicio}
    explorados = 0

    while cola and explorados < max_estados:
        forma, ruta = cola.popleft()
        explorados += 1

        if forma == cadena:
            return ResultadoAnalisisCadena(cadena=cadena, aceptada=True, derivacion=ruta)

        # Encontrar la primera variable de izquierda a derecha (derivación izquierda)
        pos_var = -1
        for i, ch in enumerate(forma):
            if ch in vars_set:
                pos_var = i
                break

        if pos_var == -1:
            continue

        # Poda de prefijo terminal: el prefijo antes de la primera variable ya es definitivo
        prefijo = forma[:pos_var]
        if not cadena.startswith(prefijo):
            continue

        # Poda de sufijo terminal: si no hay variables después del último terminal
        pos_ult_var = max(i for i, ch in enumerate(forma) if ch in vars_set)
        sufijo = forma[pos_ult_var + 1 :]
        if sufijo and not cadena.endswith(sufijo):
            continue

        var = forma[pos_var]
        for rhs in gramatica.producciones_de(var):
            nueva = forma[:pos_var] + rhs + forma[pos_var + 1 :]
            if len(nueva) > max_len_forma:
                continue
            num_terms = sum(1 for ch in nueva if ch not in vars_set)
            if num_terms > n_obj:
                continue
            if nueva not in visitados:
                visitados.add(nueva)
                cola.append((nueva, ruta + [nueva]))

    return ResultadoAnalisisCadena(cadena=cadena, aceptada=False, derivacion=[])


def gramatica_propia_practica5() -> GramaticaIC:
    """Gramática propia de la Práctica 5 con producciones λ, unitarias y símbolos inútiles.

    Lenguaje generado: L(G) = { a^n b^n | n >= 1 } U { a^n b^{n+1} | n >= 1 } (no regular).
    Incluye:
    - Producción λ: C -> λ (vuelve anulables a C y B).
    - Producciones unitarias: S -> A, S -> D, B -> C.
    - Símbolos inútiles: D (no generador: D -> aD) y U (inalcanzable desde S: U -> aU | b).
    """
    return GramaticaIC(
        variables=["S", "A", "B", "C", "D", "U"],
        terminales=["a", "b"],
        inicial="S",
        producciones=[
            Produccion("S", "A"),
            Produccion("S", "D"),
            Produccion("A", "aAb"),
            Produccion("A", "aBb"),
            Produccion("B", "C"),
            Produccion("C", "b"),
            Produccion("C", ""),
            Produccion("D", "aD"),
            Produccion("U", "aU"),
            Produccion("U", "b"),
        ],
    )


CADENAS_PRUEBA_GRAMATICA_PROPIA: dict[str, list[str]] = {
    "pertenecen": ["ab", "abb", "aabb", "aabbb", "aaabbb"],
    "no_pertenecen": ["", "a", "b", "ba", "aab"],
}
