"""Módulo `visualizacion.py`: Cálculo puro de layout, geometría y simulación gráfica de autómatas.

Este módulo mantiene estrictamente separado el cálculo geométrico y lógico del dibujo en Flet
(Práctica 5, Ejercicio 3.3), por lo que no importa Flet ni bibliotecas externas de grafos:
- Cálculo propio de posiciones iniciales (`calcular_posiciones_iniciales`) mediante capas BFS
  desde el estado inicial q0, disposición en rejilla/serpentín adaptativa y resolución
  determinista de colisiones que garantiza posiciones únicas y sin encimamiento.
- Reubicación manual de estados (`reubicar_estado`) y detección de estado bajo el cursor
  (`encontrar_estado_en_punto`) para soportar arrastre interactivo sobre el lienzo.
- Construcción completa de la escena (`construir_escena_automata`): nodos, flecha de estado
  inicial, doble círculo de aceptación, agrupación de etiquetas sobre un mismo par (u, v),
  ciclos sobre el mismo estado (curvas Bézier cúbicas orientadas al sector angular libre) y
  transiciones en ambos sentidos (curvas Bézier cuadráticas separadas en lados opuestos) sin
  encimamiento de curvas ni etiquetas.
- Recorrido visual paso a paso (`calcular_recorrido_visual` y `ControladorSimulacionGrafica`)
  sincronizado con `AutomataFinito.simular` para avanzar y retroceder símbolo por símbolo,
  resaltar el estado actual o el conjunto de estados activos en AFN/AFN-λ, resaltar las
  transiciones directas y λ utilizadas, mostrar la parte ya leída de la cadena y el veredicto
  final (aceptación o rechazo).
- Exportación pura a SVG (`exportar_escena_svg`) a partir de la misma escena calculada para
  generar evidencias vectoriales exactas sin herramientas externas.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from html import escape as html_escape
import math

try:
    from automata import AutomataFinito, ResultadoSimulacion
    from pda import (
        CRITERIO_PILA_VACIA,
        AutomataPila,
        ResultadoSimulacionPila,
        mostrar_simbolo_pda,
    )
    from turing import (
        VEREDICTO_ACEPTADA,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        MaquinaTuring,
        PasoSimulacionMT,
    )
except ImportError:  # pragma: no cover
    from src.automata import AutomataFinito, ResultadoSimulacion
    from src.pda import (
        CRITERIO_PILA_VACIA,
        AutomataPila,
        ResultadoSimulacionPila,
        mostrar_simbolo_pda,
    )
    from src.turing import (
        VEREDICTO_ACEPTADA,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        MaquinaTuring,
        PasoSimulacionMT,
    )


ANCHO_LIENZO_DEFECTO = 860.0
ALTO_LIENZO_DEFECTO = 430.0
RADIO_ESTADO_DEFECTO = 26.0
MARGEN_IZQ_DEFECTO = 86.0
MARGEN_DER_DEFECTO = 64.0
MARGEN_VERT_DEFECTO = 68.0


@dataclass(frozen=True)
class PosicionEstado:
    """Coordenadas y metadatos visuales de un estado en el lienzo."""

    estado: str
    x: float
    y: float
    radio: float
    es_inicial: bool
    es_aceptacion: bool
    etiqueta_corta: str = ""


@dataclass(frozen=True)
class FlechaInicial:
    """Geometría de la flecha entrante que señala el estado inicial q0."""

    inicio: tuple[float, float]
    fin: tuple[float, float]
    punta: tuple[tuple[float, float], tuple[float, float], tuple[float, float]]


@dataclass(frozen=True)
class GeometriaArista:
    """Geometría completa de una transición agrupada (u -> v) sin encimamiento."""

    origen: str
    destino: str
    simbolos: tuple[str, ...]
    etiqueta: str
    tipo: str  # "recta" | "curva" | "ciclo"
    inicio: tuple[float, float]
    fin: tuple[float, float]
    control1: tuple[float, float]
    control2: tuple[float, float] | None
    punta_flecha: tuple[tuple[float, float], tuple[float, float], tuple[float, float]]
    pos_etiqueta: tuple[float, float]
    es_bidireccional: bool = False


@dataclass(frozen=True)
class EscenaAutomata:
    """Escena geométrica completa lista para renderizarse en Flet Canvas o SVG."""

    ancho: float
    alto: float
    radio_estado: float
    tipo_automata: str
    estado_inicial: str
    estados_aceptacion: tuple[str, ...]
    nodos: dict[str, PosicionEstado]
    aristas: list[GeometriaArista]
    flecha_inicial: FlechaInicial | None


@dataclass(frozen=True)
class EstadoVisualSimulacion:
    """Instantánea visual de un paso individual durante la simulación gráfica."""

    indice_paso: int
    total_pasos: int
    simbolo_actual: str
    cadena_completa: str
    cadena_leida: str
    cadena_restante: str
    estados_origen: list[str]
    estados_antes_lambda: list[str]
    estados_activos: list[str]
    aristas_activas: list[tuple[str, str]]
    aristas_lambda_activas: list[tuple[str, str]]
    transiciones_resaltadas: list[tuple[str, str, str]]
    es_ultimo_paso: bool
    aceptada: bool | None
    veredicto_texto: str
    detalle_paso: str


@dataclass
class RecorridoVisualSimulacion:
    """Secuencia completa de pasos visuales sincronizada con el simulador del núcleo."""

    automata: AutomataFinito
    cadena: str
    resultado_simulador: ResultadoSimulacion
    pasos_visuales: list[EstadoVisualSimulacion]
    aceptada: bool
    estados_finales_alcanzados: list[str]


@dataclass
class ControladorSimulacionGrafica:
    """Controlador puro para navegar hacia adelante y hacia atrás por una simulación gráfica."""

    recorrido: RecorridoVisualSimulacion
    indice_actual: int = 0

    def paso_actual(self) -> EstadoVisualSimulacion:
        """Devuelve la instantánea visual del paso actual."""
        return self.recorrido.pasos_visuales[self.indice_actual]

    def puede_retroceder(self) -> bool:
        return self.indice_actual > 0

    def puede_avanzar(self) -> bool:
        return self.indice_actual < len(self.recorrido.pasos_visuales) - 1

    def avanzar(self) -> EstadoVisualSimulacion:
        if self.puede_avanzar():
            self.indice_actual += 1
        return self.paso_actual()

    def retroceder(self) -> EstadoVisualSimulacion:
        if self.puede_retroceder():
            self.indice_actual -= 1
        return self.paso_actual()

    def ir_inicio(self) -> EstadoVisualSimulacion:
        self.indice_actual = 0
        return self.paso_actual()

    def ir_final(self) -> EstadoVisualSimulacion:
        self.indice_actual = max(0, len(self.recorrido.pasos_visuales) - 1)
        return self.paso_actual()

    def ir_a(self, indice: int) -> EstadoVisualSimulacion:
        max_idx = max(0, len(self.recorrido.pasos_visuales) - 1)
        self.indice_actual = max(0, min(indice, max_idx))
        return self.paso_actual()


# =============================================================================
# 1. PROCEDIMIENTO PROPIO DE POSICIONAMIENTO INICIAL Y REUBICACIÓN DE ESTADOS
# =============================================================================

def _calcular_radio_adaptativo(num_estados: int, ancho: float, alto: float, radio_base: float) -> float:
    """Ajusta suavemente el radio de los nodos cuando el autómata tiene muchos estados."""
    if num_estados <= 8:
        return radio_base
    if num_estados <= 14:
        return max(20.0, radio_base - 3.0)
    if num_estados <= 24:
        return max(17.0, radio_base - 6.0)
    area_por_nodo = (ancho * alto) / max(1, num_estados)
    radio_est = math.sqrt(area_por_nodo) * 0.16
    return max(14.0, min(radio_base - 8.0, radio_est))


def _capas_bfs_desde_inicial(automata: AutomataFinito) -> list[list[str]]:
    """Agrupa los estados por su distancia mínima (BFS) desde q0; inaccesibles al final."""
    if not automata.estados:
        return []

    adyacencia: dict[str, list[str]] = {q: [] for q in automata.estados}
    for (u, _sym), destinos in automata.transiciones.items():
        if u not in adyacencia:
            continue
        for v in destinos:
            if v in adyacencia and v != u and v not in adyacencia[u]:
                adyacencia[u].append(v)

    inicio = automata.inicial if automata.inicial in automata.estados else automata.estados[0]
    niveles: dict[str, int] = {inicio: 0}
    cola: deque[str] = deque([inicio])

    while cola:
        u = cola.popleft()
        for v in adyacencia[u]:
            if v not in niveles:
                niveles[v] = niveles[u] + 1
                cola.append(v)

    max_nivel = max(niveles.values()) if niveles else 0
    inaccesibles = [q for q in automata.estados if q not in niveles]
    if inaccesibles:
        nivel_inacc = max_nivel + 1
        for q in inaccesibles:
            niveles[q] = nivel_inacc

    por_nivel: dict[int, list[str]] = {}
    for q in automata.estados:
        por_nivel.setdefault(niveles[q], []).append(q)

    return [por_nivel[k] for k in sorted(por_nivel)]


def _acotar_coordenada(
    x: float,
    y: float,
    ancho: float,
    alto: float,
    radio: float,
    margen_izq: float = MARGEN_IZQ_DEFECTO,
    margen_der: float = MARGEN_DER_DEFECTO,
    margen_vert: float = MARGEN_VERT_DEFECTO,
) -> tuple[float, float]:
    """Acota una posición dentro del área útil del lienzo."""
    min_x = min(max(radio + 24.0, margen_izq * 0.6), ancho * 0.45)
    max_x = max(min_x + 1.0, ancho - max(radio + 18.0, margen_der * 0.6))
    min_y = min(max(radio + 26.0, margen_vert * 0.65), alto * 0.45)
    max_y = max(min_y + 1.0, alto - max(radio + 22.0, margen_vert * 0.65))
    return (max(min_x, min(x, max_x)), max(min_y, min(y, max_y)))


def _resolver_colisiones(
    posiciones: dict[str, tuple[float, float]],
    orden_estados: list[str],
    ancho: float,
    alto: float,
    radio: float,
) -> dict[str, tuple[float, float]]:
    """Separa deterministamente cualquier par de estados cercanos o coincidentes."""
    n = len(orden_estados)
    if n <= 1:
        return dict(posiciones)

    coords = {q: [float(posiciones[q][0]), float(posiciones[q][1])] for q in orden_estados}
    dist_min = max(radio * 2.55, min(radio * 3.1, math.sqrt((ancho * alto) / max(1, n)) * 0.52))

    for iteracion in range(45):
        hubo_ajuste = False
        for i in range(n):
            u = orden_estados[i]
            for j in range(i + 1, n):
                v = orden_estados[j]
                dx = coords[v][0] - coords[u][0]
                dy = coords[v][1] - coords[u][1]
                dist = math.hypot(dx, dy)
                if dist < 1e-6:
                    # Desempate determinista por ángulo único según índices
                    ang = ((i * 7 + j * 13 + iteracion) % 360) * (math.pi / 180.0)
                    dx = math.cos(ang)
                    dy = math.sin(ang)
                    dist = 1.0
                if dist < dist_min:
                    empuje = (dist_min - dist) * 0.52
                    ux = dx / dist
                    uy = dy / dist
                    coords[u][0] -= ux * empuje
                    coords[u][1] -= uy * empuje
                    coords[v][0] += ux * empuje
                    coords[v][1] += uy * empuje
                    hubo_ajuste = True

        for q in orden_estados:
            cx, cy = _acotar_coordenada(coords[q][0], coords[q][1], ancho, alto, radio)
            coords[q][0] = cx
            coords[q][1] = cy

        if not hubo_ajuste:
            break

    # Garantía final estricta de unicidad exacta de tuplas (x, y) redondeadas
    usadas: set[tuple[float, float]] = set()
    resultado: dict[str, tuple[float, float]] = {}
    for idx, q in enumerate(orden_estados):
        x = round(coords[q][0], 2)
        y = round(coords[q][1], 2)
        paso = 0
        while (x, y) in usadas:
            paso += 1
            ang = (idx * 1.1 + paso * 0.7)
            x_raw = coords[q][0] + (radio * 0.4 + paso * 4.0) * math.cos(ang)
            y_raw = coords[q][1] + (radio * 0.4 + paso * 4.0) * math.sin(ang)
            cx, cy = _acotar_coordenada(x_raw, y_raw, ancho, alto, radio)
            x, y = round(cx, 2), round(cy, 2)
        usadas.add((x, y))
        resultado[q] = (x, y)
    return resultado


def calcular_posiciones_iniciales(
    automata: AutomataFinito,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
    radio: float = RADIO_ESTADO_DEFECTO,
) -> dict[str, tuple[float, float]]:
    """Calcula posiciones iniciales únicas para los estados con un algoritmo propio.

    Estrategia propia:
    1. Descomposición por capas BFS desde el estado inicial q0 (inaccesibles en capa final).
    2. Si el grafo es compacto (<= 6 capas y <= 14 estados), distribución por columnas BFS
       con escalonamiento vertical y ligero desplazamiento horizontal para evitar que aristas
       internas de una misma capa atraviesen nodos intermedios.
    3. Si el grafo es largo o grande (> 6 capas o > 14 estados), distribución ordenada por
       filas en serpentín (boustrophedon) siguiendo el orden BFS de descubrimiento, manteniendo
       la dirección visual natural izquierda→derecha y derecha→izquierda.
    4. Fase de relajación anti-colisión determinista que garantiza que cada estado reciba una
       posición única dentro del lienzo.
    """
    estados = list(automata.estados)
    n = len(estados)
    if n == 0:
        return {}

    radio_eff = _calcular_radio_adaptativo(n, ancho, alto, radio)
    if n == 1:
        return {estados[0]: (round(ancho * 0.5, 2), round(alto * 0.5, 2))}

    capas = _capas_bfs_desde_inicial(automata)
    orden_bfs = [q for capa in capas for q in capa]
    x_izq = max(MARGEN_IZQ_DEFECTO, radio_eff + 54.0)
    x_der = max(x_izq + 60.0, ancho - max(MARGEN_DER_DEFECTO, radio_eff + 34.0))
    y_sup = max(MARGEN_VERT_DEFECTO, radio_eff + 44.0)
    y_inf = max(y_sup + 60.0, alto - max(MARGEN_VERT_DEFECTO, radio_eff + 38.0))

    posiciones: dict[str, tuple[float, float]] = {}

    usar_serpentin = len(capas) > 6 or n > 14 or max(len(c) for c in capas) > 5
    if not usar_serpentin:
        num_capas = len(capas)
        paso_x = (x_der - x_izq) / max(1, num_capas - 1) if num_capas > 1 else 0.0
        for idx_capa, capa in enumerate(capas):
            x_base = (ancho * 0.5) if num_capas == 1 else (x_izq + idx_capa * paso_x)
            m = len(capa)
            for j, q in enumerate(capa):
                if m == 1:
                    y_q = (y_sup + y_inf) * 0.5
                    # Pequeña curva vertical si hay 3+ capas en línea recta para mejorar legibilidad
                    if num_capas >= 4 and idx_capa % 2 == 1:
                        y_q -= min(24.0, (y_inf - y_sup) * 0.08)
                    x_q = x_base
                else:
                    frac = j / (m - 1)
                    y_q = y_sup + frac * (y_inf - y_sup)
                    # Ligero escalonamiento horizontal en capas de 3+ nodos
                    despl_x = 0.0
                    if m >= 3:
                        despl_x = (16.0 if j % 2 == 1 else -12.0) * min(1.0, paso_x / 140.0 if paso_x > 0 else 0.5)
                    x_q = x_base + despl_x
                posiciones[q] = (x_q, y_q)
    else:
        # Serpentín ordenado por descubrimiento BFS
        cols = max(3, min(7, math.ceil(math.sqrt(n * (ancho / max(1.0, alto))))))
        filas = math.ceil(n / cols)
        paso_x = (x_der - x_izq) / max(1, cols - 1) if cols > 1 else 0.0
        paso_y = (y_inf - y_sup) / max(1, filas - 1) if filas > 1 else 0.0
        for idx, q in enumerate(orden_bfs):
            fila = idx // cols
            col_en_fila = idx % cols
            col = col_en_fila if fila % 2 == 0 else (cols - 1 - col_en_fila)
            x_q = (ancho * 0.5) if cols == 1 else (x_izq + col * paso_x)
            y_q = (alto * 0.5) if filas == 1 else (y_sup + fila * paso_y)
            posiciones[q] = (x_q, y_q)

    return _resolver_colisiones(posiciones, estados, ancho, alto, radio_eff)


def reubicar_estado(
    posiciones: dict[str, tuple[float, float]],
    estado: str,
    nueva_x: float,
    nueva_y: float,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
    radio: float = RADIO_ESTADO_DEFECTO,
) -> dict[str, tuple[float, float]]:
    """Devuelve un nuevo diccionario de posiciones con `estado` reubicado dentro del lienzo."""
    actualizadas = dict(posiciones)
    if estado not in actualizadas:
        return actualizadas
    cx, cy = _acotar_coordenada(
        nueva_x,
        nueva_y,
        ancho,
        alto,
        radio,
        margen_izq=radio + 14.0,
        margen_der=radio + 14.0,
        margen_vert=radio + 14.0,
    )
    actualizadas[estado] = (round(cx, 2), round(cy, 2))
    return actualizadas


def encontrar_estado_en_punto(
    posiciones: dict[str, tuple[float, float]],
    px: float,
    py: float,
    radio: float = RADIO_ESTADO_DEFECTO,
    tolerancia: float = 8.0,
) -> str | None:
    """Identifica qué estado se encuentra bajo el punto (px, py) al iniciar un arrastre."""
    mejor_estado: str | None = None
    mejor_dist = radio + tolerancia
    for estado, (cx, cy) in posiciones.items():
        d = math.hypot(px - cx, py - cy)
        if d <= mejor_dist:
            mejor_dist = d
            mejor_estado = estado
    return mejor_estado


# =============================================================================
# 2. GEOMETRÍA DE ARISTAS, CICLOS, FLECHAS Y ESCENA COMPLETA
# =============================================================================

def _triangulo_flecha(
    punta_x: float,
    punta_y: float,
    dir_x: float,
    dir_y: float,
    largo: float = 11.0,
    ancho_medio: float = 5.2,
) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Calcula los tres vértices de una punta de flecha orientada según (dir_x, dir_y)."""
    norma = math.hypot(dir_x, dir_y)
    if norma < 1e-6:
        ux, uy = 1.0, 0.0
    else:
        ux, uy = dir_x / norma, dir_y / norma
    nx, ny = -uy, ux
    base_x = punta_x - ux * largo
    base_y = punta_y - uy * largo
    p1 = (round(punta_x, 2), round(punta_y, 2))
    p2 = (round(base_x + nx * ancho_medio, 2), round(base_y + ny * ancho_medio, 2))
    p3 = (round(base_x - nx * ancho_medio, 2), round(base_y - ny * ancho_medio, 2))
    return (p1, p2, p3)


def _distancia_punto_segmento(
    px: float, py: float, ax: float, ay: float, bx: float, by: float
) -> float:
    """Distancia euclidiana entre un punto P y el segmento AB."""
    abx, aby = bx - ax, by - ay
    denom = abx * abx + aby * aby
    if denom < 1e-9:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / denom))
    proj_x = ax + t * abx
    proj_y = ay + t * aby
    return math.hypot(px - proj_x, py - proj_y)


def _elegir_angulo_ciclo(
    estado: str,
    posiciones: dict[str, tuple[float, float]],
    aristas_agrupadas: dict[tuple[str, str], list[str]],
    es_inicial: bool,
    ancho: float,
    alto: float,
    radio: float,
) -> float:
    """Elige el sector angular más despejado alrededor de `estado` sin salirse de los bordes."""
    ux, uy = posiciones[estado]
    angulos_ocupados: list[float] = []
    if es_inicial:
        angulos_ocupados.append(math.pi)  # Flecha inicial entra por la izquierda

    for (a, b) in aristas_agrupadas:
        if a == b:
            continue
        if a == estado and b in posiciones:
            vx, vy = posiciones[b]
            angulos_ocupados.append(math.atan2(vy - uy, vx - ux))
        elif b == estado and a in posiciones:
            vx, vy = posiciones[a]
            angulos_ocupados.append(math.atan2(vy - uy, vx - ux))

    # Preferencia natural: arriba (-pi/2) o abajo (pi/2) antes que laterales
    candidatos = [
        -math.pi / 2.0,
        math.pi / 2.0,
        -math.pi / 4.0,
        -3.0 * math.pi / 4.0,
        math.pi / 4.0,
        3.0 * math.pi / 4.0,
        0.0,
        math.pi,
    ]

    def dist_ang(a1: float, a2: float) -> float:
        diff = abs(a1 - a2) % (2.0 * math.pi)
        return min(diff, 2.0 * math.pi - diff)

    alcance_et = radio * 2.55 + 18.0
    mejor_ang = candidatos[0]
    mejor_puntaje = -1e9
    for idx_c, cand in enumerate(candidatos):
        holgura = min((dist_ang(cand, oc) for oc in angulos_ocupados), default=math.pi)
        # Preferencia ligera por arriba/abajo frente a izquierda/derecha
        bono = 0.25 if idx_c < 2 else (0.05 if idx_c < 6 else -0.35)
        puntaje = holgura + bono

        # Penalización fuerte si el ápice del lazo o su etiqueta se acerca a cualquier borde
        ex = ux + alcance_et * math.cos(cand)
        ey = uy + alcance_et * math.sin(cand)
        margen_x = 26.0
        margen_y = 20.0
        if ex < margen_x:
            puntaje -= 4.0 + (margen_x - ex) * 0.05
        if ex > ancho - margen_x:
            puntaje -= 4.0 + (ex - (ancho - margen_x)) * 0.05
        if ey < margen_y:
            puntaje -= 4.0 + (margen_y - ey) * 0.05
        if ey > alto - margen_y:
            puntaje -= 4.0 + (ey - (alto - margen_y)) * 0.05

        if puntaje > mejor_puntaje + 1e-6:
            mejor_puntaje = puntaje
            mejor_ang = cand
    return mejor_ang


def _ajustar_etiqueta_sin_colision(
    lx: float,
    ly: float,
    nodos: dict[str, PosicionEstado],
    ancho: float,
    alto: float,
    etiqueta: str,
    etiquetas_previas: list[tuple[float, float]] | None = None,
) -> tuple[float, float]:
    """Separa una etiqueta (simple o multilínea) de círculos, de otras etiquetas y de los bordes."""
    lineas = etiqueta.splitlines() or [etiqueta]
    max_chars = max(len(ln) for ln in lineas)
    half_w = max(14.0, min(92.0, max_chars * 3.8 + 8.0))
    half_h = max(12.0, len(lineas) * 7.8 + 5.0)
    x, y = lx, ly
    previas = etiquetas_previas or []
    for _ in range(5):
        for nodo in nodos.values():
            dx = x - nodo.x
            dy = y - nodo.y
            dist = math.hypot(dx, dy)
            min_dist = nodo.radio + max(18.0, half_h + 6.0)
            if dist < min_dist:
                if dist < 1e-3:
                    dx, dy, dist = 0.0, -1.0, 1.0
                empuje = min_dist - dist + 2.0
                x += (dx / dist) * empuje
                y += (dy / dist) * empuje
        for px, py in previas:
            dx = x - px
            dy = y - py
            if abs(dx) < max(30.0, half_w) and abs(dy) < max(22.0, half_h * 1.6):
                # Desplazar verticalmente hacia el lado con más espacio libre
                paso_v = max(22.0, half_h * 1.6)
                y += -paso_v if (y <= py and y > half_h + 30.0) or (y > alto - half_h - 30.0) else paso_v
        x = max(half_w + 6.0, min(x, ancho - half_w - 6.0))
        y = max(half_h + 6.0, min(y, alto - half_h - 6.0))
    return (round(x, 2), round(y, 2))


def mapa_etiquetas_cortas(escena: EscenaAutomata) -> list[tuple[str, str]]:
    """Devuelve pares (etiqueta_corta, nombre_completo) solo para estados abreviados."""
    return [
        (nodo.etiqueta_corta, nodo.estado)
        for nodo in escena.nodos.values()
        if nodo.etiqueta_corta and nodo.etiqueta_corta != nodo.estado
    ]


def _comprimir_rangos_chars(chars: list[str], min_rango: int = 4) -> list[str]:
    """Agrupa caracteres consecutivos en rangos 'a-z' / '0-9' si la racha >= min_rango."""
    if not chars:
        return []
    ordenados = sorted(set(chars))
    grupos: list[str] = []
    ini = prev = ordenados[0]
    for ch in ordenados[1:]:
        if ord(ch) == ord(prev) + 1:
            prev = ch
        else:
            largo = ord(prev) - ord(ini) + 1
            if largo >= min_rango:
                grupos.append(f"{ini}-{prev}")
            else:
                grupos.extend(chr(c) for c in range(ord(ini), ord(prev) + 1))
            ini = prev = ch
    largo = ord(prev) - ord(ini) + 1
    if largo >= min_rango:
        grupos.append(f"{ini}-{prev}")
    else:
        grupos.extend(chr(c) for c in range(ord(ini), ord(prev) + 1))
    return grupos


def formatear_etiqueta_simbolos(simbolos: list[str], max_largo: int = 20) -> str:
    """Formatea los símbolos de una transición de forma compacta (ej. 'a-z, 0-9, _') sin desbordar."""
    if len(simbolos) <= 4:
        return ", ".join(simbolos)

    tiene_lambda = False
    minus: list[str] = []
    mayus: list[str] = []
    digitos: list[str] = []
    otros: list[str] = []

    for sym in simbolos:
        if sym == "λ" or sym == "":
            tiene_lambda = True
        elif len(sym) == 1 and "a" <= sym <= "z":
            minus.append(sym)
        elif len(sym) == 1 and "A" <= sym <= "Z":
            mayus.append(sym)
        elif len(sym) == 1 and "0" <= sym <= "9":
            digitos.append(sym)
        else:
            et = "' '" if sym == " " else sym
            if et not in otros:
                otros.append(et)

    partes: list[str] = []
    partes.extend(_comprimir_rangos_chars(minus, min_rango=4))
    partes.extend(_comprimir_rangos_chars(mayus, min_rango=4))
    partes.extend(_comprimir_rangos_chars(digitos, min_rango=4))
    partes.extend(otros)
    if tiene_lambda:
        partes.append("λ")

    etiqueta = ", ".join(partes)
    if len(etiqueta) > max_largo:
        recortadas: list[str] = []
        usado = 0
        restantes = 0
        for idx, p in enumerate(partes):
            extra = len(p) + (2 if recortadas else 0)
            if usado + extra <= max_largo - 4 or not recortadas:
                recortadas.append(p)
                usado += extra
            else:
                restantes = len(partes) - idx
                break
        if restantes > 0:
            etiqueta = ", ".join(recortadas) + f", +{restantes}"
    return etiqueta


def agrupar_transiciones(automata: AutomataFinito) -> dict[tuple[str, str], list[str]]:
    """Agrupa las transiciones por par (origen, destino) manteniendo orden determinista."""
    agrupadas: dict[tuple[str, str], list[str]] = {}
    for (u, sym), destinos in automata.transiciones.items():
        if u not in automata.estados:
            continue
        etiqueta_sym = "λ" if sym == "" else sym
        for v in destinos:
            if v not in automata.estados:
                continue
            lista = agrupadas.setdefault((u, v), [])
            if etiqueta_sym not in lista:
                lista.append(etiqueta_sym)
    return agrupadas


def construir_escena_automata(
    automata: AutomataFinito,
    posiciones: dict[str, tuple[float, float]] | None = None,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
    radio: float = RADIO_ESTADO_DEFECTO,
) -> EscenaAutomata:
    """Calcula toda la geometría del autómata sin acoplarse a ninguna librería gráfica."""
    radio_eff = _calcular_radio_adaptativo(len(automata.estados), ancho, alto, radio)
    if posiciones is None:
        pos = calcular_posiciones_iniciales(automata, ancho=ancho, alto=alto, radio=radio_eff)
    else:
        pos_base = calcular_posiciones_iniciales(automata, ancho=ancho, alto=alto, radio=radio_eff)
        pos = {q: posiciones.get(q, pos_base[q]) for q in automata.estados}

    hay_nombres_largos = any(len(q) > 6 for q in automata.estados)
    nodos: dict[str, PosicionEstado] = {}
    usadas_cortas: set[str] = set()
    contador_corto = 0
    for q in automata.estados:
        x, y = pos[q]
        es_subconjunto_largo = len(q) > 6 or (hay_nombres_largos and q.startswith("{") and q.endswith("}"))
        if not es_subconjunto_largo:
            corta = q
        else:
            while f"S{contador_corto}" in usadas_cortas or f"S{contador_corto}" in automata.estados:
                contador_corto += 1
            corta = f"S{contador_corto}"
            contador_corto += 1
        usadas_cortas.add(corta)
        nodos[q] = PosicionEstado(
            estado=q,
            x=round(x, 2),
            y=round(y, 2),
            radio=round(radio_eff, 2),
            es_inicial=(q == automata.inicial),
            es_aceptacion=(q in automata.aceptacion),
            etiqueta_corta=corta,
        )

    flecha_ini: FlechaInicial | None = None
    if automata.inicial in nodos:
        n_ini = nodos[automata.inicial]
        fin_x = n_ini.x - n_ini.radio - 2.0
        fin_y = n_ini.y
        ini_x = max(12.0, fin_x - 38.0)
        ini_y = fin_y
        if fin_x - ini_x < 16.0:
            # Si q0 fue arrastrado pegado al borde izquierdo, entrar desde arriba-izquierda
            ini_x = max(8.0, n_ini.x - n_ini.radio - 14.0)
            ini_y = max(8.0, n_ini.y - n_ini.radio - 22.0)
            dx_i = n_ini.x - ini_x
            dy_i = n_ini.y - ini_y
            dist_i = max(1.0, math.hypot(dx_i, dy_i))
            fin_x = n_ini.x - (dx_i / dist_i) * (n_ini.radio + 2.0)
            fin_y = n_ini.y - (dy_i / dist_i) * (n_ini.radio + 2.0)
        punta_ini = _triangulo_flecha(fin_x, fin_y, fin_x - ini_x, fin_y - ini_y, largo=11.0, ancho_medio=5.5)
        flecha_ini = FlechaInicial(
            inicio=(round(ini_x, 2), round(ini_y, 2)),
            fin=(round(fin_x, 2), round(fin_y, 2)),
            punta=punta_ini,
        )

    agrupadas = agrupar_transiciones(automata)
    aristas: list[GeometriaArista] = []
    etiquetas_colocadas: list[tuple[float, float]] = []

    for (u, v), simbolos in agrupadas.items():
        etiqueta = formatear_etiqueta_simbolos(simbolos)
        nu = nodos[u]
        nv = nodos[v]

        if u == v:
            # Ciclo sobre un mismo estado: curva Bézier cúbica orientada al sector libre
            ang = _elegir_angulo_ciclo(u, pos, agrupadas, nu.es_inicial, ancho, alto, nu.radio)
            ang_sal = ang - 0.42
            ang_ent = ang + 0.42
            r = nu.radio

            p0 = (round(nu.x + r * math.cos(ang_sal), 2), round(nu.y + r * math.sin(ang_sal), 2))
            p3 = (
                round(nu.x + (r + 1.5) * math.cos(ang_ent), 2),
                round(nu.y + (r + 1.5) * math.sin(ang_ent), 2),
            )
            alcance = r * 2.7
            p1 = (
                round(nu.x + alcance * math.cos(ang - 0.66), 2),
                round(nu.y + alcance * math.sin(ang - 0.66), 2),
            )
            p2 = (
                round(nu.x + alcance * math.cos(ang + 0.66), 2),
                round(nu.y + alcance * math.sin(ang + 0.66), 2),
            )
            punta = _triangulo_flecha(p3[0], p3[1], p3[0] - p2[0], p3[1] - p2[1], largo=10.0, ancho_medio=4.8)

            # Punto medio de la curva cúbica (t=0.5) desplazado hacia afuera y acotado
            mx = 0.125 * (p0[0] + 3.0 * p1[0] + 3.0 * p2[0] + p3[0])
            my = 0.125 * (p0[1] + 3.0 * p1[1] + 3.0 * p2[1] + p3[1])
            lx, ly = _ajustar_etiqueta_sin_colision(
                mx + 14.0 * math.cos(ang),
                my + 14.0 * math.sin(ang),
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))

            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(simbolos),
                    etiqueta=etiqueta,
                    tipo="ciclo",
                    inicio=p0,
                    fin=p3,
                    control1=p1,
                    control2=p2,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=False,
                )
            )
            continue

        dx = nv.x - nu.x
        dy = nv.y - nu.y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            ux, uy = 1.0, 0.0
            dist = 1.0
        else:
            ux, uy = dx / dist, dy / dist
        # Normal izquierda respecto a la dirección u -> v
        nx, ny = -uy, ux

        es_bidir = (v, u) in agrupadas

        # Verificar si algún tercer nodo bloquea el segmento recto u -> v
        bloqueada = False
        if not es_bidir:
            for w, nw in nodos.items():
                if w == u or w == v:
                    continue
                if _distancia_punto_segmento(nw.x, nw.y, nu.x, nu.y, nv.x, nv.y) < nw.radio * 1.45:
                    bloqueada = True
                    break

        if es_bidir or bloqueada:
            # Curva Bézier cuadrática separada en lados opuestos para pares bidireccionales
            despl_curva = max(36.0, min(74.0, dist * 0.26)) if es_bidir else max(42.0, min(80.0, dist * 0.28))
            mid_x = (nu.x + nv.x) * 0.5
            mid_y = (nu.y + nv.y) * 0.5
            cpx = mid_x + nx * despl_curva
            cpy = mid_y + ny * despl_curva

            # Puntos de salida y llegada exactamente sobre las circunferencias mirando hacia el control
            s_dx, s_dy = cpx - nu.x, cpy - nu.y
            s_norm = max(1e-6, math.hypot(s_dx, s_dy))
            p0 = (round(nu.x + (s_dx / s_norm) * nu.radio, 2), round(nu.y + (s_dy / s_norm) * nu.radio, 2))

            e_dx, e_dy = cpx - nv.x, cpy - nv.y
            e_norm = max(1e-6, math.hypot(e_dx, e_dy))
            p2 = (
                round(nv.x + (e_dx / e_norm) * (nv.radio + 2.0), 2),
                round(nv.y + (e_dy / e_norm) * (nv.radio + 2.0), 2),
            )
            punta = _triangulo_flecha(p2[0], p2[1], p2[0] - cpx, p2[1] - cpy, largo=10.5, ancho_medio=5.0)

            # Punto medio exacto de la Bézier cuadrática (t = 0.5) + pequeño margen hacia afuera
            qx = 0.25 * p0[0] + 0.5 * cpx + 0.25 * p2[0]
            qy = 0.25 * p0[1] + 0.5 * cpy + 0.25 * p2[1]
            lx, ly = _ajustar_etiqueta_sin_colision(
                qx + nx * 13.0,
                qy + ny * 13.0,
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))

            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(simbolos),
                    etiqueta=etiqueta,
                    tipo="curva",
                    inicio=p0,
                    fin=p2,
                    control1=(round(cpx, 2), round(cpy, 2)),
                    control2=None,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=es_bidir,
                )
            )
        else:
            p0 = (round(nu.x + ux * nu.radio, 2), round(nu.y + uy * nu.radio, 2))
            p2 = (round(nv.x - ux * (nv.radio + 2.0), 2), round(nv.y - uy * (nv.radio + 2.0), 2))
            punta = _triangulo_flecha(p2[0], p2[1], ux, uy, largo=10.5, ancho_medio=5.0)
            mid_x = (p0[0] + p2[0]) * 0.5
            mid_y = (p0[1] + p2[1]) * 0.5
            # Desplazar etiqueta perpendicularmente para que no toque la línea ni ningún nodo
            signo = 1.0 if (ny <= 0.0) else -1.0
            lx, ly = _ajustar_etiqueta_sin_colision(
                mid_x + nx * 14.0 * signo,
                mid_y + ny * 14.0 * signo,
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))

            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(simbolos),
                    etiqueta=etiqueta,
                    tipo="recta",
                    inicio=p0,
                    fin=p2,
                    control1=(round(mid_x, 2), round(mid_y, 2)),
                    control2=None,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=False,
                )
            )

    return EscenaAutomata(
        ancho=ancho,
        alto=alto,
        radio_estado=round(radio_eff, 2),
        tipo_automata=automata.tipo,
        estado_inicial=automata.inicial,
        estados_aceptacion=tuple(automata.aceptacion),
        nodos=nodos,
        aristas=aristas,
        flecha_inicial=flecha_ini,
    )


# =============================================================================
# 3. SIMULACIÓN GRÁFICA SINCRONIZADA CON EL SIMULADOR DEL NÚCLEO
# =============================================================================

def _aristas_clausura_lambda(automata: AutomataFinito, semillas: list[str]) -> list[tuple[str, str]]:
    """Obtiene todas las aristas λ (u -> v) recorridas al calcular Cl_λ(semillas)."""
    visitados: set[str] = set()
    cola: deque[str] = deque()
    for q in semillas:
        if q in automata.estados and q not in visitados:
            visitados.add(q)
            cola.append(q)

    aristas_lambda: list[tuple[str, str]] = []
    vistas: set[tuple[str, str]] = set()
    while cola:
        u = cola.popleft()
        for v in automata.destinos(u, ""):
            if (u, v) not in vistas:
                vistas.add((u, v))
                aristas_lambda.append((u, v))
            if v not in visitados:
                visitados.add(v)
                cola.append(v)
    return aristas_lambda


def calcular_recorrido_visual(automata: AutomataFinito, cadena: str) -> RecorridoVisualSimulacion:
    """Construye la traza visual paso a paso usando directamente `automata.simular(cadena)`."""
    res = automata.simular(cadena)
    total_pasos = max(0, len(res.pasos) - 1)
    pasos_visuales: list[EstadoVisualSimulacion] = []

    for idx, paso in enumerate(res.pasos):
        es_ultimo = idx == len(res.pasos) - 1
        leida = cadena[:idx]
        restante = cadena[idx:]

        aristas_directas: list[tuple[str, str]] = []
        aristas_lambda: list[tuple[str, str]] = []
        triples: list[tuple[str, str, str]] = []

        if idx == 0:
            aristas_lambda = _aristas_clausura_lambda(automata, paso.estados_antes_de_lambda)
            for u, v in aristas_lambda:
                triples.append((u, "", v))
        else:
            ch = paso.simbolo
            if ch in automata.alfabeto:
                vistas_dir: set[tuple[str, str]] = set()
                for u in paso.estados_origen:
                    for v in automata.destinos(u, ch):
                        if (u, v) not in vistas_dir:
                            vistas_dir.add((u, v))
                            aristas_directas.append((u, v))
                            triples.append((u, ch, v))
                aristas_lambda = _aristas_clausura_lambda(automata, paso.estados_antes_de_lambda)
                for u, v in aristas_lambda:
                    triples.append((u, "", v))

        aceptada_paso: bool | None = res.aceptada if es_ultimo else None
        if es_ultimo:
            veredicto = "ACEPTADA" if res.aceptada else "RECHAZADA"
        else:
            veredicto = f"En progreso (paso {idx}/{total_pasos})"

        activos = list(paso.estados_despues_de_lambda)
        activos_str = "{" + ", ".join(activos) + "}" if activos else "∅"
        leida_str = "λ" if leida == "" else leida
        if idx == 0:
            detalle = (
                f"Inicio en q0={automata.inicial} → Estados activos iniciales: {activos_str}"
                + (f" (vía {len(aristas_lambda)} transición(es) λ)" if aristas_lambda else "")
            )
        else:
            detalle = (
                f"Paso {idx}/{total_pasos}: lee '{paso.simbolo}' | "
                f"Leído='{leida_str}' | Activos: {activos_str} | "
                f"Reglas: {'; '.join(paso.transiciones_tomadas)}"
            )

        pasos_visuales.append(
            EstadoVisualSimulacion(
                indice_paso=idx,
                total_pasos=total_pasos,
                simbolo_actual=paso.simbolo,
                cadena_completa=cadena,
                cadena_leida=leida,
                cadena_restante=restante,
                estados_origen=list(paso.estados_origen),
                estados_antes_lambda=list(paso.estados_antes_de_lambda),
                estados_activos=activos,
                aristas_activas=aristas_directas,
                aristas_lambda_activas=aristas_lambda,
                transiciones_resaltadas=triples,
                es_ultimo_paso=es_ultimo,
                aceptada=aceptada_paso,
                veredicto_texto=veredicto,
                detalle_paso=detalle,
            )
        )

    return RecorridoVisualSimulacion(
        automata=automata,
        cadena=cadena,
        resultado_simulador=res,
        pasos_visuales=pasos_visuales,
        aceptada=res.aceptada,
        estados_finales_alcanzados=list(res.estados_finales_alcanzados),
    )


def crear_controlador_simulacion(automata: AutomataFinito, cadena: str) -> ControladorSimulacionGrafica:
    """Crea un controlador de simulación gráfica posicionado en el paso inicial (paso 0)."""
    return ControladorSimulacionGrafica(recorrido=calcular_recorrido_visual(automata, cadena), indice_actual=0)


# =============================================================================
# 4. EXPORTACIÓN VECTORIAL SVG DESDE LA MISMA ESCENA CALCULADA (EVIDENCIAS)
# =============================================================================

def exportar_escena_svg(
    escena: EscenaAutomata,
    paso_visual: EstadoVisualSimulacion | None = None,
    titulo: str = "",
) -> str:
    """Renderiza una `EscenaAutomata` (y opcionalmente un paso de simulación) a SVG puro."""
    w = escena.ancho
    h = escena.alto
    offset_y = 44.0 if titulo else 0.0
    alto_total = h + offset_y + (34.0 if paso_visual is not None else 0.0)

    activos = set(paso_visual.estados_activos) if paso_visual else set()
    aristas_dir = set(paso_visual.aristas_activas) if paso_visual else set()
    aristas_lam = set(paso_visual.aristas_lambda_activas) if paso_visual else set()

    partes: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{int(w)}" height="{int(alto_total)}" '
        f'viewBox="0 0 {int(w)} {int(alto_total)}">',
        f'  <rect width="{int(w)}" height="{int(alto_total)}" rx="10" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.5"/>',
    ]

    if titulo:
        partes.append(f'  <rect width="{int(w)}" height="40" rx="10" fill="#1e293b"/>')
        partes.append(
            f'  <text x="16" y="25" font-family="Segoe UI, Arial, sans-serif" font-size="14" '
            f'font-weight="bold" fill="#ffffff">{html_escape(titulo)}</text>'
        )

    partes.append(f'  <g transform="translate(0, {offset_y})">')

    # Flecha de estado inicial
    if escena.flecha_inicial is not None:
        fi = escena.flecha_inicial
        partes.append(
            f'    <line x1="{fi.inicio[0]}" y1="{fi.inicio[1]}" x2="{fi.fin[0]}" y2="{fi.fin[1]}" '
            f'stroke="#0f172a" stroke-width="2.2"/>'
        )
        pts = " ".join(f"{px},{py}" for px, py in fi.punta)
        partes.append(f'    <polygon points="{pts}" fill="#0f172a"/>')

    # Aristas (trazos y puntas de flecha primero)
    etiquetas_aristas: list[tuple[GeometriaArista, str, str, str]] = []
    for ar in escena.aristas:
        es_dir = (ar.origen, ar.destino) in aristas_dir
        es_lam = (ar.origen, ar.destino) in aristas_lam
        if es_dir:
            color = "#d97706"
            grosor = 3.2
        elif es_lam:
            color = "#7c3aed"
            grosor = 2.8
        else:
            color = "#475569"
            grosor = 1.9

        if ar.tipo == "recta":
            partes.append(
                f'    <line x1="{ar.inicio[0]}" y1="{ar.inicio[1]}" x2="{ar.fin[0]}" y2="{ar.fin[1]}" '
                f'stroke="{color}" stroke-width="{grosor}"/>'
            )
        elif ar.tipo == "curva":
            partes.append(
                f'    <path d="M {ar.inicio[0]} {ar.inicio[1]} Q {ar.control1[0]} {ar.control1[1]} '
                f'{ar.fin[0]} {ar.fin[1]}" fill="none" stroke="{color}" stroke-width="{grosor}"/>'
            )
        else:
            c2 = ar.control2 or ar.control1
            partes.append(
                f'    <path d="M {ar.inicio[0]} {ar.inicio[1]} C {ar.control1[0]} {ar.control1[1]} '
                f'{c2[0]} {c2[1]} {ar.fin[0]} {ar.fin[1]}" fill="none" stroke="{color}" stroke-width="{grosor}"/>'
            )

        pts = " ".join(f"{px},{py}" for px, py in ar.punta_flecha)
        partes.append(f'    <polygon points="{pts}" fill="{color}"/>')

        bg_etiq = "#fef3c7" if es_dir else ("#ede9fe" if es_lam else "#ffffff")
        borde_etiq = color if (es_dir or es_lam) else "#cbd5e1"
        etiquetas_aristas.append((ar, color, bg_etiq, borde_etiq))

    # Estados
    es_pda_pila_vacia = escena.tipo_automata.endswith("(Pila vacía)")
    for q, nodo in escena.nodos.items():
        esta_activo = q in activos
        if esta_activo:
            if (
                paso_visual
                and paso_visual.es_ultimo_paso
                and paso_visual.aceptada
                and (nodo.es_aceptacion or es_pda_pila_vacia)
            ):
                relleno = "#bbf7d0"
                borde = "#15803d"
                halo = "#86efac"
            elif paso_visual and paso_visual.es_ultimo_paso and not paso_visual.aceptada:
                relleno = "#fecaca"
                borde = "#b91c1c"
                halo = "#fca5a5"
            else:
                relleno = "#fde68a"
                borde = "#b45309"
                halo = "#fcd34d"
            partes.append(
                f'    <circle cx="{nodo.x}" cy="{nodo.y}" r="{round(nodo.radio + 6.0, 2)}" '
                f'fill="none" stroke="{halo}" stroke-width="4"/>'
            )
        else:
            relleno = "#eff6ff" if nodo.es_inicial else "#ffffff"
            borde = "#1d4ed8" if nodo.es_inicial else "#1e293b"

        partes.append(
            f'    <circle cx="{nodo.x}" cy="{nodo.y}" r="{nodo.radio}" '
            f'fill="{relleno}" stroke="{borde}" stroke-width="2.4"/>'
        )
        if nodo.es_aceptacion:
            partes.append(
                f'    <circle cx="{nodo.x}" cy="{nodo.y}" r="{round(max(4.0, nodo.radio - 5.0), 2)}" '
                f'fill="none" stroke="{borde}" stroke-width="1.8"/>'
            )

        texto_nodo = nodo.etiqueta_corta or q
        tam_fuente = 13 if len(texto_nodo) <= 3 else (10 if len(texto_nodo) <= 6 else 8)
        partes.append(
            f'    <text x="{nodo.x}" y="{round(nodo.y + tam_fuente * 0.35, 2)}" text-anchor="middle" '
            f'font-family="Segoe UI, Arial, sans-serif" font-size="{tam_fuente}" font-weight="bold" '
            f'fill="#0f172a">{html_escape(texto_nodo)}</text>'
        )

    # Pastillas de etiquetas al frente para evitar cualquier oclusión (soporta multilínea para PDA)
    for ar, color, bg_etiq, borde_etiq in etiquetas_aristas:
        lx, ly = ar.pos_etiqueta
        lineas_et = ar.etiqueta.splitlines() or [ar.etiqueta]
        tam_et = 11 if len(lineas_et) > 1 else 12
        max_len = max(len(ln) for ln in lineas_et)
        ancho_etiq = max(24.0, max_len * (7.1 if tam_et == 11 else 7.8) + 12.0)
        alto_linea = 14.5
        alto_etiq = 20.0 if len(lineas_et) == 1 else len(lineas_et) * alto_linea + 7.0
        partes.append(
            f'    <rect x="{round(lx - ancho_etiq / 2.0, 2)}" y="{round(ly - alto_etiq / 2.0, 2)}" '
            f'width="{round(ancho_etiq, 2)}" height="{round(alto_etiq, 2)}" rx="5" fill="{bg_etiq}" '
            f'stroke="{borde_etiq}" stroke-width="1"/>'
        )
        if len(lineas_et) == 1:
            partes.append(
                f'    <text x="{lx}" y="{round(ly + 4.0, 2)}" text-anchor="middle" '
                f'font-family="Consolas, monospace" font-size="{tam_et}" font-weight="bold" '
                f'fill="{color}">{html_escape(lineas_et[0])}</text>'
            )
        else:
            y_ini = ly - (len(lineas_et) - 1) * alto_linea / 2.0 + 3.8
            for idx_ln, ln in enumerate(lineas_et):
                y_ln = round(y_ini + idx_ln * alto_linea, 2)
                partes.append(
                    f'    <text x="{lx}" y="{y_ln}" text-anchor="middle" '
                    f'font-family="Consolas, monospace" font-size="{tam_et}" font-weight="bold" '
                    f'fill="{color}">{html_escape(ln)}</text>'
                )

    partes.append("  </g>")

    if paso_visual is not None:
        y_barra = offset_y + h + 4.0
        color_barra = "#166534" if paso_visual.aceptada is True else ("#991b1b" if paso_visual.aceptada is False else "#1e3a8a")
        leida_m = "λ" if paso_visual.cadena_leida == "" else paso_visual.cadena_leida
        rest_m = paso_visual.cadena_restante if paso_visual.cadena_restante else "∅"
        texto_barra = (
            f"Paso {paso_visual.indice_paso}/{paso_visual.total_pasos} | "
            f"Leída: [{leida_m}] | Restante: [{rest_m}] | "
            f"Activos: {{{', '.join(paso_visual.estados_activos)}}} | "
            f"Estado: {paso_visual.veredicto_texto}"
        )
        partes.append(
            f'  <text x="16" y="{round(y_barra + 18.0, 2)}" font-family="Consolas, monospace" '
            f'font-size="12" font-weight="bold" fill="{color_barra}">{html_escape(texto_barra)}</text>'
        )

    partes.append("</svg>")
    return "\n".join(partes) + "\n"


# =============================================================================
# 5. REUTILIZACIÓN DEL MOTOR DE ESCENAS PARA AUTÓMATAS DE PILA (PRÁCTICA 6)
# =============================================================================

def _pda_a_grafo_auxiliar(pda: AutomataPila) -> AutomataFinito:
    """Proyecta la topología de un PDA sobre un grafo `AutomataFinito` para reutilizar el layout BFS."""
    trans_grafo: dict[tuple[str, str], list[str]] = {}
    for tr in pda.transiciones:
        dests = trans_grafo.setdefault((tr.origen, tr.lee), [])
        if tr.destino not in dests:
            dests.append(tr.destino)
    return AutomataFinito(
        alfabeto=list(pda.alfabeto_entrada),
        estados=list(pda.estados),
        inicial=pda.inicial,
        aceptacion=list(pda.aceptacion),
        transiciones=trans_grafo,
        coordenadas=dict(pda.coordenadas),
    )


def calcular_posiciones_iniciales_pda(
    pda: AutomataPila,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
    radio: float = RADIO_ESTADO_DEFECTO,
) -> dict[str, tuple[float, float]]:
    """Calcula posiciones únicas iniciales para un PDA reutilizando el algoritmo BFS propio."""
    return calcular_posiciones_iniciales(
        _pda_a_grafo_auxiliar(pda),
        ancho=ancho,
        alto=alto,
        radio=radio,
    )


def agrupar_transiciones_pda(pda: AutomataPila) -> dict[tuple[str, str], list[str]]:
    """Agrupa las etiquetas `lee, desapila / apila` de las transiciones de un PDA por par `(u, v)`."""
    agrupadas: dict[tuple[str, str], list[str]] = {}
    for tr in pda.transiciones:
        et = tr.etiqueta()
        lista = agrupadas.setdefault((tr.origen, tr.destino), [])
        if et not in lista:
            lista.append(et)
    return agrupadas


def construir_escena_pda(
    pda: AutomataPila,
    posiciones: dict[str, tuple[float, float]] | None = None,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
    radio: float = RADIO_ESTADO_DEFECTO,
) -> EscenaAutomata:
    """Construye una `EscenaAutomata` para un PDA reutilizando el motor geométrico de la Práctica 5."""
    grafo = _pda_a_grafo_auxiliar(pda)
    radio_eff = _calcular_radio_adaptativo(len(pda.estados), ancho, alto, radio)
    if posiciones is None:
        pos = calcular_posiciones_iniciales(grafo, ancho=ancho, alto=alto, radio=radio_eff)
    else:
        pos_base = calcular_posiciones_iniciales(grafo, ancho=ancho, alto=alto, radio=radio_eff)
        pos = {q: posiciones.get(q, pos_base[q]) for q in pda.estados}

    nodos: dict[str, PosicionEstado] = {}
    for q in pda.estados:
        x, y = pos[q]
        nodos[q] = PosicionEstado(
            estado=q,
            x=round(x, 2),
            y=round(y, 2),
            radio=round(radio_eff, 2),
            es_inicial=(q == pda.inicial),
            es_aceptacion=(q in pda.aceptacion),
            etiqueta_corta=q if len(q) <= 6 else q[:5] + "…",
        )

    flecha_ini: FlechaInicial | None = None
    if pda.inicial in nodos:
        n_ini = nodos[pda.inicial]
        fin_x = n_ini.x - n_ini.radio - 2.0
        fin_y = n_ini.y
        ini_x = max(12.0, fin_x - 38.0)
        ini_y = fin_y
        if fin_x - ini_x < 16.0:
            ini_x = max(8.0, n_ini.x - n_ini.radio - 14.0)
            ini_y = max(8.0, n_ini.y - n_ini.radio - 22.0)
            dx_i = n_ini.x - ini_x
            dy_i = n_ini.y - ini_y
            dist_i = max(1.0, math.hypot(dx_i, dy_i))
            fin_x = n_ini.x - (dx_i / dist_i) * (n_ini.radio + 2.0)
            fin_y = n_ini.y - (dy_i / dist_i) * (n_ini.radio + 2.0)
        punta_ini = _triangulo_flecha(fin_x, fin_y, fin_x - ini_x, fin_y - ini_y, largo=11.0, ancho_medio=5.5)
        flecha_ini = FlechaInicial(
            inicio=(round(ini_x, 2), round(ini_y, 2)),
            fin=(round(fin_x, 2), round(fin_y, 2)),
            punta=punta_ini,
        )

    agrupadas = agrupar_transiciones_pda(pda)
    aristas: list[GeometriaArista] = []
    etiquetas_colocadas: list[tuple[float, float]] = []

    for (u, v), etiquetas_tr in agrupadas.items():
        etiqueta = "\n".join(etiquetas_tr)
        nu = nodos[u]
        nv = nodos[v]

        if u == v:
            ang = _elegir_angulo_ciclo(u, pos, agrupadas, nu.es_inicial, ancho, alto, nu.radio)
            ang_sal = ang - 0.42
            ang_ent = ang + 0.42
            r = nu.radio

            p0 = (round(nu.x + r * math.cos(ang_sal), 2), round(nu.y + r * math.sin(ang_sal), 2))
            p3 = (
                round(nu.x + (r + 1.5) * math.cos(ang_ent), 2),
                round(nu.y + (r + 1.5) * math.sin(ang_ent), 2),
            )
            alcance = r * 2.7
            p1 = (
                round(nu.x + alcance * math.cos(ang - 0.66), 2),
                round(nu.y + alcance * math.sin(ang - 0.66), 2),
            )
            p2 = (
                round(nu.x + alcance * math.cos(ang + 0.66), 2),
                round(nu.y + alcance * math.sin(ang + 0.66), 2),
            )
            punta = _triangulo_flecha(p3[0], p3[1], p3[0] - p2[0], p3[1] - p2[1], largo=10.0, ancho_medio=4.8)

            mx = 0.125 * (p0[0] + 3.0 * p1[0] + 3.0 * p2[0] + p3[0])
            my = 0.125 * (p0[1] + 3.0 * p1[1] + 3.0 * p2[1] + p3[1])
            margen_et = 16.0 + max(0, len(etiquetas_tr) - 1) * 7.2
            lx, ly = _ajustar_etiqueta_sin_colision(
                mx + margen_et * math.cos(ang),
                my + margen_et * math.sin(ang),
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))
            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(etiquetas_tr),
                    etiqueta=etiqueta,
                    tipo="ciclo",
                    inicio=p0,
                    fin=p3,
                    control1=p1,
                    control2=p2,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=False,
                )
            )
            continue

        dx = nv.x - nu.x
        dy = nv.y - nu.y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            ux, uy, dist = 1.0, 0.0, 1.0
        else:
            ux, uy = dx / dist, dy / dist
        nx, ny = -uy, ux
        es_bidir = (v, u) in agrupadas

        bloqueada = False
        if not es_bidir:
            for w, nw in nodos.items():
                if w == u or w == v:
                    continue
                if _distancia_punto_segmento(nw.x, nw.y, nu.x, nu.y, nv.x, nv.y) < nw.radio * 1.45:
                    bloqueada = True
                    break

        if es_bidir or bloqueada:
            despl_curva = max(44.0, min(84.0, dist * 0.28)) if es_bidir else max(46.0, min(86.0, dist * 0.28))
            mid_x = (nu.x + nv.x) * 0.5
            mid_y = (nu.y + nv.y) * 0.5
            cpx = mid_x + nx * despl_curva
            cpy = mid_y + ny * despl_curva

            s_dx, s_dy = cpx - nu.x, cpy - nu.y
            s_norm = max(1e-6, math.hypot(s_dx, s_dy))
            p0 = (round(nu.x + (s_dx / s_norm) * nu.radio, 2), round(nu.y + (s_dy / s_norm) * nu.radio, 2))

            e_dx, e_dy = cpx - nv.x, cpy - nv.y
            e_norm = max(1e-6, math.hypot(e_dx, e_dy))
            p2 = (
                round(nv.x + (e_dx / e_norm) * (nv.radio + 2.0), 2),
                round(nv.y + (e_dy / e_norm) * (nv.radio + 2.0), 2),
            )
            punta = _triangulo_flecha(p2[0], p2[1], p2[0] - cpx, p2[1] - cpy, largo=10.5, ancho_medio=5.0)

            qx = 0.25 * p0[0] + 0.5 * cpx + 0.25 * p2[0]
            qy = 0.25 * p0[1] + 0.5 * cpy + 0.25 * p2[1]
            margen_et = 16.0 + max(0, len(etiquetas_tr) - 1) * 6.5
            lx, ly = _ajustar_etiqueta_sin_colision(
                qx + nx * margen_et,
                qy + ny * margen_et,
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))
            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(etiquetas_tr),
                    etiqueta=etiqueta,
                    tipo="curva",
                    inicio=p0,
                    fin=p2,
                    control1=(round(cpx, 2), round(cpy, 2)),
                    control2=None,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=es_bidir,
                )
            )
        else:
            p0 = (round(nu.x + ux * nu.radio, 2), round(nu.y + uy * nu.radio, 2))
            p2 = (round(nv.x - ux * (nv.radio + 2.0), 2), round(nv.y - uy * (nv.radio + 2.0), 2))
            punta = _triangulo_flecha(p2[0], p2[1], ux, uy, largo=10.5, ancho_medio=5.0)
            mid_x = (p0[0] + p2[0]) * 0.5
            mid_y = (p0[1] + p2[1]) * 0.5
            signo = 1.0 if (ny <= 0.0) else -1.0
            margen_et = 16.0 + max(0, len(etiquetas_tr) - 1) * 6.5
            lx, ly = _ajustar_etiqueta_sin_colision(
                mid_x + nx * margen_et * signo,
                mid_y + ny * margen_et * signo,
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))
            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(etiquetas_tr),
                    etiqueta=etiqueta,
                    tipo="recta",
                    inicio=p0,
                    fin=p2,
                    control1=(round(mid_x, 2), round(mid_y, 2)),
                    control2=None,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=False,
                )
            )

    return EscenaAutomata(
        ancho=ancho,
        alto=alto,
        radio_estado=round(radio_eff, 2),
        tipo_automata=pda.tipo,
        estado_inicial=pda.inicial,
        estados_aceptacion=tuple(pda.aceptacion),
        nodos=nodos,
        aristas=aristas,
        flecha_inicial=flecha_ini,
    )


def paso_pda_a_estado_visual(
    pda: AutomataPila,
    resultado: ResultadoSimulacionPila,
    indice_recorrido: int = 0,
    indice_paso: int = 0,
) -> EstadoVisualSimulacion:
    """Adapta un paso de simulación de PDA a `EstadoVisualSimulacion` para el lienzo de la Práctica 5."""
    recorridos = resultado.todos_los_recorridos()
    rec = recorridos[max(0, min(indice_recorrido, len(recorridos) - 1))]
    idx = max(0, min(indice_paso, len(rec.pasos) - 1))
    paso = rec.pasos[idx]
    total_tr = max(0, len(rec.pasos) - 1)
    es_ultimo = idx == len(rec.pasos) - 1

    aristas_dir: list[tuple[str, str]] = []
    aristas_lam: list[tuple[str, str]] = []
    triples: list[tuple[str, str, str]] = []
    origenes: list[str] = [paso.estado]
    simbolo_act = ""

    if paso.transicion_aplicada is not None:
        tr = paso.transicion_aplicada
        origenes = [tr.origen]
        simbolo_act = mostrar_simbolo_pda(tr.lee)
        if tr.es_lambda_lectura:
            aristas_lam.append((tr.origen, tr.destino))
        else:
            aristas_dir.append((tr.origen, tr.destino))
        triples.append((tr.origen, tr.etiqueta(), tr.destino))

    aceptada_paso: bool | None = rec.aceptada if es_ultimo else None
    if es_ultimo:
        veredicto = "ACEPTADA" if rec.aceptada else "RECHAZADA"
    else:
        veredicto = f"En progreso (transición {idx}/{total_tr})"

    if paso.transicion_aplicada is None:
        detalle = (
            f"Configuración inicial: ({paso.estado}, {paso.entrada_pendiente_texto}, {paso.pila_tope_izq}) "
            f"| Tope: {paso.tope}"
        )
    else:
        detalle = (
            f"Transición {idx}/{total_tr}: {paso.transicion_aplicada.descripcion_completa()} | "
            f"Op: {paso.operacion} | Pendiente: {paso.entrada_pendiente_texto} | "
            f"Tope: {paso.tope} | Pila: {paso.pila_tope_izq}"
        )

    return EstadoVisualSimulacion(
        indice_paso=idx,
        total_pasos=total_tr,
        simbolo_actual=simbolo_act,
        cadena_completa=resultado.cadena,
        cadena_leida=paso.entrada_leida,
        cadena_restante=paso.entrada_pendiente,
        estados_origen=origenes,
        estados_antes_lambda=[paso.estado],
        estados_activos=[paso.estado],
        aristas_activas=aristas_dir,
        aristas_lambda_activas=aristas_lam,
        transiciones_resaltadas=triples,
        es_ultimo_paso=es_ultimo,
        aceptada=aceptada_paso,
        veredicto_texto=veredicto,
        detalle_paso=detalle,
    )


# =============================================================================
# 6. REUTILIZACIÓN DEL MOTOR DE ESCENAS PARA MÁQUINAS DE TURING (PRÁCTICA 8)
# =============================================================================

def _mt_a_grafo_auxiliar(mt: MaquinaTuring) -> AutomataFinito:
    """Proyecta la topología de una MT sobre `AutomataFinito` para reutilizar el layout BFS."""
    trans_grafo: dict[tuple[str, str], list[str]] = {}
    for tr in mt.transiciones:
        dests = trans_grafo.setdefault((tr.origen, tr.lee), [])
        if tr.destino not in dests:
            dests.append(tr.destino)
    alf_g = list(mt.alfabeto_cinta) if mt.alfabeto_cinta else ["B"]
    return AutomataFinito(
        alfabeto=alf_g,
        estados=list(mt.estados),
        inicial=mt.inicial,
        aceptacion=list(mt.aceptacion),
        transiciones=trans_grafo,
        coordenadas=dict(mt.posiciones_jff),
    )


def calcular_posiciones_iniciales_mt(
    mt: MaquinaTuring,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
    radio: float = RADIO_ESTADO_DEFECTO,
) -> dict[str, tuple[float, float]]:
    """Calcula posiciones iniciales para una Máquina de Turing sobre el lienzo de la Práctica 5."""
    if mt.posiciones_jff and all(q in mt.posiciones_jff for q in mt.estados):
        xs = [mt.posiciones_jff[q][0] for q in mt.estados]
        ys = [mt.posiciones_jff[q][1] for q in mt.estados]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        span_x = max(1.0, max_x - min_x)
        span_y = max(1.0, max_y - min_y)
        marg_izq = max(MARGEN_IZQ_DEFECTO, radio * 2.8)
        marg_der = max(MARGEN_DER_DEFECTO, radio * 2.5)
        marg_v = max(MARGEN_VERT_DEFECTO, radio * 2.6)
        util_w = max(80.0, ancho - marg_izq - marg_der)
        util_h = max(80.0, alto - 2.0 * marg_v)
        pos_esc: dict[str, tuple[float, float]] = {}
        for q in mt.estados:
            ox, oy = mt.posiciones_jff[q]
            nx = marg_izq + ((ox - min_x) / span_x) * util_w if max_x > min_x else ancho * 0.5
            ny = marg_v + ((oy - min_y) / span_y) * util_h if max_y > min_y else alto * 0.5
            pos_esc[q] = (round(nx, 2), round(ny, 2))
        return pos_esc

    return calcular_posiciones_iniciales(
        _mt_a_grafo_auxiliar(mt),
        ancho=ancho,
        alto=alto,
        radio=radio,
    )


def agrupar_transiciones_mt(mt: MaquinaTuring) -> dict[tuple[str, str], list[str]]:
    """Agrupa etiquetas `lee ; escribe, mov` de una MT por par `(origen, destino)`."""
    agrupadas: dict[tuple[str, str], list[str]] = {}
    for tr in mt.transiciones:
        et = tr.etiqueta(mt.simbolo_blanco)
        lista = agrupadas.setdefault((tr.origen, tr.destino), [])
        if et not in lista:
            lista.append(et)
    return agrupadas


def construir_escena_mt(
    mt: MaquinaTuring,
    posiciones: dict[str, tuple[float, float]] | None = None,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
    radio: float = RADIO_ESTADO_DEFECTO,
) -> EscenaAutomata:
    """Construye una `EscenaAutomata` para una Máquina de Turing reutilizando el motor P5."""
    radio_eff = _calcular_radio_adaptativo(len(mt.estados), ancho, alto, radio)
    pos_base = calcular_posiciones_iniciales_mt(mt, ancho=ancho, alto=alto, radio=radio_eff)
    if posiciones is None:
        pos = pos_base
    else:
        pos = {q: posiciones.get(q, pos_base[q]) for q in mt.estados}

    nodos: dict[str, PosicionEstado] = {}
    for q in mt.estados:
        x, y = pos[q]
        nodos[q] = PosicionEstado(
            estado=q,
            x=round(x, 2),
            y=round(y, 2),
            radio=round(radio_eff, 2),
            es_inicial=(q == mt.inicial),
            es_aceptacion=(q in mt.aceptacion_set),
            etiqueta_corta=q if len(q) <= 6 else q[:5] + "…",
        )

    flecha_ini: FlechaInicial | None = None
    if mt.inicial in nodos:
        n_ini = nodos[mt.inicial]
        fin_x = n_ini.x - n_ini.radio - 2.0
        fin_y = n_ini.y
        ini_x = max(12.0, fin_x - 38.0)
        ini_y = fin_y
        if fin_x - ini_x < 16.0:
            ini_x = max(8.0, n_ini.x - n_ini.radio - 14.0)
            ini_y = max(8.0, n_ini.y - n_ini.radio - 22.0)
            dx_i = n_ini.x - ini_x
            dy_i = n_ini.y - ini_y
            dist_i = max(1.0, math.hypot(dx_i, dy_i))
            fin_x = n_ini.x - (dx_i / dist_i) * (n_ini.radio + 2.0)
            fin_y = n_ini.y - (dy_i / dist_i) * (n_ini.radio + 2.0)
        punta_ini = _triangulo_flecha(fin_x, fin_y, fin_x - ini_x, fin_y - ini_y, largo=11.0, ancho_medio=5.5)
        flecha_ini = FlechaInicial(
            inicio=(round(ini_x, 2), round(ini_y, 2)),
            fin=(round(fin_x, 2), round(fin_y, 2)),
            punta=punta_ini,
        )

    agrupadas = agrupar_transiciones_mt(mt)
    aristas: list[GeometriaArista] = []
    etiquetas_colocadas: list[tuple[float, float]] = []

    for (u, v), etiquetas_tr in agrupadas.items():
        etiqueta = "\n".join(etiquetas_tr)
        nu = nodos[u]
        nv = nodos[v]

        if u == v:
            ang = _elegir_angulo_ciclo(u, pos, agrupadas, nu.es_inicial, ancho, alto, nu.radio)
            ang_sal = ang - 0.42
            ang_ent = ang + 0.42
            r = nu.radio

            p0 = (round(nu.x + r * math.cos(ang_sal), 2), round(nu.y + r * math.sin(ang_sal), 2))
            p3 = (
                round(nu.x + (r + 1.5) * math.cos(ang_ent), 2),
                round(nu.y + (r + 1.5) * math.sin(ang_ent), 2),
            )
            alcance = r * 2.7
            p1 = (
                round(nu.x + alcance * math.cos(ang - 0.66), 2),
                round(nu.y + alcance * math.sin(ang - 0.66), 2),
            )
            p2 = (
                round(nu.x + alcance * math.cos(ang + 0.66), 2),
                round(nu.y + alcance * math.sin(ang + 0.66), 2),
            )
            punta = _triangulo_flecha(p3[0], p3[1], p3[0] - p2[0], p3[1] - p2[1], largo=10.0, ancho_medio=4.8)

            mx = 0.125 * (p0[0] + 3.0 * p1[0] + 3.0 * p2[0] + p3[0])
            my = 0.125 * (p0[1] + 3.0 * p1[1] + 3.0 * p2[1] + p3[1])
            margen_et = 16.0 + max(0, len(etiquetas_tr) - 1) * 7.2
            lx, ly = _ajustar_etiqueta_sin_colision(
                mx + margen_et * math.cos(ang),
                my + margen_et * math.sin(ang),
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))
            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(etiquetas_tr),
                    etiqueta=etiqueta,
                    tipo="ciclo",
                    inicio=p0,
                    fin=p3,
                    control1=p1,
                    control2=p2,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=False,
                )
            )
            continue

        dx = nv.x - nu.x
        dy = nv.y - nu.y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            ux, uy, dist = 1.0, 0.0, 1.0
        else:
            ux, uy = dx / dist, dy / dist
        nx, ny = -uy, ux
        es_bidir = (v, u) in agrupadas

        bloqueada = False
        if not es_bidir:
            for w, nw in nodos.items():
                if w == u or w == v:
                    continue
                if _distancia_punto_segmento(nw.x, nw.y, nu.x, nu.y, nv.x, nv.y) < nw.radio * 1.45:
                    bloqueada = True
                    break

        if es_bidir or bloqueada:
            despl_curva = max(44.0, min(84.0, dist * 0.28)) if es_bidir else max(46.0, min(86.0, dist * 0.28))
            mid_x = (nu.x + nv.x) * 0.5
            mid_y = (nu.y + nv.y) * 0.5
            cpx = mid_x + nx * despl_curva
            cpy = mid_y + ny * despl_curva

            s_dx, s_dy = cpx - nu.x, cpy - nu.y
            s_norm = max(1e-6, math.hypot(s_dx, s_dy))
            p0 = (round(nu.x + (s_dx / s_norm) * nu.radio, 2), round(nu.y + (s_dy / s_norm) * nu.radio, 2))

            e_dx, e_dy = cpx - nv.x, cpy - nv.y
            e_norm = max(1e-6, math.hypot(e_dx, e_dy))
            p2 = (
                round(nv.x + (e_dx / e_norm) * (nv.radio + 2.0), 2),
                round(nv.y + (e_dy / e_norm) * (nv.radio + 2.0), 2),
            )
            punta = _triangulo_flecha(p2[0], p2[1], p2[0] - cpx, p2[1] - cpy, largo=10.5, ancho_medio=5.0)

            qx = 0.25 * p0[0] + 0.5 * cpx + 0.25 * p2[0]
            qy = 0.25 * p0[1] + 0.5 * cpy + 0.25 * p2[1]
            margen_et = 16.0 + max(0, len(etiquetas_tr) - 1) * 6.5
            lx, ly = _ajustar_etiqueta_sin_colision(
                qx + nx * margen_et,
                qy + ny * margen_et,
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))
            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(etiquetas_tr),
                    etiqueta=etiqueta,
                    tipo="curva",
                    inicio=p0,
                    fin=p2,
                    control1=(round(cpx, 2), round(cpy, 2)),
                    control2=None,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=es_bidir,
                )
            )
        else:
            p0 = (round(nu.x + ux * nu.radio, 2), round(nu.y + uy * nu.radio, 2))
            p2 = (round(nv.x - ux * (nv.radio + 2.0), 2), round(nv.y - uy * (nv.radio + 2.0), 2))
            punta = _triangulo_flecha(p2[0], p2[1], ux, uy, largo=10.5, ancho_medio=5.0)
            mid_x = (p0[0] + p2[0]) * 0.5
            mid_y = (p0[1] + p2[1]) * 0.5
            signo = 1.0 if (ny <= 0.0) else -1.0
            margen_et = 16.0 + max(0, len(etiquetas_tr) - 1) * 6.5
            lx, ly = _ajustar_etiqueta_sin_colision(
                mid_x + nx * margen_et * signo,
                mid_y + ny * margen_et * signo,
                nodos,
                ancho,
                alto,
                etiqueta,
                etiquetas_colocadas,
            )
            etiquetas_colocadas.append((lx, ly))
            aristas.append(
                GeometriaArista(
                    origen=u,
                    destino=v,
                    simbolos=tuple(etiquetas_tr),
                    etiqueta=etiqueta,
                    tipo="recta",
                    inicio=p0,
                    fin=p2,
                    control1=(round(mid_x, 2), round(mid_y, 2)),
                    control2=None,
                    punta_flecha=punta,
                    pos_etiqueta=(lx, ly),
                    es_bidireccional=False,
                )
            )

    return EscenaAutomata(
        ancho=ancho,
        alto=alto,
        radio_estado=round(radio_eff, 2),
        tipo_automata=mt.tipo,
        estado_inicial=mt.inicial,
        estados_aceptacion=tuple(mt.aceptacion),
        nodos=nodos,
        aristas=aristas,
        flecha_inicial=flecha_ini,
    )


def paso_mt_a_estado_visual(
    mt: MaquinaTuring,
    paso: PasoSimulacionMT,
    total_pasos: int | None = None,
) -> EstadoVisualSimulacion:
    """Adapta un `PasoSimulacionMT` a `EstadoVisualSimulacion` para resaltar estado y transición en el lienzo P5."""
    aristas_dir: list[tuple[str, str]] = []
    triples: list[tuple[str, str, str]] = []
    origenes: list[str] = [paso.estado]
    if paso.transicion_aplicada is not None:
        tr = paso.transicion_aplicada
        origenes = [tr.origen]
        aristas_dir.append((tr.origen, tr.destino))
        triples.append((tr.origen, tr.etiqueta(mt.simbolo_blanco), tr.destino))

    terminado = paso.veredicto_paso in (VEREDICTO_ACEPTADA, VEREDICTO_RECHAZADA, VEREDICTO_INCONCLUSO)
    aceptada_val: bool | None = None
    if paso.veredicto_paso == VEREDICTO_ACEPTADA:
        aceptada_val = True
    elif paso.veredicto_paso == VEREDICTO_RECHAZADA:
        aceptada_val = False

    cinta_principal = paso.cintas[0].ventana_texto if paso.cintas else ""
    detalle = (
        f"Paso {paso.numero_paso} | Estado: {paso.estado} | {paso.operacion_texto} | "
        f"ID: {paso.descripcion_instantanea}"
    )

    return EstadoVisualSimulacion(
        indice_paso=paso.numero_paso,
        total_pasos=total_pasos if total_pasos is not None else paso.numero_paso,
        simbolo_actual=paso.simbolo_leido,
        cadena_completa=cinta_principal,
        cadena_leida=paso.simbolo_escrito,
        cadena_restante=paso.movimiento,
        estados_origen=origenes,
        estados_antes_lambda=[paso.estado],
        estados_activos=[paso.estado],
        aristas_activas=aristas_dir,
        aristas_lambda_activas=[],
        transiciones_resaltadas=triples,
        es_ultimo_paso=terminado,
        aceptada=aceptada_val,
        veredicto_texto=paso.veredicto_paso,
        detalle_paso=detalle,
    )

