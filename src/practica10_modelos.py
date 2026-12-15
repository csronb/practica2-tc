"""Módulo `practica10_modelos.py`: Modelos formales y verificables de la Práctica 10.

Teoría de la Computación · ESCOM — IPN (Plan 2020).
Reutiliza `MaquinaTuring` (Práctica 8) y proporciona:
- Ejercicio 1:
  - M1 (decididora) y M1_loop (reconocedora no decididora) para L1 = {w ∈ {0,1}* | n0(w) = n1(w)}
  - M2 (decididora) y M2_loop (reconocedora no decididora) para L2 = {a^n b^n c^n | n ≥ 0}
  - Bancos de pruebas con >= 5 aceptadas y >= 5 rechazadas (incluidos casos límite)
- Ejercicio 2:
  - Decisores del Problema de la Mochila 0/1 (fuerza bruta 2^n y programación dinámica O(nW))
  - Decisores del Problema de los Jarrones (BFS sobre grafo de estados y criterio de Bézout)
- Ejercicio 3:
  - AFD completo para identificadores (sobre alfabeto abstracto {l, d, _} para AUTECH y concreto)
  - Derivación y evaluación de gramática no ambigua de expresiones aritméticas
- Generación de diagramas vectoriales SVG reproducibles en `evidencias/practica10/`.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import math
from pathlib import Path

try:
    from turing import (
        MaquinaTuring,
        ReglaCinta,
        TransicionMT,
        VEREDICTO_ACEPTADA,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
    )
except ImportError:  # pragma: no cover
    from src.turing import (
        MaquinaTuring,
        ReglaCinta,
        TransicionMT,
        VEREDICTO_ACEPTADA,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
    )


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_EVIDENCIAS_P10 = RAIZ_PROYECTO / "evidencias" / "practica10"


def _tr1(origen: str, lee: str, destino: str, escribe: str, mov: str) -> TransicionMT:
    return TransicionMT(origen, destino, (ReglaCinta(lee, escribe, mov),))


# =============================================================================
# Ejercicio 1: Máquinas de Turing decididoras y variantes reconocedoras
# =============================================================================

def construir_m1_igual_0s_1s() -> MaquinaTuring:
    """MT decididora M1 para L1 = {w ∈ {0, 1}* | n_0(w) = n_1(w)} (Lista 7, Ej. 393)."""
    return MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "X", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "0", "q1", "X", "R"),
            _tr1("q0", "1", "q2", "X", "R"),
            _tr1("q0", "X", "q0", "X", "R"),
            _tr1("q0", "B", "qf", "B", "R"),
            _tr1("q1", "0", "q1", "0", "R"),
            _tr1("q1", "1", "q3", "X", "L"),
            _tr1("q1", "X", "q1", "X", "R"),
            _tr1("q2", "0", "q3", "X", "L"),
            _tr1("q2", "1", "q2", "1", "R"),
            _tr1("q2", "X", "q2", "X", "R"),
            _tr1("q3", "0", "q3", "0", "L"),
            _tr1("q3", "1", "q3", "1", "L"),
            _tr1("q3", "X", "q3", "X", "L"),
            _tr1("q3", "B", "q0", "B", "R"),
        ],
        nombre="M1 (Decididora) — L1 = {w ∈ {0,1}* | n0(w) = n1(w)}",
        permitir_movimiento_s=False,
    )


def construir_m1_variante_no_detiene() -> MaquinaTuring:
    """Variante reconocedora M1_loop: acepta exactamente L1, pero cicla si n_0(w) > n_1(w).

    Cuando q1 alcanza el blanco derecho B (sin hallar un '1' para emparejar un '0'),
    oscila indefinidamente en un ciclo de periodo 2 entre q1 y q_inf sobre las
    mismas dos celdas adyacentes (X y B), sin expandir infinitamente la cinta.
    """
    base = construir_m1_igual_0s_1s()
    transiciones = list(base.transiciones) + [
        _tr1("q1", "B", "q_inf", "B", "L"),
        _tr1("q_inf", "X", "q1", "X", "R"),
        _tr1("q_inf", "0", "q1", "0", "R"),
    ]
    return MaquinaTuring(
        estados=list(base.estados) + ["q_inf"],
        alfabeto_entrada=list(base.alfabeto_entrada),
        alfabeto_cinta=list(base.alfabeto_cinta),
        inicial=base.inicial,
        aceptacion=list(base.aceptacion),
        transiciones=transiciones,
        nombre="M1_loop (Reconocedora no decididora) — L1",
        permitir_movimiento_s=False,
    )


def construir_m2_anbncn() -> MaquinaTuring:
    """MT decididora M2 para L2 = {a^n b^n c^n | n >= 0} (Lista 7, Ej. 395)."""
    return MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "qf"],
        alfabeto_entrada=["a", "b", "c"],
        alfabeto_cinta=["a", "b", "c", "X", "Y", "Z", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "a", "q1", "X", "R"),
            _tr1("q0", "Y", "q4", "Y", "R"),
            _tr1("q0", "B", "qf", "B", "R"),
            _tr1("q1", "a", "q1", "a", "R"),
            _tr1("q1", "Y", "q1", "Y", "R"),
            _tr1("q1", "b", "q2", "Y", "R"),
            _tr1("q2", "b", "q2", "b", "R"),
            _tr1("q2", "Z", "q2", "Z", "R"),
            _tr1("q2", "c", "q3", "Z", "L"),
            _tr1("q3", "a", "q3", "a", "L"),
            _tr1("q3", "b", "q3", "b", "L"),
            _tr1("q3", "Y", "q3", "Y", "L"),
            _tr1("q3", "Z", "q3", "Z", "L"),
            _tr1("q3", "X", "q0", "X", "R"),
            _tr1("q4", "Y", "q4", "Y", "R"),
            _tr1("q4", "Z", "q5", "Z", "R"),
            _tr1("q5", "Z", "q5", "Z", "R"),
            _tr1("q5", "B", "qf", "B", "R"),
        ],
        nombre="M2 (Decididora) — L2 = {a^n b^n c^n | n >= 0}",
        permitir_movimiento_s=False,
    )


def construir_m2_variante_no_detiene() -> MaquinaTuring:
    """Variante reconocedora M2_loop: acepta exactamente L2, pero cicla si faltan 'c's.

    Cuando q2 alcanza el blanco derecho B sin hallar una 'c' (p. ej. 'ab', 'aabbc'),
    oscila indefinidamente en un ciclo de periodo 2 entre q2 y q_inf sobre las
    mismas dos celdas adyacentes ({Y, b, Z} y B).
    """
    base = construir_m2_anbncn()
    transiciones = list(base.transiciones) + [
        _tr1("q2", "B", "q_inf", "B", "L"),
        _tr1("q_inf", "Y", "q2", "Y", "R"),
        _tr1("q_inf", "b", "q2", "b", "R"),
        _tr1("q_inf", "Z", "q2", "Z", "R"),
    ]
    return MaquinaTuring(
        estados=list(base.estados) + ["q_inf"],
        alfabeto_entrada=list(base.alfabeto_entrada),
        alfabeto_cinta=list(base.alfabeto_cinta),
        inicial=base.inicial,
        aceptacion=list(base.aceptacion),
        transiciones=transiciones,
        nombre="M2_loop (Reconocedora no decididora) — L2",
        permitir_movimiento_s=False,
    )


PRUEBAS_M1_ACEPTADAS: tuple[str, ...] = ("", "01", "10", "0110", "110010", "001101")
PRUEBAS_M1_RECHAZADAS: tuple[str, ...] = ("0", "1", "011", "001", "10101", "0001")
PRUEBAS_M1_BUCLE: tuple[str, ...] = ("0", "00", "001", "010", "0001")

PRUEBAS_M2_ACEPTADAS: tuple[str, ...] = ("", "abc", "aabbcc", "aaabbbccc", "aaaabbbbcccc")
PRUEBAS_M2_RECHAZADAS: tuple[str, ...] = ("a", "ab", "aabbc", "abbcc", "abcabc", "acb")
PRUEBAS_M2_BUCLE: tuple[str, ...] = ("ab", "aabbc", "abb")


# =============================================================================
# Ejercicio 2: Problemas computacionales (Mochila 0/1 y Jarrones)
# =============================================================================

@dataclass(frozen=True)
class ObjetoMochila:
    """Objeto con peso w_i > 0 y valor v_i >= 0 para el problema de la mochila 0/1."""

    nombre: str
    peso: int
    valor: int


def decidir_mochila_fuerza_bruta(
    objetos: list[ObjetoMochila],
    capacidad_w: int,
    cota_k: int,
) -> tuple[bool, tuple[str, ...], int, int]:
    """Decide MOCHILA explorando los 2^n subconjuntos (modelo directo de MT decididora).

    Retorna (acepta, nombres_seleccionados, peso_total, valor_total).
    """
    n = len(objetos)
    for mascara in range(1 << n):
        peso = 0
        valor = 0
        elegidos: list[str] = []
        for i in range(n):
            if (mascara >> i) & 1:
                peso += objetos[i].peso
                valor += objetos[i].valor
                elegidos.append(objetos[i].nombre)
        if peso <= capacidad_w and valor >= cota_k:
            return True, tuple(elegidos), peso, valor
    return False, (), 0, 0


def decidir_mochila_dp(
    objetos: list[ObjetoMochila],
    capacidad_w: int,
    cota_k: int,
) -> tuple[bool, int]:
    """Decide MOCHILA con programación dinámica en tiempo pseudopolinomial O(n * W).

    Retorna (acepta, valor_optimo_alcanzable).
    """
    if capacidad_w < 0:
        return False, 0
    dp = [0] * (capacidad_w + 1)
    for obj in objetos:
        if obj.peso <= capacidad_w:
            for cap in range(capacidad_w, obj.peso - 1, -1):
                candidato = dp[cap - obj.peso] + obj.valor
                if candidato > dp[cap]:
                    dp[cap] = candidato
    optimo = dp[capacidad_w]
    return optimo >= cota_k, optimo


def transiciones_jarrones(
    estado: tuple[int, int],
    cap1: int,
    cap2: int,
) -> list[tuple[str, tuple[int, int]]]:
    """Devuelve las 6 operaciones elementales posibles desde (x, y)."""
    x, y = estado
    ver_1_a_2 = min(x, cap2 - y)
    ver_2_a_1 = min(y, cap1 - x)
    return [
        ("L1", (cap1, y)),
        ("L2", (x, cap2)),
        ("V1", (0, y)),
        ("V2", (x, 0)),
        ("T12", (x - ver_1_a_2, y + ver_1_a_2)),
        ("T21", (x + ver_2_a_1, y - ver_2_a_1)),
    ]


def decidir_jarrones_bfs(
    cap1: int,
    cap2: int,
    objetivo: int,
) -> tuple[bool, list[tuple[str, tuple[int, int]]], set[tuple[int, int]]]:
    """Decide JARRONES mediante BFS en el grafo de estados (x, y).

    Retorna (es_alcanzable, camino_minimo[(accion, estado), ...], estados_alcanzables).
    """
    inicio = (0, 0)
    if objetivo < 0 or objetivo > max(cap1, cap2):
        return False, [], {inicio}

    visitados: set[tuple[int, int]] = {inicio}
    padre: dict[tuple[int, int], tuple[tuple[int, int] | None, str]] = {inicio: (None, "INICIO")}
    cola: deque[tuple[int, int]] = deque([inicio])
    meta_encontrada: tuple[int, int] | None = inicio if (0 == objetivo) else None

    while cola:
        actual = cola.popleft()
        for accion, siguiente in transiciones_jarrones(actual, cap1, cap2):
            if siguiente not in visitados:
                visitados.add(siguiente)
                padre[siguiente] = (actual, accion)
                if meta_encontrada is None and (siguiente[0] == objetivo or siguiente[1] == objetivo):
                    meta_encontrada = siguiente
                cola.append(siguiente)

    if meta_encontrada is None:
        return False, [], visitados

    camino: list[tuple[str, tuple[int, int]]] = []
    nodo: tuple[int, int] | None = meta_encontrada
    while nodo is not None:
        prev, acc = padre[nodo]
        camino.append((acc, nodo))
        nodo = prev
    camino.reverse()
    return True, camino, visitados


def decidir_jarrones_bezout(cap1: int, cap2: int, objetivo: int) -> bool:
    """Decide JARRONES en tiempo polinomial O(log max(C1, C2)) usando el teorema de Bézout."""
    if objetivo == 0:
        return True
    if cap1 < 0 or cap2 < 0 or objetivo < 0 or objetivo > max(cap1, cap2):
        return False
    if cap1 == 0 and cap2 == 0:
        return False
    return objetivo % math.gcd(cap1, cap2) == 0


# =============================================================================
# Ejercicio 3: AFD de identificadores (para AUTECH) y expresiones aritméticas
# =============================================================================

@dataclass(frozen=True)
class AFDIdentificadores:
    """AFD completo para identificadores sobre el alfabeto clasificado Σ = {l, d, _}.

    donde:
    - 'l' representa cualquier letra [A-Za-z]
    - 'd' representa cualquier dígito [0-9]
    - '_' representa el guion bajo
    """

    estados: tuple[str, ...] = ("q0", "q1", "q_err")
    alfabeto: tuple[str, ...] = ("l", "d", "_")
    inicial: str = "q0"
    aceptacion: tuple[str, ...] = ("q1",)

    @property
    def delta(self) -> dict[tuple[str, str], str]:
        return {
            ("q0", "l"): "q1",
            ("q0", "_"): "q1",
            ("q0", "d"): "q_err",
            ("q1", "l"): "q1",
            ("q1", "d"): "q1",
            ("q1", "_"): "q1",
            ("q_err", "l"): "q_err",
            ("q_err", "d"): "q_err",
            ("q_err", "_"): "q_err",
        }

    def clasificar_caracter(self, ch: str) -> str | None:
        if ("a" <= ch <= "z") or ("A" <= ch <= "Z"):
            return "l"
        if "0" <= ch <= "9":
            return "d"
        if ch == "_":
            return "_"
        return None

    def acepta_abstracta(self, cadena: str) -> tuple[bool, list[str]]:
        estado = self.inicial
        traza = [estado]
        for ch in cadena:
            if (estado, ch) not in self.delta:
                return False, traza
            estado = self.delta[(estado, ch)]
            traza.append(estado)
        return estado in self.aceptacion, traza

    def acepta_identificador(self, lexema: str) -> tuple[bool, str, list[str]]:
        abstracta = []
        for ch in lexema:
            clase = self.clasificar_caracter(ch)
            if clase is None:
                return False, "", [self.inicial]
            abstracta.append(clase)
        cadena_abs = "".join(abstracta)
        ok, traza = self.acepta_abstracta(cadena_abs)
        return ok, cadena_abs, traza


# =============================================================================
# Generación de diagramas vectoriales SVG para evidencias/practica10/
# =============================================================================

def _svg_grafo_jarrones_4_3() -> str:
    """Genera un SVG limpio del grafo de estados alcanzables del problema de jarrones (4 L, 3 L -> 2 L)."""
    _, camino, visitados = decidir_jarrones_bfs(4, 3, 2)
    estados_camino = {st for _, st in camino}
    aristas_camino = {
        (camino[i][1], camino[i + 1][1]) for i in range(len(camino) - 1)
    }

    # Posición limpia sobre la cuadrícula (x in 0..4, y in 0..3)
    margin_x, margin_y = 95, 95
    step_x, step_y = 145, 115
    width = 820
    height = 540

    def pos(st: tuple[int, int]) -> tuple[float, float]:
        x, y = st
        return (margin_x + x * step_x, height - margin_y - y * step_y)

    lines: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        '  <defs>',
        '    <marker id="arrow-gray" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">',
        '      <path d="M 0 1 L 10 5 L 0 9 z" fill="#94a3b8"/>',
        '    </marker>',
        '    <marker id="arrow-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">',
        '      <path d="M 0 1 L 10 5 L 0 9 z" fill="#15803d"/>',
        '    </marker>',
        '  </defs>',
        '  <rect width="100%" height="100%" fill="#ffffff"/>',
        '  <text x="410" y="34" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f172a">Grafo de estados alcanzables — Problema de los jarrones (4 L, 3 L; meta T = 2 L)</text>',
        '  <text x="410" y="56" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12" fill="#475569">14 estados alcanzables desde (0,0) · Ruta óptima BFS (4 pasos: (0,0) → (4,2)) resaltada en verde</text>',
    ]

    # Ejes guía
    lines.append('  <text x="410" y="518" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="600" fill="#334155">Litros en Jarra 1 (capacidad C₁ = 4 L)</text>')
    lines.append('  <text x="24" y="270" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="600" fill="#334155" transform="rotate(-90 24 270)">Litros en Jarra 2 (C₂ = 3 L)</text>')

    # Aristas del grafo (solo aristas no triviales u != v)
    aristas_unicas: dict[tuple[tuple[int, int], tuple[int, int]], list[str]] = {}
    for u in sorted(visitados):
        for acc, v in transiciones_jarrones(u, 4, 3):
            if u != v and v in visitados:
                aristas_unicas.setdefault((u, v), []).append(acc)

    # Primero aristas normales
    for (u, v), accs in aristas_unicas.items():
        if (u, v) in aristas_camino:
            continue
        x1, y1 = pos(u)
        x2, y2 = pos(v)
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist == 0:
            continue
        r = 25
        sx, sy = x1 + dx / dist * r, y1 + dy / dist * r
        ex, ey = x2 - dx / dist * (r + 4), y2 - dy / dist * (r + 4)
        # Pequeña curvatura si existe la arista inversa
        if (v, u) in aristas_unicas:
            nx, ny = -dy / dist * 12, dx / dist * 12
            mx, my = (sx + ex) / 2 + nx, (sy + ey) / 2 + ny
            lines.append(
                f'  <path d="M {sx:.1f} {sy:.1f} Q {mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="#cbd5e1" stroke-width="1.2" marker-end="url(#arrow-gray)"/>'
            )
        else:
            lines.append(
                f'  <line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="#cbd5e1" stroke-width="1.2" marker-end="url(#arrow-gray)"/>'
            )

    # Luego aristas del camino óptimo BFS en verde con etiquetas
    for i in range(len(camino) - 1):
        u = camino[i][1]
        acc, v = camino[i + 1]
        x1, y1 = pos(u)
        x2, y2 = pos(v)
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        r = 25
        sx, sy = x1 + dx / dist * r, y1 + dy / dist * r
        ex, ey = x2 - dx / dist * (r + 5), y2 - dy / dist * (r + 5)
        nx, ny = -dy / dist * 16, dx / dist * 16
        mx, my = (sx + ex) / 2 + nx, (sy + ey) / 2 + ny
        lines.append(
            f'  <path d="M {sx:.1f} {sy:.1f} Q {mx:.1f} {my:.1f} {ex:.1f} {ey:.1f}" fill="none" stroke="#15803d" stroke-width="3" marker-end="url(#arrow-green)"/>'
        )
        lx, ly = (sx + ex) / 2 + nx * 1.15, (sy + ey) / 2 + ny * 1.15
        lines.append(
            f'  <rect x="{lx - 22:.1f}" y="{ly - 10:.1f}" width="44" height="17" rx="4" fill="#dcfce7" stroke="#15803d" stroke-width="1"/>'
        )
        lines.append(
            f'  <text x="{lx:.1f}" y="{ly + 2:.1f}" text-anchor="middle" font-family="Consolas, monospace" font-size="10" font-weight="700" fill="#14532d">{i + 1}:{acc}</text>'
        )

    # Nodos
    for st in sorted(visitados):
        cx, cy = pos(st)
        es_meta = st[0] == 2 or st[1] == 2
        es_inicio = st == (0, 0)
        en_camino = st in estados_camino
        fill = "#dcfce7" if es_meta else ("#dbeafe" if es_inicio else ("#f0fdf4" if en_camino else "#f8fafc"))
        stroke = "#15803d" if es_meta else ("#1d4ed8" if es_inicio else ("#16a34a" if en_camino else "#64748b"))
        sw = "2.6" if (es_meta or es_inicio or en_camino) else "1.6"
        lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="23" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
        if es_meta:
            lines.append(f'  <circle cx="{cx:.1f}" cy="{cy:.1f}" r="18.5" fill="none" stroke="{stroke}" stroke-width="1.5"/>')
        lines.append(
            f'  <text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" font-family="Consolas, monospace" font-size="12" font-weight="700" fill="#0f172a">({st[0]},{st[1]})</text>'
        )

    # Leyenda inferior
    lines.append('  <circle cx="95" cy="482" r="7" fill="#dbeafe" stroke="#1d4ed8" stroke-width="2"/>')
    lines.append('  <text x="108" y="486" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">Estado inicial (0,0)</text>')
    lines.append('  <circle cx="265" cy="482" r="7" fill="#dcfce7" stroke="#15803d" stroke-width="2"/>')
    lines.append('  <circle cx="265" cy="482" r="4.5" fill="none" stroke="#15803d" stroke-width="1.2"/>')
    lines.append('  <text x="278" y="486" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">Estados de aceptación (x=2 o y=2)</text>')
    lines.append('  <line x1="510" y1="482" x2="545" y2="482" stroke="#15803d" stroke-width="3"/>')
    lines.append('  <text x="553" y="486" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">Ruta mínima BFS (4 transiciones)</text>')

    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def _svg_fases_compilador() -> str:
    """Genera un SVG que relaciona las 6 fases del compilador con los modelos de la Teoría de la Computación."""
    width, height = 920, 560
    fases = [
        ("1. Análisis Léxico", "Flujo de caracteres → Tokens", "Expresiones Regulares y AFD / AFN", "Tipo 3 · Regular · O(n)", "#dbeafe", "#1d4ed8"),
        ("2. Análisis Sintáctico", "Tokens → Árbol de sintaxis (AST)", "Gramáticas Independientes del Contexto (GIC) y ADP", "Tipo 2 · Libre de contexto · O(n)–O(n³)", "#e0e7ff", "#4338ca"),
        ("3. Análisis Semántico", "AST → AST anotado (tipos, alcances)", "Gramáticas con atributos + límite de indecidibilidad", "Propiedades generales: Indecidible (Rice)", "#fef3c7", "#b45309"),
        ("4. Código Intermedio", "AST anotado → IR (TAC / SSA)", "Traducción dirigida por sintaxis y grafos CFG", "Computable / Decidible", "#dcfce7", "#15803d"),
        ("5. Optimización", "IR → IR optimizado", "Flujo de datos + límite de Rice (código muerto, equivalencia)", "Óptimo global: Indecidible → Aproximación segura", "#fee2e2", "#b91c1c"),
        ("6. Generación de Código", "IR → Ensamblador / Código máquina", "Selección de instrucciones + coloración de grafos", "Asignación óptima de registros: NP-completo", "#f3e8ff", "#7e22ce"),
    ]

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        '  <defs>',
        '    <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">',
        '      <path d="M 0 1 L 10 5 L 0 9 z" fill="#334155"/>',
        '    </marker>',
        '  </defs>',
        '  <rect width="100%" height="100%" fill="#ffffff"/>',
        '  <text x="460" y="34" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="18" font-weight="700" fill="#0f172a">Arquitectura de un Compilador y Sustento en la Teoría de la Computación</text>',
        '  <text x="460" y="55" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12" fill="#475569">Fases (Aho et al., 2007, §1.2) ↔ Jerarquía de Chomsky, Autómatas, Complejidad y Teorema de Rice (Hopcroft et al., 2007)</text>',
        '  <text x="200" y="82" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#1e293b">Fases del Compilador</text>',
        '  <text x="640" y="82" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#1e293b">Fundamento Teórico y Límites de Decidibilidad</text>',
    ]

    # Barra transversal izquierda: Tabla de Símbolos / Manejador de Errores
    lines.append('  <rect x="20" y="98" width="46" height="432" rx="8" fill="#f1f5f9" stroke="#64748b" stroke-width="1.5"/>')
    lines.append('  <text x="43" y="314" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="12" font-weight="700" fill="#334155" transform="rotate(-90 43 314)">Tabla de Símbolos y Manejador de Errores</text>')

    y0 = 98
    row_h = 62
    gap = 12
    for idx, (titulo, io_desc, modelo, frontera, fill, stroke) in enumerate(fases):
        y = y0 + idx * (row_h + gap)
        # Caja fase
        lines.append(f'  <rect x="82" y="{y}" width="250" height="{row_h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        lines.append(f'  <text x="207" y="{y + 24}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="13" font-weight="700" fill="#0f172a">{titulo}</text>')
        lines.append(f'  <text x="207" y="{y + 44}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11" fill="#334155">{io_desc}</text>')

        # Conector horizontal fase -> fundamento
        lines.append(f'  <line x1="332" y1="{y + row_h / 2:.1f}" x2="386" y2="{y + row_h / 2:.1f}" stroke="#334155" stroke-width="1.8" stroke-dasharray="4,3" marker-end="url(#arr)"/>')

        # Caja fundamento teórico
        lines.append(f'  <rect x="392" y="{y}" width="504" height="{row_h}" rx="8" fill="#f8fafc" stroke="{stroke}" stroke-width="1.8"/>')
        lines.append(f'  <text x="408" y="{y + 25}" font-family="Segoe UI, Arial, sans-serif" font-size="12.5" font-weight="700" fill="#0f172a">{modelo}</text>')
        lines.append(f'  <text x="408" y="{y + 46}" font-family="Consolas, monospace" font-size="11" fill="{stroke}">{frontera}</text>')

        # Flecha vertical a la siguiente fase
        if idx < len(fases) - 1:
            lines.append(f'  <line x1="207" y1="{y + row_h}" x2="207" y2="{y + row_h + gap - 2}" stroke="#334155" stroke-width="2" marker-end="url(#arr)"/>')

    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def _svg_arbol_derivacion_aritmetica() -> str:
    """Genera un SVG con el árbol de derivación de `id + id * id` en la GIC no ambigua."""
    width, height = 640, 390
    nodes = {
        "E0": (250, 55, "E"),
        "E1": (130, 125, "E"),
        "plus": (250, 125, "+"),
        "T1": (390, 125, "T"),
        "T0": (130, 195, "T"),
        "T2": (300, 195, "T"),
        "mul": (390, 195, "*"),
        "F2": (480, 195, "F"),
        "F0": (130, 265, "F"),
        "F1": (300, 265, "F"),
        "id2": (480, 265, "id"),
        "id0": (130, 335, "id"),
        "id1": (300, 335, "id"),
    }
    edges = [
        ("E0", "E1"), ("E0", "plus"), ("E0", "T1"),
        ("E1", "T0"), ("T0", "F0"), ("F0", "id0"),
        ("T1", "T2"), ("T1", "mul"), ("T1", "F2"),
        ("T2", "F1"), ("F1", "id1"), ("F2", "id2"),
    ]
    terminales = {"plus", "mul", "id0", "id1", "id2"}

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}">',
        '  <rect width="100%" height="100%" fill="#ffffff"/>',
        '  <text x="320" y="26" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="16" font-weight="700" fill="#0f172a">Árbol de derivación para id + id * id (GIC no ambigua)</text>',
    ]
    for u, v in edges:
        x1, y1, _ = nodes[u]
        x2, y2, _ = nodes[v]
        lines.append(f'  <line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#475569" stroke-width="2"/>')

    for k, (x, y, lbl) in nodes.items():
        if k in terminales:
            lines.append(f'  <rect x="{x - 22}" y="{y - 16}" width="44" height="32" rx="6" fill="#dcfce7" stroke="#15803d" stroke-width="2"/>')
            lines.append(f'  <text x="{x}" y="{y + 5}" text-anchor="middle" font-family="Consolas, monospace" font-size="13" font-weight="700" fill="#14532d">{lbl}</text>')
        else:
            lines.append(f'  <circle cx="{x}" cy="{y}" r="20" fill="#dbeafe" stroke="#1d4ed8" stroke-width="2"/>')
            lines.append(f'  <text x="{x}" y="{y + 5}" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="14" font-weight="700" fill="#1e3a8a">{lbl}</text>')

    lines.append('  <text x="320" y="376" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="11.5" fill="#475569">La multiplicación (*) queda en un subárbol inferior a la suma (+), garantizando precedencia: id + (id * id)</text>')
    lines.append('</svg>')
    return "\n".join(lines) + "\n"


def generar_diagramas_practica10(destino: Path | None = None) -> list[Path]:
    """Genera los diagramas vectoriales SVG de soporte para la Práctica 10."""
    out_dir = destino or DIR_EVIDENCIAS_P10
    out_dir.mkdir(parents=True, exist_ok=True)
    archivos = {
        out_dir / "01_grafo_jarrones_4_3_meta2.svg": _svg_grafo_jarrones_4_3(),
        out_dir / "02_fases_compilador_y_teoria.svg": _svg_fases_compilador(),
        out_dir / "03_arbol_derivacion_aritmetica.svg": _svg_arbol_derivacion_aritmetica(),
    }
    for ruta, contenido in archivos.items():
        ruta.write_text(contenido, encoding="utf-8")
    return list(archivos.keys())


if __name__ == "__main__":
    rutas = generar_diagramas_practica10()
    for r in rutas:
        print(f"Generado: {r}")
