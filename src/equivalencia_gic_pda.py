"""Módulo `equivalencia_gic_pda.py`: Núcleo puro de equivalencia entre GIC y ADP (Práctica 7).

Implementa de forma completamente independiente de la interfaz gráfica (sin Flet ni
bibliotecas externas de grafos):
- Validación y parseo de Gramáticas Independientes del Contexto (GIC) con una sola
  variable en el lado izquierdo de cada producción (formato estándar `A -> α | β` y
  notación Backus–Naur `<A> ::= "a" <B> | "c"`).
- Analizador general de GIC basado en el algoritmo de Earley (maneja producciones λ,
  ciclos unitarios, recursión izquierda y ambigüedad sin ciclarse) con reconstrucción
  verificada de la derivación izquierda mínima y soporte de estado INCONCLUSO por límite.
- Conversión **GIC → ADP** (`convertir_gic_a_pda`) con modos:
  * `estandar`: 4 bloques separados y coloreados (transición inicial, una transición λ
    por producción, transiciones de lectura de terminales y transición de salida) tanto
    para aceptación por pila vacía como por estado final.
  * `un_estado`: autómata clásico de un estado por pila vacía con Z0 = S.
  * `greibach`: construcción directa para gramáticas en Forma Normal de Greibach.
- Conversión inversa **ADP → GIC** (`convertir_pda_a_gic`, Puntaje adicional):
  * Normaliza explícitamente el criterio de aceptación (si el ADP entra por estado final,
    lo transforma primero a aceptación equivalente por pila vacía N(M_pv) = L(M)) y
    asegura que cada transición retire exactamente un símbolo de la cima.
  * Construye las producciones con variables `[p, X, q]` (Teorema 6.14 de Hopcroft,
    Motwani y Ullman) numeradas y coloreadas por transición.
  * Simplifica la gramática eliminando variables no generadoras e inalcanzables sin
    alterar el lenguaje (preservando λ si λ ∈ L(G)) y genera un mapeo limpio a variables
    de un carácter compatible con JFLAP 7.1.
- Normalización de un ADP para *Convert to Grammar* de JFLAP 7.1 (`normalizar_pda_para_jflap`):
  fondo de pila nuevo Z, único estado final `qf` al retirar Z, y cada transición retirando
  un símbolo y apilando 0 o 2 símbolos, distinguiendo transiciones originales y auxiliares.
- Comparación sistemática GIC vs. ADP y generación de reportes distinguiendo
  `ACEPTADA`, `RECHAZADA` e `INCONCLUSO`.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from itertools import product
import re

try:
    from gramaticas import GramaticaIC, Produccion, verificar_tipo_gic
    from pda import (
        ALIASES_LAMBDA,
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        SIMBOLO_LAMBDA,
        AutomataPila,
        ResultadoSimulacionPila,
        TransicionPila,
        mostrar_simbolo_pda,
    )
except ImportError:  # pragma: no cover
    from src.gramaticas import GramaticaIC, Produccion, verificar_tipo_gic
    from src.pda import (
        ALIASES_LAMBDA,
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        SIMBOLO_LAMBDA,
        AutomataPila,
        ResultadoSimulacionPila,
        TransicionPila,
        mostrar_simbolo_pda,
    )


VEREDICTO_ACEPTADA = "ACEPTADA"
VEREDICTO_RECHAZADA = "RECHAZADA"
VEREDICTO_INCONCLUSO = "INCONCLUSO"

COMPARACION_COINCIDE = "COINCIDE"
COMPARACION_DISCREPANCIA = "DISCREPANCIA"
COMPARACION_INCONCLUSO = "INCONCLUSO"

# Paleta de colores diferenciados para numeración/color entre pasos y transiciones
COLOR_INICIAL = "#2563eb"   # Azul: transición inicial
COLOR_SALIDA = "#15803d"    # Verde: transición de salida / aceptación
COLOR_TERMINAL = "#d97706"  # Ámbar: consumo de terminales
COLOR_AUXILIAR = "#64748b"  # Gris pizarra: transiciones auxiliares de normalización

PALETA_PRODUCCIONES: tuple[str, ...] = (
    "#7c3aed",  # Violeta
    "#db2777",  # Magenta
    "#0891b2",  # Cian
    "#4f46e5",  # Índigo
    "#0d9488",  # Verde azulado
    "#9333ea",  # Púrpura
    "#e11d48",  # Carmesí
    "#0284c7",  # Azul cielo
    "#65a30d",  # Oliva
    "#c026d3",  # Fucsia
    "#0369a1",  # Azul petróleo
    "#b45309",  # Ocre
)

PALETA_TRANSICIONES_ADP: tuple[str, ...] = (
    "#2563eb",  # T1 Azul
    "#7c3aed",  # T2 Violeta
    "#db2777",  # T3 Magenta
    "#0891b2",  # T4 Cian
    "#d97706",  # T5 Ámbar
    "#15803d",  # T6 Verde
    "#e11d48",  # T7 Carmesí
    "#4f46e5",  # T8 Índigo
    "#0d9488",  # T9 Teal
    "#9333ea",  # T10 Púrpura
    "#0284c7",  # T11 Cielo
    "#65a30d",  # T12 Oliva
)


def formatear_cadena_mostrar(cadena: str) -> str:
    """Devuelve `λ` para la cadena vacía o la propia cadena."""
    return SIMBOLO_LAMBDA if cadena == "" else cadena


# =============================================================================
# 1. PARSEO Y VALIDACIÓN DE GRAMÁTICAS INDEPENDIENTES DEL CONTEXTO (GIC / BNF)
# =============================================================================

_PATRON_BNF_LHS = re.compile(r"^\s*<([A-Za-z][A-Za-z0-9_]*)>\s*$")
_PATRON_BNF_TOKEN = re.compile(r'<([A-Za-z][A-Za-z0-9_]*)>|"([^"]*)"|\'([^\']*)\'|(\S+)')


def _normalizar_rhs_estandar(rhs_raw: str) -> str:
    """Normaliza un lado derecho estándar (`λ`, `ε`, `lambda`, `epsilon` o vacío -> `""`)."""
    limpio = rhs_raw.strip()
    if limpio in ALIASES_LAMBDA:
        return ""
    # Eliminar espacios internos entre símbolos (ej. `a S b` -> `aSb`)
    sin_espacios = "".join(limpio.split())
    if sin_espacios in ALIASES_LAMBDA:
        return ""
    return sin_espacios


def _dividir_alternativas_bnf(cuerpo: str) -> list[str]:
    """Divide alternativas por `|` ignorando `|` dentro de comillas."""
    partes: list[str] = []
    actual: list[str] = []
    en_comilla: str | None = None
    for ch in cuerpo:
        if en_comilla is not None:
            actual.append(ch)
            if ch == en_comilla:
                en_comilla = None
        elif ch in ('"', "'"):
            en_comilla = ch
            actual.append(ch)
        elif ch == "|":
            partes.append("".join(actual).strip())
            actual = []
        else:
            actual.append(ch)
    partes.append("".join(actual).strip())
    return partes


def parsear_gramatica_texto(
    texto: str,
    simbolo_inicial: str | None = None,
) -> GramaticaIC:
    """Parsea una GIC desde texto en formato estándar (`S -> aSb | λ`) o BNF (`<S> ::= "a" <S> <B>`).

    Valida estrictamente que cada producción tenga una única variable en el lado izquierdo.
    """
    lineas_utiles: list[tuple[int, str]] = []
    for num, raw in enumerate(texto.splitlines(), start=1):
        limpia = raw.strip()
        if not limpia or limpia.startswith("#"):
            continue
        lineas_utiles.append((num, limpia))

    if not lineas_utiles:
        raise ValueError("La gramática no contiene ninguna producción.")

    es_bnf = any("::=" in ln for _, ln in lineas_utiles)
    producciones: list[Produccion] = []
    variables: list[str] = []
    terminales: list[str] = []
    vars_declaradas: list[str] = []

    if es_bnf:
        # Paso 1: identificar todos los no terminales <X> declarados
        mapa_bnf_a_char: dict[str, str] = {}
        letras_libres = [chr(c) for c in range(ord("A"), ord("Z") + 1)]
        for num, ln in lineas_utiles:
            if "::=" not in ln:
                raise ValueError(f"Línea {num}: en notación BNF se esperaba '::=' en '{ln}'.")
            lhs_raw, _ = ln.split("::=", 1)
            m_lhs = _PATRON_BNF_LHS.match(lhs_raw)
            if not m_lhs:
                raise ValueError(
                    f"Línea {num}: el lado izquierdo BNF debe ser una sola variable entre '< >', recibido '{lhs_raw.strip()}'."
                )
            nombre_nt = m_lhs.group(1)
            if nombre_nt not in mapa_bnf_a_char:
                if len(nombre_nt) == 1 and nombre_nt.isupper() and nombre_nt not in mapa_bnf_a_char.values():
                    mapa_bnf_a_char[nombre_nt] = nombre_nt
                else:
                    cand = next((c for c in letras_libres if c not in mapa_bnf_a_char.values()), None)
                    if cand is None:
                        raise ValueError("Se excedió el máximo de 26 variables de un carácter.")
                    mapa_bnf_a_char[nombre_nt] = cand
                vars_declaradas.append(mapa_bnf_a_char[nombre_nt])

        # Paso 2: parsear cada alternativa BNF
        for num, ln in lineas_utiles:
            lhs_raw, rhs_todo = ln.split("::=", 1)
            m_lhs = _PATRON_BNF_LHS.match(lhs_raw)
            assert m_lhs is not None
            izq = mapa_bnf_a_char[m_lhs.group(1)]
            if izq not in variables:
                variables.append(izq)
            for alt in _dividir_alternativas_bnf(rhs_todo):
                if alt in ALIASES_LAMBDA:
                    producciones.append(Produccion(izq, ""))
                    continue
                simbolos_rhs: list[str] = []
                for m_tok in _PATRON_BNF_TOKEN.finditer(alt):
                    nt_tok, term_dq, term_sq, otro = m_tok.groups()
                    if nt_tok is not None:
                        if nt_tok not in mapa_bnf_a_char:
                            if len(nt_tok) == 1 and nt_tok.isupper():
                                mapa_bnf_a_char[nt_tok] = nt_tok
                            else:
                                cand = next((c for c in letras_libres if c not in mapa_bnf_a_char.values()), None)
                                if cand is None:
                                    raise ValueError("Se excedió el máximo de 26 variables.")
                                mapa_bnf_a_char[nt_tok] = cand
                        var_c = mapa_bnf_a_char[nt_tok]
                        if var_c not in variables:
                            variables.append(var_c)
                        simbolos_rhs.append(var_c)
                    elif term_dq is not None or term_sq is not None:
                        lit = term_dq if term_dq is not None else term_sq
                        if lit in ALIASES_LAMBDA:
                            continue
                        for ch in lit:
                            if ch not in terminales:
                                terminales.append(ch)
                            simbolos_rhs.append(ch)
                    elif otro is not None:
                        if otro in ALIASES_LAMBDA:
                            continue
                        for ch in otro:
                            if ch.isupper():
                                if ch not in variables:
                                    variables.append(ch)
                            elif ch not in terminales:
                                terminales.append(ch)
                            simbolos_rhs.append(ch)
                producciones.append(Produccion(izq, "".join(simbolos_rhs)))
    else:
        for num, ln in lineas_utiles:
            if "->" in ln:
                izq_raw, rhs_todo = ln.split("->", 1)
            elif "→" in ln:
                izq_raw, rhs_todo = ln.split("→", 1)
            else:
                raise ValueError(
                    f"Línea {num}: formato inválido '{ln}'. Use 'A -> α | β' o '<A> ::= \"a\" <B>'."
                )
            izq = izq_raw.strip()
            if len(izq) != 1 or not izq.isupper():
                raise ValueError(
                    f"Línea {num}: en una GIC el lado izquierdo debe ser una única variable mayúscula, recibido '{izq}'."
                )
            if izq not in variables:
                variables.append(izq)
            vars_declaradas.append(izq)

            alternativas = rhs_todo.split("|")
            for alt in alternativas:
                rhs = _normalizar_rhs_estandar(alt)
                producciones.append(Produccion(izq, rhs))
                for ch in rhs:
                    if ch.isupper():
                        if ch not in variables:
                            variables.append(ch)
                    elif ch not in terminales:
                        terminales.append(ch)

    inicial = (simbolo_inicial or "").strip() or (producciones[0].izquierda if producciones else "S")
    if inicial.startswith("<") and inicial.endswith(">"):
        inicial = inicial[1:-1].strip()
    if len(inicial) != 1 or not inicial.isupper():
        raise ValueError(f"El símbolo inicial debe ser una variable mayúscula única, recibido '{inicial}'.")
    if inicial not in variables:
        variables.insert(0, inicial)

    gramatica = GramaticaIC(
        variables=variables,
        terminales=terminales,
        inicial=inicial,
        producciones=producciones,
    )
    tipo = verificar_tipo_gic(gramatica)
    if not tipo.es_gic:
        raise ValueError("; ".join(tipo.observaciones))
    return gramatica


def formatear_gramatica_texto(gramatica: GramaticaIC) -> str:
    """Serializa una `GramaticaIC` a texto multilínea legible (`S -> aSb | λ`)."""
    return "\n".join(gramatica.formatear_reglas())


def es_forma_normal_greibach(gramatica: GramaticaIC) -> tuple[bool, list[str]]:
    """Verifica si `gramatica` está en Forma Normal de Greibach (A -> a α con a ∈ Σ, α ∈ V*)."""
    vars_set = set(gramatica.variables)
    terms_set = set(gramatica.terminales)
    observaciones: list[str] = []
    for p in gramatica.producciones:
        if p.derecha == "":
            observaciones.append(f"'{p.texto()}' es una producción λ.")
            continue
        primero = p.derecha[0]
        resto = p.derecha[1:]
        if primero not in terms_set:
            observaciones.append(f"'{p.texto()}' no inicia con un terminal.")
        if any(ch not in vars_set for ch in resto):
            observaciones.append(f"'{p.texto()}' contiene terminales después del primer símbolo.")
    return (len(observaciones) == 0, observaciones)


# =============================================================================
# 2. ANALIZADOR GENERAL DE GIC (EARLEY + DERIVACIÓN IZQUIERDA MÍNIMA)
# =============================================================================

_START_AUG = "__START_EARLEY__"


@dataclass(frozen=True)
class ResultadoAnalisisGIC:
    """Resultado completo del analizador de GIC para una cadena dada."""

    cadena: str
    veredicto: str  # ACEPTADA | RECHAZADA | INCONCLUSO
    aceptada: bool
    inconcluso: bool
    derivacion: list[str]
    reglas_aplicadas: list[str]
    items_explorados: int
    motivo: str


def _calcular_variables_anulables(gramatica: GramaticaIC) -> set[str]:
    """Calcula el conjunto de variables anulables (A =>* λ) por punto fijo."""
    anulables: set[str] = {p.izquierda for p in gramatica.producciones if p.derecha == ""}
    cambio = True
    while cambio:
        cambio = False
        for p in gramatica.producciones:
            if p.izquierda not in anulables and p.derecha != "" and all(ch in anulables for ch in p.derecha):
                anulables.add(p.izquierda)
                cambio = True
    return anulables


def _reconstruir_arbol_minimo_earley(
    gramatica: GramaticaIC,
    cadena: str,
    completados: dict[tuple[str, int, int], list[str]],
) -> tuple[str, str, tuple[object, ...]] | None:
    """Calcula mediante programación dinámica el árbol de derivación más corto y acíclico."""
    vars_set = set(gramatica.variables)
    # mejor[(A, i, j)] = (costo_pasos, rhs, hijos)
    # Cada hijo es ("T", char) o ("V", (B, p, q))
    mejor: dict[tuple[str, int, int], tuple[int, str, tuple[tuple[str, object], ...]]] = {}

    # Orden determinista de claves
    claves = sorted(completados.keys(), key=lambda x: (x[2] - x[1], x[1], x[0]))

    def _emparejar_rhs(
        rhs: str,
        i: int,
        j: int,
    ) -> tuple[int, tuple[tuple[str, object], ...]] | None:
        m = len(rhs)
        if m == 0:
            return (0, ()) if i == j else None

        # DP sobre (pos_en_rhs, pos_en_cadena) -> (costo_acumulado, hijos)
        dp: dict[int, tuple[int, list[tuple[str, object]]]] = {i: (0, [])}
        for sym in rhs:
            siguiente_dp: dict[int, tuple[int, list[tuple[str, object]]]] = {}
            if sym not in vars_set:
                for pos, (c_acc, hijos_acc) in dp.items():
                    if pos < j and cadena[pos] == sym:
                        n_pos = pos + 1
                        prev = siguiente_dp.get(n_pos)
                        if prev is None or c_acc < prev[0]:
                            siguiente_dp[n_pos] = (c_acc, hijos_acc + [("T", sym)])
            else:
                for pos, (c_acc, hijos_acc) in dp.items():
                    for n_pos in range(pos, j + 1):
                        sub = mejor.get((sym, pos, n_pos))
                        if sub is None:
                            continue
                        n_cost = c_acc + sub[0]
                        prev = siguiente_dp.get(n_pos)
                        if prev is None or n_cost < prev[0]:
                            siguiente_dp[n_pos] = (n_cost, hijos_acc + [("V", (sym, pos, n_pos))])
            dp = siguiente_dp
            if not dp:
                return None

        res_fin = dp.get(j)
        if res_fin is None:
            return None
        return (res_fin[0], tuple(res_fin[1]))

    cambio = True
    while cambio:
        cambio = False
        for clave in claves:
            var, i, j = clave
            for rhs in completados[clave]:
                emparejado = _emparejar_rhs(rhs, i, j)
                if emparejado is None:
                    continue
                costo_total = 1 + emparejado[0]
                actual = mejor.get(clave)
                if actual is None or costo_total < actual[0]:
                    mejor[clave] = (costo_total, rhs, emparejado[1])
                    cambio = True

    objetivo = (gramatica.inicial, 0, len(cadena))
    if objetivo not in mejor:
        return None

    def _expandir(clave: tuple[str, int, int]) -> tuple[str, str, tuple[object, ...]]:
        _costo, rhs, hijos = mejor[clave]
        nodos_hijos: list[object] = []
        for tipo, valor in hijos:
            if tipo == "T":
                nodos_hijos.append(("T", valor))
            else:
                nodos_hijos.append(("V", _expandir(valor)))  # type: ignore[arg-type]
        return (clave[0], rhs, tuple(nodos_hijos))

    return _expandir(objetivo)


def _arbol_a_derivacion_izquierda(
    arbol: tuple[str, str, tuple[object, ...]],
) -> tuple[list[str], list[str]]:
    """Convierte un árbol sintáctico en su derivación izquierda exacta `[S, ..., w]`."""
    simbolo_raiz = arbol[0]
    derivacion: list[str] = [simbolo_raiz]
    reglas: list[str] = []

    # Mantener la forma sentencial como lista de nodos pendientes (terminales o subárboles)
    forma: list[tuple[str, object]] = [("V", arbol)]

    def _texto_forma(elementos: list[tuple[str, object]]) -> str:
        partes: list[str] = []
        for tipo, val in elementos:
            if tipo == "T":
                partes.append(str(val))
            else:
                partes.append(str(val[0]))  # type: ignore[index]
        return "".join(partes)

    while True:
        idx_var = -1
        for i, (tipo, _val) in enumerate(forma):
            if tipo == "V":
                idx_var = i
                break
        if idx_var == -1:
            break
        _, nodo = forma[idx_var]
        var, rhs, hijos = nodo  # type: ignore[misc]
        regla_txt = f"{var} -> {SIMBOLO_LAMBDA if rhs == '' else rhs}"
        reglas.append(regla_txt)
        forma = forma[:idx_var] + list(hijos) + forma[idx_var + 1 :]
        derivacion.append(_texto_forma(forma))

    return derivacion, reglas


def verificar_derivacion_izquierda(gramatica: GramaticaIC, derivacion: list[str], cadena: str) -> bool:
    """Comprueba que `derivacion` sea una derivación izquierda válida desde `S` hasta `cadena`."""
    if not derivacion or derivacion[0] != gramatica.inicial or derivacion[-1] != cadena:
        return False
    vars_set = set(gramatica.variables)
    prods_set = {(p.izquierda, p.derecha) for p in gramatica.producciones}
    for paso_i in range(len(derivacion) - 1):
        actual = derivacion[paso_i]
        siguiente = derivacion[paso_i + 1]
        pos_var = next((i for i, ch in enumerate(actual) if ch in vars_set), -1)
        if pos_var == -1:
            return False
        var = actual[pos_var]
        pref = actual[:pos_var]
        suf = actual[pos_var + 1 :]
        if not siguiente.startswith(pref):
            return False
        if suf and not siguiente.endswith(suf):
            return False
        fin_rhs = len(siguiente) - len(suf)
        if fin_rhs < len(pref):
            return False
        rhs = siguiente[len(pref) : fin_rhs]
        if (var, rhs) not in prods_set:
            return False
    return True


def analizar_cadena_gic(
    gramatica: GramaticaIC,
    cadena: str,
    max_items: int = 80000,
) -> ResultadoAnalisisGIC:
    """Analiza si `cadena ∈ L(G)` con Earley (maneja λ, ciclos y recursión izquierda)."""
    cadena_str = str(cadena)
    terms_set = set(gramatica.terminales)
    vars_set = set(gramatica.variables)

    fuera = [ch for ch in cadena_str if ch not in terms_set]
    if fuera:
        return ResultadoAnalisisGIC(
            cadena=cadena_str,
            veredicto=VEREDICTO_RECHAZADA,
            aceptada=False,
            inconcluso=False,
            derivacion=[],
            reglas_aplicadas=[],
            items_explorados=0,
            motivo=f"RECHAZADA: el símbolo '{fuera[0]}' no pertenece a Σ = {{{', '.join(gramatica.terminales)}}}.",
        )

    anulables = _calcular_variables_anulables(gramatica)
    prods_por_var: dict[str, list[str]] = {v: gramatica.producciones_de(v) for v in gramatica.variables}

    n = len(cadena_str)
    # Item Earley: (lhs, rhs, dot, origin)
    listas: list[list[tuple[str, str, int, int]]] = [[] for _ in range(n + 1)]
    conjuntos: list[set[tuple[str, str, int, int]]] = [set() for _ in range(n + 1)]
    # Índice de ítems esperando variable B en posición k para acelerar Completer:
    # esperando[k][B] = lista de ítems en listas[k] cuyo siguiente símbolo es B
    esperando: list[dict[str, list[tuple[str, str, int, int]]]] = [{} for _ in range(n + 1)]
    total_items = 0

    def _agregar(pos: int, item: tuple[str, str, int, int]) -> bool:
        nonlocal total_items
        if item in conjuntos[pos]:
            return True
        if total_items >= max_items:
            return False
        conjuntos[pos].add(item)
        listas[pos].append(item)
        total_items += 1
        lhs_i, rhs_i, dot_i, _orig_i = item
        if dot_i < len(rhs_i):
            sig = rhs_i[dot_i]
            if sig in vars_set:
                esperando[pos].setdefault(sig, []).append(item)
        return True

    _agregar(0, (_START_AUG, gramatica.inicial, 0, 0))

    for k in range(n + 1):
        idx = 0
        predichas_en_k: set[str] = set()
        while idx < len(listas[k]):
            lhs, rhs, dot, origin = listas[k][idx]
            idx += 1

            if dot < len(rhs):
                sym = rhs[dot]
                if sym in vars_set:
                    if sym not in predichas_en_k:
                        predichas_en_k.add(sym)
                        for alt in prods_por_var.get(sym, []):
                            if not _agregar(k, (sym, alt, 0, k)):
                                return ResultadoAnalisisGIC(
                                    cadena=cadena_str,
                                    veredicto=VEREDICTO_INCONCLUSO,
                                    aceptada=False,
                                    inconcluso=True,
                                    derivacion=[],
                                    reglas_aplicadas=[],
                                    items_explorados=total_items,
                                    motivo=f"INCONCLUSO: se alcanzó el límite de {max_items} ítems Earley.",
                                )
                    # Avance Aycock-Horspool para variables anulables
                    if sym in anulables:
                        if not _agregar(k, (lhs, rhs, dot + 1, origin)):
                            return ResultadoAnalisisGIC(
                                cadena=cadena_str,
                                veredicto=VEREDICTO_INCONCLUSO,
                                aceptada=False,
                                inconcluso=True,
                                derivacion=[],
                                reglas_aplicadas=[],
                                items_explorados=total_items,
                                motivo=f"INCONCLUSO: se alcanzó el límite de {max_items} ítems Earley.",
                            )
                else:
                    # Scanner
                    if k < n and cadena_str[k] == sym:
                        if not _agregar(k + 1, (lhs, rhs, dot + 1, origin)):
                            return ResultadoAnalisisGIC(
                                cadena=cadena_str,
                                veredicto=VEREDICTO_INCONCLUSO,
                                aceptada=False,
                                inconcluso=True,
                                derivacion=[],
                                reglas_aplicadas=[],
                                items_explorados=total_items,
                                motivo=f"INCONCLUSO: se alcanzó el límite de {max_items} ítems Earley.",
                            )
            else:
                # Completer
                if lhs != _START_AUG:
                    for p_lhs, p_rhs, p_dot, p_orig in list(esperando[origin].get(lhs, [])):
                        if not _agregar(k, (p_lhs, p_rhs, p_dot + 1, p_orig)):
                            return ResultadoAnalisisGIC(
                                cadena=cadena_str,
                                veredicto=VEREDICTO_INCONCLUSO,
                                aceptada=False,
                                inconcluso=True,
                                derivacion=[],
                                reglas_aplicadas=[],
                                items_explorados=total_items,
                                motivo=f"INCONCLUSO: se alcanzó el límite de {max_items} ítems Earley.",
                            )

    item_meta = (_START_AUG, gramatica.inicial, 1, 0)
    if item_meta not in conjuntos[n]:
        return ResultadoAnalisisGIC(
            cadena=cadena_str,
            veredicto=VEREDICTO_RECHAZADA,
            aceptada=False,
            inconcluso=False,
            derivacion=[],
            reglas_aplicadas=[],
            items_explorados=total_items,
            motivo=f"RECHAZADA: no existe derivación en G desde {gramatica.inicial} para '{formatear_cadena_mostrar(cadena_str)}'.",
        )

    # Recopilar ítems completados para reconstruir la derivación izquierda más corta
    completados: dict[tuple[str, int, int], list[str]] = {}
    for k in range(n + 1):
        for lhs, rhs, dot, origin in listas[k]:
            if lhs != _START_AUG and dot == len(rhs):
                lista_rhs = completados.setdefault((lhs, origin, k), [])
                if rhs not in lista_rhs:
                    lista_rhs.append(rhs)

    # Asegurar que las derivaciones anulables puras estén disponibles en cualquier (k, k)
    for k in range(n + 1):
        for v in anulables:
            for alt in prods_por_var.get(v, []):
                if alt == "" or all(ch in anulables for ch in alt):
                    lista_rhs = completados.setdefault((v, k, k), [])
                    if alt not in lista_rhs:
                        lista_rhs.append(alt)

    arbol = _reconstruir_arbol_minimo_earley(gramatica, cadena_str, completados)
    if arbol is None:  # pragma: no cover - no debería ocurrir si item_meta está presente
        return ResultadoAnalisisGIC(
            cadena=cadena_str,
            veredicto=VEREDICTO_ACEPTADA,
            aceptada=True,
            inconcluso=False,
            derivacion=[gramatica.inicial, cadena_str],
            reglas_aplicadas=[],
            items_explorados=total_items,
            motivo=f"ACEPTADA por la gramática G ('{formatear_cadena_mostrar(cadena_str)}').",
        )

    derivacion, reglas = _arbol_a_derivacion_izquierda(arbol)
    return ResultadoAnalisisGIC(
        cadena=cadena_str,
        veredicto=VEREDICTO_ACEPTADA,
        aceptada=True,
        inconcluso=False,
        derivacion=derivacion,
        reglas_aplicadas=reglas,
        items_explorados=total_items,
        motivo=(
            f"ACEPTADA por la gramática G en {len(reglas)} paso(s) de derivación izquierda "
            f"({total_items} ítems Earley)."
        ),
    )


# =============================================================================
# 3. CONVERSIÓN GIC -> ADP (CON CORRESPONDENCIA NUMERADA Y COLOREADA)
# =============================================================================

@dataclass(frozen=True)
class PasoConversionGICaPDA:
    """Correspondencia explícita entre un elemento de la GIC y su transición en el ADP."""

    numero: int
    categoria: str  # "inicial" | "produccion" | "terminal" | "salida"
    color: str
    etiqueta_origen: str
    transicion: TransicionPila
    explicacion: str


@dataclass
class ResultadoConversionGICaPDA:
    """Resultado completo de la conversión GIC → ADP."""

    gramatica: GramaticaIC
    pda: AutomataPila
    modo: str  # "estandar" | "un_estado" | "greibach"
    criterio_aceptacion: str
    pasos: list[PasoConversionGICaPDA]
    explicacion_criterio: str

    def pasos_por_categoria(self, categoria: str) -> list[PasoConversionGICaPDA]:
        return [p for p in self.pasos if p.categoria == categoria]


def _elegir_fondo_pila(gramatica: GramaticaIC, preferido: str = "Z") -> str:
    usados = set(gramatica.variables) | set(gramatica.terminales)
    if preferido not in usados:
        return preferido
    for cand in ("Z", "Z0", "$", "#", "B0", "X0"):
        if cand not in usados:
            return cand
    return "Z_bot"


def convertir_gic_a_pda(
    gramatica: GramaticaIC,
    criterio_aceptacion: str = CRITERIO_PILA_VACIA,
    modo: str = "estandar",
    nombre: str = "",
) -> ResultadoConversionGICaPDA:
    """Convierte una GIC G = (V, Σ, P, S) en un Autómata de Pila equivalente.

    Modos soportados:
    - `estandar`: 3 estados (q0 -> q1 -> q2) con fondo Z, separando explícitamente
      (1) transición inicial, (2) una transición λ por producción, (3) lectura de
      terminales y (4) transición de salida según el criterio elegido (`pila_vacia`
      o `estado_final`). Compatible directamente con JFLAP 7.1.
    - `un_estado`: 1 estado `q`, aceptación por pila vacía con Z0 = S (construcción
      directa del Teorema 6.13 de Hopcroft-Motwani-Ullman).
    - `greibach`: construcción directa para gramáticas en Forma Normal de Greibach
      (cada producción `A -> a γ` genera `δ(q, a, A) ∋ (q, γ)`).
    """
    tipo = verificar_tipo_gic(gramatica)
    if not tipo.es_gic:
        raise ValueError("La gramática de entrada no es una GIC válida: " + "; ".join(tipo.observaciones))

    if criterio_aceptacion not in (CRITERIO_PILA_VACIA, CRITERIO_ESTADO_FINAL):
        raise ValueError(f"Criterio de aceptación inválido: '{criterio_aceptacion}'.")

    pasos: list[PasoConversionGICaPDA] = []
    transiciones: list[TransicionPila] = []

    if modo == "greibach":
        es_fng, obs = es_forma_normal_greibach(gramatica)
        if not es_fng:
            raise ValueError("La gramática no está en Forma Normal de Greibach: " + "; ".join(obs))

        fondo = _elegir_fondo_pila(gramatica)
        q0, q1, q2 = "q0", "q1", "q2"

        # Paso 1: Transición inicial
        tr_ini = TransicionPila(q0, "", fondo, f"{gramatica.inicial}{fondo}", q1)
        transiciones.append(tr_ini)
        pasos.append(
            PasoConversionGICaPDA(
                numero=1,
                categoria="inicial",
                color=COLOR_INICIAL,
                etiqueta_origen=f"Símbolo inicial {gramatica.inicial}",
                transicion=tr_ini,
                explicacion=(
                    f"Coloca el símbolo inicial {gramatica.inicial} sobre el fondo {fondo} "
                    f"para iniciar la derivación FNG sin consumir entrada."
                ),
            )
        )

        # Paso 2..k: Una transición directa por producción A -> a γ
        for idx_p, prod in enumerate(gramatica.producciones):
            a_term = prod.derecha[0]
            gamma = prod.derecha[1:]
            tr_p = TransicionPila(q1, a_term, prod.izquierda, gamma, q1)
            transiciones.append(tr_p)
            color_p = PALETA_PRODUCCIONES[idx_p % len(PALETA_PRODUCCIONES)]
            pasos.append(
                PasoConversionGICaPDA(
                    numero=len(pasos) + 1,
                    categoria="produccion",
                    color=color_p,
                    etiqueta_origen=prod.texto(),
                    transicion=tr_p,
                    explicacion=(
                        f"Alternativa FNG {prod.texto()}: lee el terminal '{a_term}' y reemplaza "
                        f"el no terminal '{prod.izquierda}' en la cima por '{mostrar_simbolo_pda(gamma)}'."
                    ),
                )
            )

        # Paso final: Salida
        if criterio_aceptacion == CRITERIO_PILA_VACIA:
            tr_sal = TransicionPila(q1, "", fondo, "", q2)
            acept = []
            exp_crit = (
                f"Aceptación por pila vacía (F = ∅): tras consumir toda la entrada y agotar los no terminales, "
                f"la transición de salida retira el fondo {fondo} dejando la pila vacía (λ)."
            )
        else:
            tr_sal = TransicionPila(q1, "", fondo, fondo, q2)
            acept = [q2]
            exp_crit = (
                f"Aceptación por estado final (F = {{{q2}}}): al quedar únicamente el fondo {fondo} "
                f"y haberse consumido la cadena, el autómata transita a {q2}."
            )
        transiciones.append(tr_sal)
        pasos.append(
            PasoConversionGICaPDA(
                numero=len(pasos) + 1,
                categoria="salida",
                color=COLOR_SALIDA,
                etiqueta_origen=f"Salida ({'pila vacía' if criterio_aceptacion == CRITERIO_PILA_VACIA else 'estado final'})",
                transicion=tr_sal,
                explicacion=exp_crit,
            )
        )

        alf_pila = [fondo] + list(gramatica.variables)
        coords = {q0: (140.0, 210.0), q1: (430.0, 210.0), q2: (720.0, 210.0)}
        pda = AutomataPila(
            estados=[q0, q1, q2],
            alfabeto_entrada=list(gramatica.terminales),
            alfabeto_pila=alf_pila,
            inicial=q0,
            simbolo_inicial_pila=fondo,
            aceptacion=acept,
            transiciones=transiciones,
            criterio_aceptacion=criterio_aceptacion,
            coordenadas=coords,
            nombre=nombre or "gic_a_pda_fng",
            descripcion="ADP equivalente construido directamente desde GIC en Forma Normal de Greibach.",
        )
        return ResultadoConversionGICaPDA(
            gramatica=gramatica,
            pda=pda,
            modo=modo,
            criterio_aceptacion=criterio_aceptacion,
            pasos=pasos,
            explicacion_criterio=exp_crit,
        )

    if modo == "un_estado":
        q = "q"
        for idx_p, prod in enumerate(gramatica.producciones):
            tr_p = TransicionPila(q, "", prod.izquierda, prod.derecha, q)
            transiciones.append(tr_p)
            color_p = PALETA_PRODUCCIONES[idx_p % len(PALETA_PRODUCCIONES)]
            pasos.append(
                PasoConversionGICaPDA(
                    numero=len(pasos) + 1,
                    categoria="produccion",
                    color=color_p,
                    etiqueta_origen=prod.texto(),
                    transicion=tr_p,
                    explicacion=(
                        f"Transición λ de la producción {prod.texto()}: reemplaza '{prod.izquierda}' en la cima "
                        f"por '{mostrar_simbolo_pda(prod.derecha)}' sin consumir entrada."
                    ),
                )
            )
        for term in gramatica.terminales:
            tr_t = TransicionPila(q, term, term, "", q)
            transiciones.append(tr_t)
            pasos.append(
                PasoConversionGICaPDA(
                    numero=len(pasos) + 1,
                    categoria="terminal",
                    color=COLOR_TERMINAL,
                    etiqueta_origen=f"Terminal '{term}'",
                    transicion=tr_t,
                    explicacion=f"Transición de lectura: empareja y consume '{term}' de la entrada y de la cima.",
                )
            )
        exp_crit = (
            f"Aceptación por pila vacía (Teorema 6.13, F = ∅, Z0 = {gramatica.inicial}): "
            f"simula una derivación izquierda en un único estado q; acepta si y sólo si vacía la pila al consumir w."
        )
        alf_pila = list(gramatica.variables) + [t for t in gramatica.terminales if t not in gramatica.variables]
        pda = AutomataPila(
            estados=[q],
            alfabeto_entrada=list(gramatica.terminales),
            alfabeto_pila=alf_pila,
            inicial=q,
            simbolo_inicial_pila=gramatica.inicial,
            aceptacion=[],
            transiciones=transiciones,
            criterio_aceptacion=CRITERIO_PILA_VACIA,
            coordenadas={q: (420.0, 210.0)},
            nombre=nombre or "gic_a_pda_1estado",
            descripcion="ADP de un estado por pila vacía obtenido directamente de la GIC.",
        )
        return ResultadoConversionGICaPDA(
            gramatica=gramatica,
            pda=pda,
            modo=modo,
            criterio_aceptacion=CRITERIO_PILA_VACIA,
            pasos=pasos,
            explicacion_criterio=exp_crit,
        )

    # Modo "estandar" (por defecto): 3 estados q0 -> q1 -> q2 con fondo Z
    fondo = _elegir_fondo_pila(gramatica)
    q0, q1, q2 = "q0", "q1", "q2"

    # 1. Transición inicial
    tr_ini = TransicionPila(q0, "", fondo, f"{gramatica.inicial}{fondo}", q1)
    transiciones.append(tr_ini)
    pasos.append(
        PasoConversionGICaPDA(
            numero=1,
            categoria="inicial",
            color=COLOR_INICIAL,
            etiqueta_origen=f"Inicial ({gramatica.inicial})",
            transicion=tr_ini,
            explicacion=(
                f"Transición inicial: apila el símbolo inicial '{gramatica.inicial}' sobre el fondo '{fondo}' "
                f"sin leer entrada."
            ),
        )
    )

    # 2. Una transición λ por cada producción A -> α
    for idx_p, prod in enumerate(gramatica.producciones):
        tr_p = TransicionPila(q1, "", prod.izquierda, prod.derecha, q1)
        transiciones.append(tr_p)
        color_p = PALETA_PRODUCCIONES[idx_p % len(PALETA_PRODUCCIONES)]
        pasos.append(
            PasoConversionGICaPDA(
                numero=len(pasos) + 1,
                categoria="produccion",
                color=color_p,
                etiqueta_origen=prod.texto(),
                transicion=tr_p,
                explicacion=(
                    f"Producción {prod.texto()}: transición λ que sustituye '{prod.izquierda}' en la cima "
                    f"por '{mostrar_simbolo_pda(prod.derecha)}' (nuevo tope a la izquierda)."
                ),
            )
        )

    # 3. Transiciones que consumen terminales
    for term in gramatica.terminales:
        tr_t = TransicionPila(q1, term, term, "", q1)
        transiciones.append(tr_t)
        pasos.append(
            PasoConversionGICaPDA(
                numero=len(pasos) + 1,
                categoria="terminal",
                color=COLOR_TERMINAL,
                etiqueta_origen=f"Terminal '{term}'",
                transicion=tr_t,
                explicacion=f"Lectura de terminal: consume '{term}' de la entrada cuando '{term}' está en el tope.",
            )
        )

    # 4. Transición de salida según criterio de aceptación
    if criterio_aceptacion == CRITERIO_PILA_VACIA:
        tr_sal = TransicionPila(q1, "", fondo, "", q2)
        acept = []
        exp_crit = (
            f"Criterio por pila vacía (F = ∅, Z0 = {fondo}): cuando toda la derivación termina y sólo queda '{fondo}', "
            f"la transición de salida λ, {fondo} / λ vacía la pila en {q2} si se consumió toda la entrada."
        )
    else:
        tr_sal = TransicionPila(q1, "", fondo, fondo, q2)
        acept = [q2]
        exp_crit = (
            f"Criterio por estado final (F = {{{q2}}}, Z0 = {fondo}): al exponerse el fondo '{fondo}' tras completar "
            f"la derivación, la transición λ, {fondo} / {fondo} lleva al estado de aceptación {q2}."
        )
    transiciones.append(tr_sal)
    pasos.append(
        PasoConversionGICaPDA(
            numero=len(pasos) + 1,
            categoria="salida",
            color=COLOR_SALIDA,
            etiqueta_origen=f"Salida ({'pila vacía' if criterio_aceptacion == CRITERIO_PILA_VACIA else 'estado final'})",
            transicion=tr_sal,
            explicacion=exp_crit,
        )
    )

    alf_pila = [fondo] + [s for s in gramatica.variables if s != fondo] + [
        t for t in gramatica.terminales if t not in gramatica.variables and t != fondo
    ]
    coords = {q0: (140.0, 210.0), q1: (430.0, 210.0), q2: (720.0, 210.0)}
    pda = AutomataPila(
        estados=[q0, q1, q2],
        alfabeto_entrada=list(gramatica.terminales),
        alfabeto_pila=alf_pila,
        inicial=q0,
        simbolo_inicial_pila=fondo,
        aceptacion=acept,
        transiciones=transiciones,
        criterio_aceptacion=criterio_aceptacion,
        coordenadas=coords,
        nombre=nombre or f"gic_a_pda_{criterio_aceptacion}",
        descripcion="ADP equivalente generado desde GIC separando inicio, producciones λ, terminales y salida.",
    )
    return ResultadoConversionGICaPDA(
        gramatica=gramatica,
        pda=pda,
        modo=modo,
        criterio_aceptacion=criterio_aceptacion,
        pasos=pasos,
        explicacion_criterio=exp_crit,
    )


# =============================================================================
# 4. NORMALIZACIÓN DE ADP PARA JFLAP (CONVERT TO GRAMMAR)
# =============================================================================

@dataclass(frozen=True)
class TransicionNormalizadaInfo:
    """Clasificación de cada transición en la copia normalizada para JFLAP."""

    numero: int
    rol: str  # "original" | "auxiliar"
    color: str
    transicion: TransicionPila
    origen_explicacion: str


@dataclass
class ResultadoNormalizacionJFLAP:
    """Resultado de preparar un ADP para *Convert to Grammar* en JFLAP 7.1."""

    pda_original: AutomataPila
    pda_normalizado: AutomataPila
    transiciones_info: list[TransicionNormalizadaInfo]
    mapa_simbolo_inicial: tuple[str, str]  # (original_z0, simbolo_en_normalizado)
    resumen: str


def _nuevo_simbolo_pila(usados: set[str], candidatos: tuple[str, ...]) -> str:
    for c in candidatos:
        if c not in usados:
            usados.add(c)
            return c
    idx = 1
    while f"U{idx}" in usados:
        idx += 1
    sym = f"U{idx}"
    usados.add(sym)
    return sym


def _nuevo_estado(usados: set[str], base: str) -> str:
    if base not in usados:
        usados.add(base)
        return base
    idx = 1
    while f"{base}{idx}" in usados:
        idx += 1
    est = f"{base}{idx}"
    usados.add(est)
    return est


def _convertir_pda_a_pila_vacia_pop1(
    pda: AutomataPila,
) -> tuple[AutomataPila, str, list[tuple[TransicionPila, str]]]:
    """Garantiza un ADP equivalente por pila vacía donde TODA transición retira exactamente 1 símbolo.

    Devuelve `(pda_pv, explicacion_criterio, [(transicion, rol_explicacion), ...])`.
    """
    estados_usados = set(pda.estados)
    simbolos_usados = set(pda.alfabeto_pila)
    tr_con_rol: list[tuple[TransicionPila, str]] = []

    if pda.criterio_aceptacion == CRITERIO_ESTADO_FINAL:
        q_ini = _nuevo_estado(estados_usados, "qi")
        q_vac = _nuevo_estado(estados_usados, "qv")
        z_fondo = _nuevo_simbolo_pila(simbolos_usados, ("#", "$", "H", "W", "G", "K"))
        z0_orig = pda.simbolo_inicial_pila or _nuevo_simbolo_pila(simbolos_usados, ("Z", "X"))

        estados_pv = [q_ini] + list(pda.estados) + [q_vac]
        alf_pila_pv = [z_fondo] + [s for s in pda.alfabeto_pila if s != z_fondo]
        if z0_orig not in alf_pila_pv:
            alf_pila_pv.append(z0_orig)

        # Transición inicial: apila Z0 sobre el fondo protegido
        tr_con_rol.append(
            (
                TransicionPila(q_ini, "", z_fondo, f"{z0_orig}{z_fondo}", pda.inicial),
                "auxiliar (inicio protegido estado_final → pila_vacia)",
            )
        )
        explicacion = (
            f"El autómata de entrada acepta por estado final (F = {{{', '.join(pda.aceptacion)}}}). "
            f"Se transformó primero a un ADP equivalente por pila vacía N(M_pv) = L(M) introduciendo "
            f"un nuevo estado inicial '{q_ini}', un fondo protegido '{z_fondo}' y un estado vaciador '{q_vac}' "
            f"alcanzable por λ desde cada estado final f ∈ F para vaciar cualquier resto de pila."
        )
        inicial_pv = q_ini
        z0_pv = z_fondo
        estados_fin_orig = list(pda.aceptacion)
    else:
        estados_pv = list(pda.estados)
        alf_pila_pv = list(pda.alfabeto_pila)
        inicial_pv = pda.inicial
        z0_pv = pda.simbolo_inicial_pila
        q_vac = ""
        estados_fin_orig = []
        if not z0_pv:
            q_ini = _nuevo_estado(estados_usados, "qi")
            z_fondo = _nuevo_simbolo_pila(simbolos_usados, ("Z", "X", "#"))
            estados_pv = [q_ini] + estados_pv
            alf_pila_pv = [z_fondo] + alf_pila_pv
            tr_con_rol.append(
                (
                    TransicionPila(q_ini, "", z_fondo, "", pda.inicial),
                    "auxiliar (inicialización de pila vacía)",
                )
            )
            inicial_pv = q_ini
            z0_pv = z_fondo
        explicacion = (
            f"El autómata de entrada ya acepta por pila vacía (Z0 = {z0_pv}, F = ∅), "
            f"por lo que se conserva directamente N(M) sin añadir estado vaciador."
        )

    # Normalizar transiciones originales para retirar exactamente 1 símbolo de la cima
    hubo_norm_pop = False
    simbolos_trabajo = list(pda.alfabeto_pila)
    if pda.simbolo_inicial_pila and pda.simbolo_inicial_pila not in simbolos_trabajo:
        simbolos_trabajo.append(pda.simbolo_inicial_pila)

    for tr in pda.transiciones:
        toks_des = pda.tokenizar_pila(tr.desapila)
        if len(toks_des) == 1:
            tr_con_rol.append((tr, "original"))
        elif len(toks_des) == 0:
            hubo_norm_pop = True
            for sym_y in simbolos_trabajo:
                nuevo_ap = f"{tr.apila}{sym_y}" if tr.apila else sym_y
                tr_con_rol.append(
                    (
                        TransicionPila(tr.origen, tr.lee, sym_y, nuevo_ap, tr.destino),
                        f"normalizada (desapila λ → retira {sym_y} y repone {nuevo_ap})",
                    )
                )
        else:
            hubo_norm_pop = True
            actual_q = tr.origen
            for idx_d, sym_d in enumerate(toks_des):
                es_prim = idx_d == 0
                es_ult = idx_d == len(toks_des) - 1
                sig_q = tr.destino if es_ult else _nuevo_estado(estados_usados, "qp")
                if sig_q not in estados_pv:
                    estados_pv.append(sig_q)
                lee_paso = tr.lee if es_prim else ""
                ap_paso = tr.apila if es_ult else ""
                tr_con_rol.append(
                    (
                        TransicionPila(actual_q, lee_paso, sym_d, ap_paso, sig_q),
                        f"normalizada (retiro múltiple paso {idx_d + 1}/{len(toks_des)})",
                    )
                )
                actual_q = sig_q

    if pda.criterio_aceptacion == CRITERIO_ESTADO_FINAL:
        # Desde cualquier estado final f ∈ F se puede saltar a q_vac vaciando el tope;
        # en q_vac se vacía el resto de la pila (incluido el fondo protegido).
        for f_est in estados_fin_orig:
            for sym_y in alf_pila_pv:
                tr_con_rol.append(
                    (
                        TransicionPila(f_est, "", sym_y, "", q_vac),
                        f"auxiliar (salida desde estado final {f_est} → {q_vac})",
                    )
                )
        for sym_y in alf_pila_pv:
            tr_con_rol.append(
                (
                    TransicionPila(q_vac, "", sym_y, "", q_vac),
                    f"auxiliar (vaciado de pila en {q_vac})",
                )
            )

    if hubo_norm_pop:
        explicacion += (
            " Además, las transiciones que no retiraban exactamente un símbolo de la cima "
            "(desapila = λ o varios símbolos) se reescribieron a la forma δ(q, x, X) retirando 1 símbolo."
        )

    pda_pv = AutomataPila(
        estados=estados_pv,
        alfabeto_entrada=list(pda.alfabeto_entrada),
        alfabeto_pila=alf_pila_pv,
        inicial=inicial_pv,
        simbolo_inicial_pila=z0_pv,
        aceptacion=[],
        transiciones=[t for t, _ in tr_con_rol],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        nombre=f"{pda.nombre or 'pda'}_pila_vacia",
        descripcion="Copia normalizada por pila vacía (retiro exacto de 1 símbolo por transición).",
    )
    return pda_pv, explicacion, tr_con_rol


def normalizar_pda_para_jflap(
    pda: AutomataPila,
    nombre: str = "",
) -> ResultadoNormalizacionJFLAP:
    """Prepara una copia equivalente de `pda` lista para *Convert to Grammar* en JFLAP 7.1.

    Garantiza las 3 condiciones exigidas por JFLAP 7.1:
    1. Fondo de pila nuevo `Z` (símbolo inicial de pila en JFLAP) y único estado final `qf`
       al que se entra exclusivamente al retirar `Z` (dejando la pila vacía).
    2. Toda transición retira exactamente 1 símbolo de la cima.
    3. Toda transición apila exactamente 0 símbolos (`λ`) o 2 símbolos (`UV`).
    """
    pda_pv, _, _ = _convertir_pda_a_pila_vacia_pop1(pda)

    # Renombrar símbolos de pila para liberar `Z` como fondo de pila nuevo de JFLAP
    # y asegurar símbolos de 1 carácter (ej. α0 -> X)
    usados_sym: set[str] = {"Z"}
    mapa_sym: dict[str, str] = {}
    for sym in pda_pv.alfabeto_pila:
        if len(sym) == 1 and sym != "Z" and sym not in usados_sym:
            mapa_sym[sym] = sym
            usados_sym.add(sym)
        else:
            nuevo = _nuevo_simbolo_pila(usados_sym, ("X", "Y", "W", "M", "N", "K", "P", "Q", "R"))
            mapa_sym[sym] = nuevo

    z0_mapeado = mapa_sym[pda_pv.simbolo_inicial_pila]
    dummy_sym = _nuevo_simbolo_pila(usados_sym, ("D", "E", "T", "U", "V", "H"))

    estados_usados = set(pda_pv.estados)
    q_ini = _nuevo_estado(estados_usados, "qi")
    q_fin = _nuevo_estado(estados_usados, "qf")
    estados_norm = [q_ini] + list(pda_pv.estados) + [q_fin]

    infos: list[TransicionNormalizadaInfo] = []
    trans_norm: list[TransicionPila] = []

    def _add(tr: TransicionPila, rol: str, color: str, exp: str) -> None:
        trans_norm.append(tr)
        infos.append(
            TransicionNormalizadaInfo(
                numero=len(infos) + 1,
                rol=rol,
                color=color,
                transicion=tr,
                origen_explicacion=exp,
            )
        )

    # 1. Transición auxiliar inicial: qi --(λ, Z / X Z)--> q0_pv (pop 1, push 2)
    _add(
        TransicionPila(q_ini, "", "Z", f"{z0_mapeado}Z", pda_pv.inicial),
        "auxiliar",
        COLOR_INICIAL,
        f"Inicialización JFLAP: coloca '{z0_mapeado}' (≡ {pda_pv.simbolo_inicial_pila}) sobre el nuevo fondo Z.",
    )

    # 2. Transiciones del autómata normalizadas a push de 0 o 2 símbolos
    color_idx = 0
    necesita_dummy = False
    for tr in pda_pv.transiciones:
        des_toks = pda_pv.tokenizar_pila(tr.desapila)
        ap_toks = pda_pv.tokenizar_pila(tr.apila)
        assert len(des_toks) == 1
        x_sym = mapa_sym[des_toks[0]]
        y_syms = [mapa_sym[s] for s in ap_toks]
        color_t = PALETA_TRANSICIONES_ADP[color_idx % len(PALETA_TRANSICIONES_ADP)]
        color_idx += 1

        if len(y_syms) in (0, 2):
            _add(
                TransicionPila(tr.origen, tr.lee, x_sym, "".join(y_syms), tr.destino),
                "original",
                color_t,
                f"Transición original {tr.descripcion_completa()} (ya retira 1 y apila {len(y_syms)}).",
            )
        elif len(y_syms) == 1:
            necesita_dummy = True
            q_aux = _nuevo_estado(estados_usados, "qa")
            estados_norm.append(q_aux)
            _add(
                TransicionPila(tr.origen, tr.lee, x_sym, f"{dummy_sym}{y_syms[0]}", q_aux),
                "original",
                color_t,
                f"Parte 1 de {tr.descripcion_completa()}: apila 2 símbolos ({dummy_sym}{y_syms[0]}) hacia estado auxiliar {q_aux}.",
            )
            _add(
                TransicionPila(q_aux, "", dummy_sym, "", tr.destino),
                "auxiliar",
                COLOR_AUXILIAR,
                f"Parte 2 auxiliar de {tr.descripcion_completa()}: retira el marcador temporal {dummy_sym} dejando '{y_syms[0]}' en la cima.",
            )
        else:
            # len(y_syms) >= 3: descomponer en pasos de push 2
            # p --(a, X / Y_{k-1} Y_k)--> r1 --(λ, Y_{k-1} / Y_{k-2} Y_{k-1})--> ... --> q
            k = len(y_syms)
            r_prev = _nuevo_estado(estados_usados, "qb")
            estados_norm.append(r_prev)
            _add(
                TransicionPila(tr.origen, tr.lee, x_sym, f"{y_syms[k - 2]}{y_syms[k - 1]}", r_prev),
                "original",
                color_t,
                f"Descomposición push-{k} (paso 1/{k - 1}) de {tr.descripcion_completa()}.",
            )
            for idx_seg in range(k - 3, -1, -1):
                es_ult = idx_seg == 0
                r_sig = tr.destino if es_ult else _nuevo_estado(estados_usados, "qb")
                if r_sig not in estados_norm:
                    estados_norm.append(r_sig)
                _add(
                    TransicionPila(
                        r_prev,
                        "",
                        y_syms[idx_seg + 1],
                        f"{y_syms[idx_seg]}{y_syms[idx_seg + 1]}",
                        r_sig,
                    ),
                    "auxiliar",
                    COLOR_AUXILIAR,
                    f"Descomposición push-{k} auxiliar (apila '{y_syms[idx_seg]}' sobre '{y_syms[idx_seg + 1]}').",
                )
                r_prev = r_sig

    # 3. Transiciones auxiliares de salida a qf al retirar el fondo Z (pop 1, push 0)
    for q_est in pda_pv.estados:
        _add(
            TransicionPila(q_est, "", "Z", "", q_fin),
            "auxiliar",
            COLOR_SALIDA,
            f"Salida JFLAP desde {q_est}: retira el fondo Z (apila λ) para aceptar en el estado final único {q_fin}.",
        )

    alf_pila_norm = ["Z"] + list(mapa_sym.values())
    if necesita_dummy and dummy_sym not in alf_pila_norm:
        alf_pila_norm.append(dummy_sym)

    pda_norm = AutomataPila(
        estados=estados_norm,
        alfabeto_entrada=list(pda_pv.alfabeto_entrada),
        alfabeto_pila=alf_pila_norm,
        inicial=q_ini,
        simbolo_inicial_pila="Z",
        aceptacion=[q_fin],
        transiciones=trans_norm,
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        nombre=nombre or f"{pda.nombre or 'pda'}_jflap_norm",
        descripcion="Copia normalizada para Convert to Grammar de JFLAP 7.1 (pop 1, push 0 o 2, único final qf).",
    )
    n_orig = sum(1 for i in infos if i.rol == "original")
    n_aux = sum(1 for i in infos if i.rol == "auxiliar")
    resumen = (
        f"Normalización JFLAP completada: fondo nuevo Z, marcador inicial '{z0_mapeado}' "
        f"(≡ {pda_pv.simbolo_inicial_pila}), estado final único '{q_fin}', "
        f"{n_orig} transición(es) de núcleo original y {n_aux} transición(es) auxiliares (todas con pop=1 y push ∈ {{0, 2}})."
    )
    return ResultadoNormalizacionJFLAP(
        pda_original=pda,
        pda_normalizado=pda_norm,
        transiciones_info=infos,
        mapa_simbolo_inicial=(pda_pv.simbolo_inicial_pila, z0_mapeado),
        resumen=resumen,
    )


# =============================================================================
# 5. CONVERSIÓN INVERSA ADP -> GIC (TEOREMA 6.14 + SIMPLIFICACIÓN + PUNTAJE ADICIONAL)
# =============================================================================

@dataclass(frozen=True)
class ProduccionSimbolica:
    """Producción con variables simbólicas `[p, X, q]` o `S` antes del renombramiento a 1 carácter."""

    izquierda: str
    derecha: tuple[str, ...]  # tupla de tokens (terminales o variables `[p, X, q]`); () = λ

    def texto(self) -> str:
        der = SIMBOLO_LAMBDA if not self.derecha else "".join(self.derecha)
        return f"{self.izquierda} -> {der}"


@dataclass(frozen=True)
class PasoConversionPDAaGIC:
    """Aporte numerado y coloreado de una transición del ADP a la GIC equivalente."""

    numero: int
    color: str
    transicion: TransicionPila
    rol: str
    producciones_aportadas: tuple[ProduccionSimbolica, ...]
    producciones_utiles: tuple[ProduccionSimbolica, ...]
    explicacion: str


@dataclass
class ResultadoConversionPDAaGIC:
    """Resultado completo de la conversión inversa ADP → GIC (incluye simplificación sin alterar L)."""

    pda_original: AutomataPila
    pda_pila_vacia: AutomataPila
    explicacion_criterio: str
    simbolo_inicial_simbolico: str
    reglas_iniciales: list[ProduccionSimbolica]
    pasos: list[PasoConversionPDAaGIC]
    producciones_crudas: list[ProduccionSimbolica]
    variables_generadoras: list[str]
    variables_utiles: list[str]
    producciones_utiles: list[ProduccionSimbolica]
    mapa_variables_jflap: dict[str, str]  # alias_1char -> "[p,X,q]" o "S"
    gramatica_simplificada: GramaticaIC


def _var_triple(p: str, x: str, q: str) -> str:
    return f"[{p},{x},{q}]"


def _reducir_push_si_excede(pda_pv: AutomataPila, limite_combinaciones: int = 256) -> AutomataPila:
    """Si alguna transición apila k símbolos con |Q|^k > limite, descompone a push <= 2."""
    n_q = len(pda_pv.estados)
    necesita = any(
        len(pda_pv.tokenizar_pila(tr.apila)) >= 3
        and (n_q ** len(pda_pv.tokenizar_pila(tr.apila))) > limite_combinaciones
        for tr in pda_pv.transiciones
    )
    if not necesita:
        return pda_pv

    usados = set(pda_pv.estados)
    nuevos_estados = list(pda_pv.estados)
    nuevas_tr: list[TransicionPila] = []
    for tr in pda_pv.transiciones:
        y_syms = list(pda_pv.tokenizar_pila(tr.apila))
        if len(y_syms) <= 2:
            nuevas_tr.append(tr)
        else:
            k = len(y_syms)
            r_prev = _nuevo_estado(usados, "qs")
            nuevos_estados.append(r_prev)
            nuevas_tr.append(
                TransicionPila(tr.origen, tr.lee, tr.desapila, f"{y_syms[k - 2]}{y_syms[k - 1]}", r_prev)
            )
            for idx_seg in range(k - 3, -1, -1):
                es_ult = idx_seg == 0
                r_sig = tr.destino if es_ult else _nuevo_estado(usados, "qs")
                if r_sig not in nuevos_estados:
                    nuevos_estados.append(r_sig)
                nuevas_tr.append(
                    TransicionPila(r_prev, "", y_syms[idx_seg + 1], f"{y_syms[idx_seg]}{y_syms[idx_seg + 1]}", r_sig)
                )
                r_prev = r_sig

    return AutomataPila(
        estados=nuevos_estados,
        alfabeto_entrada=list(pda_pv.alfabeto_entrada),
        alfabeto_pila=list(pda_pv.alfabeto_pila),
        inicial=pda_pv.inicial,
        simbolo_inicial_pila=pda_pv.simbolo_inicial_pila,
        aceptacion=[],
        transiciones=nuevas_tr,
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        nombre=pda_pv.nombre,
        descripcion=pda_pv.descripcion,
    )


def convertir_pda_a_gic(
    pda: AutomataPila,
    comprimir_inicial_unica: bool = True,
) -> ResultadoConversionPDAaGIC:
    """Convierte un Autómata de Pila (por pila vacía o por estado final) en una GIC equivalente.

    Aplica el Teorema 6.14 (Hopcroft, Motwani & Ullman, 2007):
    1. Si el ADP acepta por estado final, construye primero el ADP equivalente por pila vacía
       N(M_pv) = L(M); si alguna transición retira 0 o ≥2 símbolos, la normaliza a retiro de 1.
    2. Genera la regla inicial S -> [q0, Z0, q] para todo q ∈ Q y las producciones aportadas
       por cada transición numerada y coloreada.
    3. Simplifica la gramática eliminando variables no generadoras e inalcanzables SIN eliminar λ,
       conservando exactamente L(G) = L(M), y mapea las variables útiles a símbolos de un carácter
       compatibles con JFLAP 7.1.
    """
    pda_pv_base, exp_criterio, tr_roles = _convertir_pda_a_pila_vacia_pop1(pda)
    pda_pv = _reducir_push_si_excede(pda_pv_base)
    rol_por_tr = {tr: rol for tr, rol in tr_roles}

    estados = list(pda_pv.estados)
    simbolo_s = "S"
    reglas_iniciales = [
        ProduccionSimbolica(simbolo_s, (_var_triple(pda_pv.inicial, pda_pv.simbolo_inicial_pila, q),))
        for q in estados
    ]

    todas_prods: list[ProduccionSimbolica] = list(reglas_iniciales)
    pasos_crudos: list[tuple[int, str, TransicionPila, str, list[ProduccionSimbolica], str]] = []

    for idx_t, tr in enumerate(pda_pv.transiciones):
        des_toks = pda_pv.tokenizar_pila(tr.desapila)
        ap_toks = pda_pv.tokenizar_pila(tr.apila)
        x_sym = des_toks[0]
        pref_a: tuple[str, ...] = (tr.lee,) if tr.lee != "" else ()
        aportadas: list[ProduccionSimbolica] = []

        if len(ap_toks) == 0:
            prod = ProduccionSimbolica(_var_triple(tr.origen, x_sym, tr.destino), pref_a)
            aportadas.append(prod)
            exp_t = (
                f"Retira '{x_sym}' sin apilar (k = 0): aporta 1 producción directa "
                f"{prod.texto()}."
            )
        else:
            k = len(ap_toks)
            for tupla_q in product(estados, repeat=k):
                izq = _var_triple(tr.origen, x_sym, tupla_q[-1])
                cuerpo: list[str] = list(pref_a)
                prev_q = tr.destino
                for y_i, q_i in zip(ap_toks, tupla_q):
                    cuerpo.append(_var_triple(prev_q, y_i, q_i))
                    prev_q = q_i
                aportadas.append(ProduccionSimbolica(izq, tuple(cuerpo)))
            exp_t = (
                f"Retira '{x_sym}' y apila {k} símbolo(s) ({''.join(ap_toks)}): "
                f"con |Q| = {len(estados)}, aporta {len(aportadas)} producción(es)."
            )

        for p_ap in aportadas:
            if p_ap not in todas_prods:
                todas_prods.append(p_ap)

        color_t = PALETA_TRANSICIONES_ADP[idx_t % len(PALETA_TRANSICIONES_ADP)]
        rol_t = rol_por_tr.get(tr, "normalizada")
        pasos_crudos.append((idx_t + 1, color_t, tr, rol_t, aportadas, exp_t))

    # --- Simplificación sin alterar el lenguaje (conservando λ!) ---
    vars_simbolicas: set[str] = {p.izquierda for p in todas_prods}
    for p in todas_prods:
        for tok in p.derecha:
            if tok.startswith("[") and tok.endswith("]"):
                vars_simbolicas.add(tok)

    # 1. Variables generadoras (derivan alguna cadena en Σ*, incluyendo λ cuando derecha == ())
    generadoras: set[str] = set()
    cambio = True
    while cambio:
        cambio = False
        for p in todas_prods:
            if p.izquierda not in generadoras and all(
                (tok not in vars_simbolicas) or (tok in generadoras) for tok in p.derecha
            ):
                generadoras.add(p.izquierda)
                cambio = True

    prods_gen = [
        p
        for p in todas_prods
        if p.izquierda in generadoras
        and all((tok not in vars_simbolicas) or (tok in generadoras) for tok in p.derecha)
    ]

    # 2. Variables alcanzables desde S
    alcanzables: set[str] = {simbolo_s} if simbolo_s in generadoras else set()
    cola: deque[str] = deque(alcanzables)
    while cola:
        actual = cola.popleft()
        for p in prods_gen:
            if p.izquierda == actual:
                for tok in p.derecha:
                    if tok in generadoras and tok not in alcanzables:
                        alcanzables.add(tok)
                        cola.append(tok)

    prods_utiles = [
        p
        for p in prods_gen
        if p.izquierda in alcanzables
        and all((tok not in vars_simbolicas) or (tok in alcanzables) for tok in p.derecha)
    ]

    # Preservar orden legible de variables útiles
    vars_utiles_ord: list[str] = []
    if simbolo_s in alcanzables:
        vars_utiles_ord.append(simbolo_s)
    for p in prods_utiles:
        if p.izquierda not in vars_utiles_ord:
            vars_utiles_ord.append(p.izquierda)
        for tok in p.derecha:
            if tok in alcanzables and tok not in vars_utiles_ord:
                vars_utiles_ord.append(tok)

    set_utiles = set(prods_utiles)
    pasos: list[PasoConversionPDAaGIC] = [
        PasoConversionPDAaGIC(
            numero=num,
            color=col,
            transicion=tr,
            rol=rol,
            producciones_aportadas=tuple(ap),
            producciones_utiles=tuple(p for p in ap if p in set_utiles),
            explicacion=exp,
        )
        for num, col, tr, rol, ap, exp in pasos_crudos
    ]

    # 3. Opcional: comprimir S -> [q0, Z0, qf] cuando es única regla de S y no reaparece en RHS
    prods_para_jflap = list(prods_utiles)
    vars_para_jflap = list(vars_utiles_ord)
    raiz_alias = simbolo_s
    if comprimir_inicial_unica:
        reglas_s = [p for p in prods_para_jflap if p.izquierda == simbolo_s]
        if len(reglas_s) == 1 and len(reglas_s[0].derecha) == 1:
            objetivo = reglas_s[0].derecha[0]
            reaparece = any(
                objetivo in p.derecha
                for p in prods_para_jflap
                if not (p.izquierda == simbolo_s and p.derecha == (objetivo,))
            )
            if objetivo in alcanzables and not reaparece:
                raiz_alias = objetivo
                prods_para_jflap = [
                    ProduccionSimbolica(
                        simbolo_s if p.izquierda == objetivo else p.izquierda,
                        tuple(simbolo_s if tok == objetivo else tok for tok in p.derecha),
                    )
                    for p in prods_para_jflap
                    if not (p.izquierda == simbolo_s and p.derecha == (objetivo,))
                ]
                vars_para_jflap = [simbolo_s] + [v for v in vars_para_jflap if v not in (simbolo_s, objetivo)]

    # 4. Asignar variables de un carácter compatibles con JFLAP 7.1
    terms_usados = set(pda_pv.alfabeto_entrada)
    mapa_sim_a_char: dict[str, str] = {}
    mapa_char_a_sim: dict[str, str] = {}

    if vars_para_jflap:
        mapa_sim_a_char[simbolo_s] = "S"
        mapa_char_a_sim["S"] = raiz_alias
        candidatos = [
            ch
            for ch in "ABCDEFGHJKLMNPQRTUVWXYZIO"
            if ch != "S" and ch not in terms_usados
        ]
        idx_c = 0
        for v_sim in vars_para_jflap:
            if v_sim in mapa_sim_a_char:
                continue
            if idx_c >= len(candidatos):
                raise ValueError(
                    f"La gramática simplificada requiere {len(vars_para_jflap)} variables (> 26 letras JFLAP)."
                )
            letra = candidatos[idx_c]
            idx_c += 1
            mapa_sim_a_char[v_sim] = letra
            mapa_char_a_sim[letra] = v_sim

    prods_jflap: list[Produccion] = []
    terms_finales: list[str] = []
    for p in prods_para_jflap:
        izq_c = mapa_sim_a_char[p.izquierda]
        rhs_partes: list[str] = []
        for tok in p.derecha:
            if tok in mapa_sim_a_char:
                rhs_partes.append(mapa_sim_a_char[tok])
            else:
                rhs_partes.append(tok)
                for ch in tok:
                    if ch not in terms_finales:
                        terms_finales.append(ch)
        prods_jflap.append(Produccion(izq_c, "".join(rhs_partes)))

    vars_jflap = list(mapa_char_a_sim.keys()) if mapa_char_a_sim else ["S"]
    if not terms_finales:
        terms_finales = list(pda_pv.alfabeto_entrada)

    gram_simplificada = GramaticaIC(
        variables=vars_jflap,
        terminales=terms_finales,
        inicial="S",
        producciones=prods_jflap,
    )

    gen_ord = [v for v in sorted(generadoras)]
    return ResultadoConversionPDAaGIC(
        pda_original=pda,
        pda_pila_vacia=pda_pv,
        explicacion_criterio=exp_criterio,
        simbolo_inicial_simbolico=simbolo_s,
        reglas_iniciales=reglas_iniciales,
        pasos=pasos,
        producciones_crudas=todas_prods,
        variables_generadoras=gen_ord,
        variables_utiles=vars_utiles_ord,
        producciones_utiles=prods_utiles,
        mapa_variables_jflap=mapa_char_a_sim,
        gramatica_simplificada=gram_simplificada,
    )


# =============================================================================
# 6. SIMULACIÓN COMPARATIVA Y REPORTE DE EQUIVALENCIA (ACEPTADA / RECHAZADA / INCONCLUSO)
# =============================================================================

@dataclass
class ResultadoComparacionCadena:
    """Resultado de procesar una misma cadena en la GIC y en el ADP."""

    cadena: str
    veredicto_gic: str  # ACEPTADA | RECHAZADA | INCONCLUSO
    veredicto_pda: str  # ACEPTADA | RECHAZADA | INCONCLUSO
    estado_comparacion: str  # COINCIDE | DISCREPANCIA | INCONCLUSO
    resultado_gic: ResultadoAnalisisGIC
    resultado_pda: ResultadoSimulacionPila
    observacion: str


@dataclass
class ReporteEquivalenciaLote:
    """Reporte consolidado de comparar GIC y ADP sobre un conjunto de cadenas."""

    resultados: list[ResultadoComparacionCadena]
    total_cadenas: int
    coincidencias: int
    discrepancias: int
    inconclusos: int
    equivalencia_refutada: bool
    dictamen: str


def veredicto_desde_simulacion_pda(res_pda: ResultadoSimulacionPila) -> str:
    """Traduce un `ResultadoSimulacionPila` a `ACEPTADA`, `RECHAZADA` o `INCONCLUSO`."""
    if res_pda.aceptada:
        return VEREDICTO_ACEPTADA
    if res_pda.limite_alcanzado:
        return VEREDICTO_INCONCLUSO
    return VEREDICTO_RECHAZADA


def comparar_modelos_cadena(
    gramatica: GramaticaIC,
    pda: AutomataPila,
    cadena: str,
    max_items_gic: int = 80000,
    max_configuraciones_pda: int = 4000,
    max_profundidad_pda: int = 160,
    max_altura_pila_pda: int = 120,
    max_recorridos_pda: int = 8,
) -> ResultadoComparacionCadena:
    """Procesa `cadena` tanto en la GIC como en el ADP y compara ambos veredictos."""
    res_gic = analizar_cadena_gic(gramatica, cadena, max_items=max_items_gic)
    res_pda = pda.simular(
        cadena,
        max_configuraciones=max_configuraciones_pda,
        max_profundidad=max_profundidad_pda,
        max_altura_pila=max_altura_pila_pda,
        max_recorridos=max_recorridos_pda,
    )
    ver_gic = res_gic.veredicto
    ver_pda = veredicto_desde_simulacion_pda(res_pda)

    if ver_gic == VEREDICTO_INCONCLUSO or ver_pda == VEREDICTO_INCONCLUSO:
        estado = COMPARACION_INCONCLUSO
        obs = (
            "Inconcluso: al menos un modelo alcanzó su límite de exploración sin hallar aceptación; "
            "no refuta ni confirma esta cadena."
        )
    elif ver_gic == ver_pda:
        estado = COMPARACION_COINCIDE
        obs = f"Coincidencia concluyente: ambos modelos devolvieron {ver_gic}."
    else:
        estado = COMPARACION_DISCREPANCIA
        obs = (
            f"DISCREPANCIA CONCLUYENTE: GIC={ver_gic} frente a ADP={ver_pda}. "
            f"La cadena '{formatear_cadena_mostrar(cadena)}' es contraejemplo y refuta la equivalencia."
        )

    return ResultadoComparacionCadena(
        cadena=str(cadena),
        veredicto_gic=ver_gic,
        veredicto_pda=ver_pda,
        estado_comparacion=estado,
        resultado_gic=res_gic,
        resultado_pda=res_pda,
        observacion=obs,
    )


def comparar_modelos_lote(
    gramatica: GramaticaIC,
    pda: AutomataPila,
    cadenas: list[str],
    max_items_gic: int = 80000,
    max_configuraciones_pda: int = 4000,
    max_profundidad_pda: int = 160,
    max_altura_pila_pda: int = 120,
) -> ReporteEquivalenciaLote:
    """Evalúa un conjunto de cadenas en ambos modelos y emite el dictamen de equivalencia."""
    resultados = [
        comparar_modelos_cadena(
            gramatica,
            pda,
            cad,
            max_items_gic=max_items_gic,
            max_configuraciones_pda=max_configuraciones_pda,
            max_profundidad_pda=max_profundidad_pda,
            max_altura_pila_pda=max_altura_pila_pda,
        )
        for cad in cadenas
    ]
    coincidencias = sum(1 for r in resultados if r.estado_comparacion == COMPARACION_COINCIDE)
    discrepancias = sum(1 for r in resultados if r.estado_comparacion == COMPARACION_DISCREPANCIA)
    inconclusos = sum(1 for r in resultados if r.estado_comparacion == COMPARACION_INCONCLUSO)
    refutada = discrepancias > 0

    if refutada:
        ej_disc = next(r for r in resultados if r.estado_comparacion == COMPARACION_DISCREPANCIA)
        dictamen = (
            f"EQUIVALENCIA REFUTADA: se detectaron {discrepancias} discrepancia(s) concluyente(s) "
            f"(ej. '{formatear_cadena_mostrar(ej_disc.cadena)}': GIC={ej_disc.veredicto_gic}, ADP={ej_disc.veredicto_pda})."
        )
    elif inconclusos > 0:
        dictamen = (
            f"SIN DISCREPANCIAS ({coincidencias} coincidencia(s) concluyente(s), {inconclusos} inconcluso(s) por límite): "
            "las coincidencias respaldan los casos concluyentes y la construcción formal justifica la equivalencia."
        )
    else:
        dictamen = (
            f"RESPALDADA EN TODOS LOS CASOS ({coincidencias}/{len(resultados)} coincidencias concluyentes, 0 discrepancias): "
            "las coincidencias respaldan las cadenas probadas y la construcción formal justifica L(G) = L(M)."
        )

    return ReporteEquivalenciaLote(
        resultados=resultados,
        total_cadenas=len(resultados),
        coincidencias=coincidencias,
        discrepancias=discrepancias,
        inconclusos=inconclusos,
        equivalencia_refutada=refutada,
        dictamen=dictamen,
    )


def generar_reporte_equivalencia_texto(reporte: ReporteEquivalenciaLote) -> str:
    """Formatea un `ReporteEquivalenciaLote` en tabla Markdown / texto legible."""
    lineas = [
        "| # | Cadena | GIC | ADP | Comparación | Detalle |",
        "| :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for idx, r in enumerate(reporte.resultados, start=1):
        cad = formatear_cadena_mostrar(r.cadena)
        if r.veredicto_gic == VEREDICTO_ACEPTADA and r.resultado_gic.derivacion:
            det_gic = " ⇒ ".join(formatear_cadena_mostrar(f) for f in r.resultado_gic.derivacion)
            if len(det_gic) > 72:
                det_gic = det_gic[:69] + "..."
        else:
            det_gic = r.observacion
        lineas.append(
            f"| {idx} | `{cad}` | **{r.veredicto_gic}** | **{r.veredicto_pda}** | "
            f"`{r.estado_comparacion}` | {det_gic} |"
        )
    lineas.append("")
    lineas.append(
        f"Resumen: {reporte.total_cadenas} cadenas | "
        f"Coincidencias: {reporte.coincidencias} | "
        f"Discrepancias: {reporte.discrepancias} | "
        f"Inconclusos: {reporte.inconclusos}"
    )
    lineas.append(f"Dictamen: {reporte.dictamen}")
    return "\n".join(lineas)
