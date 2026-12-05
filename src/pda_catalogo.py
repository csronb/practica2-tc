"""Módulo `pda_catalogo.py`: Catálogo formal de Autómatas de Pila de la Práctica 6 (Anexo 1 y Lista 5, Ej. 345–361).

Contiene la especificación exacta de cada autómata de pila, sus coordenadas limpias para
JFLAP 7.1, cadenas de prueba aceptadas/rechazadas y utilidades para generar los archivos
`.jff` en `automatas/practica6/` y la GIC del Ejercicio 361(a) en `gramaticas/practica6/`.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

try:
    from gramaticas import GramaticaIC, Produccion, guardar_gramatica_jff
    from pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        AutomataPila,
        TransicionPila,
        guardar_pda,
    )
except ImportError:  # pragma: no cover
    from src.gramaticas import GramaticaIC, Produccion, guardar_gramatica_jff
    from src.pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        AutomataPila,
        TransicionPila,
        guardar_pda,
    )


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_PDA_P6 = RAIZ_PROYECTO / "automatas" / "practica6"
DIR_GRAM_P6 = RAIZ_PROYECTO / "gramaticas" / "practica6"


@dataclass(frozen=True)
class CasoCatalogoPDA:
    """Entrada del catálogo de autómatas de pila de la Práctica 6."""

    clave: str
    ejercicio: str
    titulo: str
    archivo_jff: str
    lenguaje: str
    criterio_texto: str
    pda: AutomataPila
    cadenas_aceptadas: tuple[str, ...]
    cadenas_rechazadas: tuple[str, ...]
    cadena_demo_aceptada: str
    cadena_demo_rechazada: str
    notas: str = ""


def _tr(origen: str, lee: str, desapila: str, apila: str, destino: str) -> TransicionPila:
    return TransicionPila(origen=origen, lee=lee, desapila=desapila, apila=apila, destino=destino)


def construir_pda_anexo1() -> AutomataPila:
    """Anexo 1/2: L = {a^n b^n | n >= 1} por estado final (Z marca el fondo, Y cada 'a')."""
    return AutomataPila(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "Y"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q2"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            _tr("q0", "a", "Z", "YZ", "q0"),
            _tr("q0", "a", "Y", "YY", "q0"),
            _tr("q0", "b", "Y", "", "q1"),
            _tr("q1", "b", "Y", "", "q1"),
            _tr("q1", "", "Z", "Z", "q2"),
        ],
        coordenadas={"q0": (120.0, 180.0), "q1": (340.0, 180.0), "q2": (560.0, 180.0)},
        nombre="anexo1_anbn",
        descripcion="Anexo 1/2: L = {a^n b^n | n >= 1} por estado final (Z ≡ X en Anexo 1).",
    )


def construir_pda_345() -> AutomataPila:
    """Ej. 345: L = {0^n 1^n : n ∈ N} (N = {0, 1, 2, ...}) por estado final."""
    return AutomataPila(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "0"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q2"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            _tr("q0", "0", "Z", "0Z", "q0"),
            _tr("q0", "0", "0", "00", "q0"),
            _tr("q0", "1", "0", "", "q1"),
            _tr("q0", "", "Z", "Z", "q2"),
            _tr("q1", "1", "0", "", "q1"),
            _tr("q1", "", "Z", "Z", "q2"),
        ],
        coordenadas={"q0": (120.0, 190.0), "q1": (340.0, 130.0), "q2": (560.0, 190.0)},
        nombre="ej345_0n1n",
        descripcion="Ej. 345 (Lista 5): L = {0^n 1^n : n ∈ N} por estado final.",
    )


def construir_pda_346() -> AutomataPila:
    """Ej. 346: L = {a^i b^j c^k : i = j ó j = k} (no determinista) por estado final."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7"],
        alfabeto_entrada=["a", "b", "c"],
        alfabeto_pila=["Z", "A", "B"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q3", "q7"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            # Rama 1: i = j, k >= 0
            _tr("q0", "", "Z", "Z", "q1"),
            _tr("q1", "a", "Z", "AZ", "q1"),
            _tr("q1", "a", "A", "AA", "q1"),
            _tr("q1", "", "Z", "Z", "q2"),
            _tr("q1", "", "A", "A", "q2"),
            _tr("q2", "b", "A", "", "q2"),
            _tr("q2", "", "Z", "Z", "q3"),
            _tr("q3", "c", "Z", "Z", "q3"),
            # Rama 2: j = k, i >= 0
            _tr("q0", "", "Z", "Z", "q4"),
            _tr("q4", "a", "Z", "Z", "q4"),
            _tr("q4", "", "Z", "Z", "q5"),
            _tr("q5", "b", "Z", "BZ", "q5"),
            _tr("q5", "b", "B", "BB", "q5"),
            _tr("q5", "", "Z", "Z", "q6"),
            _tr("q5", "", "B", "B", "q6"),
            _tr("q6", "c", "B", "", "q6"),
            _tr("q6", "", "Z", "Z", "q7"),
        ],
        coordenadas={
            "q0": (90.0, 220.0),
            "q1": (250.0, 120.0),
            "q2": (430.0, 120.0),
            "q3": (610.0, 120.0),
            "q4": (250.0, 320.0),
            "q5": (410.0, 320.0),
            "q6": (570.0, 320.0),
            "q7": (730.0, 320.0),
        },
        nombre="ej346_aibjck",
        descripcion="Ej. 346 (Lista 5): L = {a^i b^j c^k : i = j ó j = k} por estado final.",
    )


def construir_pda_347() -> AutomataPila:
    """Ej. 347: Cadenas sobre {0,1} con el doble de ceros que de unos (|w|_0 = 2|w|_1)."""
    return AutomataPila(
        estados=["q0", "q1", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "C", "U"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["qf"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            # Leer 0 (+1)
            _tr("q0", "0", "Z", "CZ", "q0"),
            _tr("q0", "0", "C", "CC", "q0"),
            _tr("q0", "0", "U", "", "q0"),
            # Leer 1 (-2)
            _tr("q0", "1", "Z", "UUZ", "q0"),
            _tr("q0", "1", "U", "UUU", "q0"),
            _tr("q0", "1", "C", "", "q1"),
            # Segundo paso de -2 al haber desapilado una C
            _tr("q1", "", "C", "", "q0"),
            _tr("q1", "", "Z", "UZ", "q0"),
            # Aceptación cuando el balance vuelve a 0 (pila = Z)
            _tr("q0", "", "Z", "Z", "qf"),
        ],
        coordenadas={"q0": (180.0, 200.0), "q1": (420.0, 120.0), "qf": (420.0, 290.0)},
        nombre="ej347_doble_ceros_que_unos",
        descripcion="Ej. 347 (Lista 5): L = {w ∈ {0,1}* : |w|_0 = 2|w|_1} por estado final.",
    )


def construir_pda_348() -> AutomataPila:
    """Ej. 348: Prefijos con #ceros >= #unos en todo prefijo π_k."""
    return AutomataPila(
        estados=["q0"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "0"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q0"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            _tr("q0", "0", "Z", "0Z", "q0"),
            _tr("q0", "0", "0", "00", "q0"),
            _tr("q0", "1", "0", "", "q0"),
        ],
        coordenadas={"q0": (320.0, 200.0)},
        nombre="ej348_prefijos_ceros_ge_unos",
        descripcion="Ej. 348 (Lista 5): |π_k|_0 >= |π_k|_1 para todo prefijo π_k, por estado final.",
    )


def construir_pda_349() -> AutomataPila:
    """Ej. 349: L = {a^n b^m c^{n+m} : n, m ∈ N} por estado final."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3"],
        alfabeto_entrada=["a", "b", "c"],
        alfabeto_pila=["Z", "X"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q3"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            _tr("q0", "a", "Z", "XZ", "q0"),
            _tr("q0", "a", "X", "XX", "q0"),
            _tr("q0", "", "Z", "Z", "q1"),
            _tr("q0", "", "X", "X", "q1"),
            _tr("q1", "b", "Z", "XZ", "q1"),
            _tr("q1", "b", "X", "XX", "q1"),
            _tr("q1", "", "Z", "Z", "q2"),
            _tr("q1", "", "X", "X", "q2"),
            _tr("q2", "c", "X", "", "q2"),
            _tr("q2", "", "Z", "Z", "q3"),
        ],
        coordenadas={
            "q0": (110.0, 190.0),
            "q1": (300.0, 190.0),
            "q2": (490.0, 190.0),
            "q3": (680.0, 190.0),
        },
        nombre="ej349_anbmcnm",
        descripcion="Ej. 349 (Lista 5): L = {a^n b^m c^{n+m} : n, m ∈ N} por estado final.",
    )


def construir_pda_350() -> AutomataPila:
    """Ej. 350: L = {w1 w2 : |w1| = |w2| y w1 ≠ w2'} sobre {a, b} por estado final."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "a", "b"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q3"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            # Fase 1: apilar w1
            _tr("q0", "a", "Z", "aZ", "q0"),
            _tr("q0", "b", "Z", "bZ", "q0"),
            _tr("q0", "a", "a", "aa", "q0"),
            _tr("q0", "a", "b", "ab", "q0"),
            _tr("q0", "b", "a", "ba", "q0"),
            _tr("q0", "b", "b", "bb", "q0"),
            # Cambio no determinista al punto medio
            _tr("q0", "", "a", "a", "q1"),
            _tr("q0", "", "b", "b", "q1"),
            # Fase 2: comparar w2 contra w1' esperando al menos una discrepancia
            _tr("q1", "a", "a", "", "q1"),
            _tr("q1", "b", "b", "", "q1"),
            _tr("q1", "a", "b", "", "q2"),
            _tr("q1", "b", "a", "", "q2"),
            # Fase 3: discrepancia ya encontrada; consumir el resto de w2 preservando |w1|=|w2|
            _tr("q2", "a", "a", "", "q2"),
            _tr("q2", "a", "b", "", "q2"),
            _tr("q2", "b", "a", "", "q2"),
            _tr("q2", "b", "b", "", "q2"),
            _tr("q2", "", "Z", "Z", "q3"),
        ],
        coordenadas={
            "q0": (110.0, 200.0),
            "q1": (310.0, 200.0),
            "q2": (510.0, 200.0),
            "q3": (700.0, 200.0),
        },
        nombre="ej350_w1w2_no_reversa",
        descripcion="Ej. 350 (Lista 5): L = {w1 w2 : |w1|=|w2| y w1 ≠ w2'} sobre {a,b} por estado final.",
    )


def construir_pda_351() -> AutomataPila:
    """Ej. 351: L = {ab(ab)^n b(ba)^n : n ∈ N} por estado final."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "q6"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "P"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q6"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            # Prefijo obligatorio ab
            _tr("q0", "a", "Z", "Z", "q1"),
            _tr("q1", "b", "Z", "Z", "q2"),
            # Bloques (ab)^n apilando P
            _tr("q2", "a", "Z", "Z", "q3"),
            _tr("q2", "a", "P", "P", "q3"),
            _tr("q3", "b", "Z", "PZ", "q2"),
            _tr("q3", "b", "P", "PP", "q2"),
            # Separador central b
            _tr("q2", "b", "Z", "Z", "q4"),
            _tr("q2", "b", "P", "P", "q4"),
            # Bloques (ba)^n desapilando P
            _tr("q4", "b", "P", "P", "q5"),
            _tr("q5", "a", "P", "", "q4"),
            # Aceptación cuando la pila vuelve a Z
            _tr("q4", "", "Z", "Z", "q6"),
        ],
        coordenadas={
            "q0": (80.0, 210.0),
            "q1": (200.0, 210.0),
            "q2": (330.0, 210.0),
            "q3": (330.0, 90.0),
            "q4": (490.0, 210.0),
            "q5": (490.0, 90.0),
            "q6": (660.0, 210.0),
        },
        nombre="ej351_ab_abn_b_ban",
        descripcion="Ej. 351 (Lista 5): L = {ab(ab)^n b(ba)^n : n ∈ N} por estado final.",
    )


def construir_pda_355_pila_vacia() -> AutomataPila:
    """Ej. 355 (Figura 1): Autómata P por pila vacía (Z representa α0 en JFLAP 7.1)."""
    return AutomataPila(
        estados=["A"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "0", "1"],
        inicial="A",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            _tr("A", "0", "Z", "00", "A"),
            _tr("A", "1", "Z", "11", "A"),
            _tr("A", "0", "0", "", "A"),
            _tr("A", "0", "1", "0", "A"),
            _tr("A", "1", "0", "1", "A"),
            _tr("A", "1", "1", "", "A"),
        ],
        coordenadas={"A": (320.0, 210.0)},
        nombre="ej355_pila_vacia",
        descripcion="Ej. 355 (Lista 5, Fig. 1): Autómata P por pila vacía (Z ≡ α0). Prueba ω = 1011.",
    )


def construir_pda_355_estado_final() -> AutomataPila:
    """Ej. 355 (Equivalente R): PDA por estado final tal que L(R) = N(P)."""
    return AutomataPila(
        estados=["S", "A", "F"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "X", "0", "1"],
        inicial="S",
        simbolo_inicial_pila="Z",
        aceptacion=["F"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            # Envolver fondo real Z con marcador α0 = X para detectar vaciado de P
            _tr("S", "", "Z", "XZ", "A"),
            _tr("A", "0", "X", "00", "A"),
            _tr("A", "1", "X", "11", "A"),
            _tr("A", "0", "0", "", "A"),
            _tr("A", "0", "1", "0", "A"),
            _tr("A", "1", "0", "1", "A"),
            _tr("A", "1", "1", "", "A"),
            # Cuando la pila interna de P se vacía, queda al descubierto Z -> aceptar en F
            _tr("A", "", "Z", "Z", "F"),
        ],
        coordenadas={"S": (120.0, 200.0), "A": (340.0, 200.0), "F": (560.0, 200.0)},
        nombre="ej355_R_estado_final",
        descripcion="Ej. 355 (Lista 5): Autómata R equivalente por estado final tal que L(R) = N(P).",
    )


def construir_pda_356_pila_vacia() -> AutomataPila:
    """Ej. 356 (Figura 2): Autómata P por pila vacía (Z representa α0 en JFLAP 7.1)."""
    return AutomataPila(
        estados=["A", "B"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "0", "1"],
        inicial="A",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            _tr("A", "0", "Z", "0", "A"),
            _tr("A", "1", "Z", "1", "A"),
            _tr("A", "0", "0", "", "A"),
            _tr("A", "0", "0", "11", "A"),
            _tr("A", "1", "1", "", "A"),
            _tr("A", "1", "1", "00", "B"),
            _tr("A", "0", "1", "", "B"),
            _tr("B", "1", "1", "11", "B"),
            _tr("B", "0", "0", "1", "B"),
            _tr("B", "0", "0", "00", "A"),
            _tr("B", "0", "1", "", "A"),
        ],
        coordenadas={"A": (220.0, 210.0), "B": (520.0, 210.0)},
        nombre="ej356_pila_vacia",
        descripcion="Ej. 356 (Lista 5, Fig. 2): Autómata P por pila vacía (Z ≡ α0). Prueba ω = 0010001.",
    )


def construir_pda_356_estado_final() -> AutomataPila:
    """Ej. 356 (Equivalente R): PDA por estado final tal que L(R) = N(P)."""
    return AutomataPila(
        estados=["S", "A", "B", "F"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "X", "0", "1"],
        inicial="S",
        simbolo_inicial_pila="Z",
        aceptacion=["F"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            _tr("S", "", "Z", "XZ", "A"),
            _tr("A", "0", "X", "0", "A"),
            _tr("A", "1", "X", "1", "A"),
            _tr("A", "0", "0", "", "A"),
            _tr("A", "0", "0", "11", "A"),
            _tr("A", "1", "1", "", "A"),
            _tr("A", "1", "1", "00", "B"),
            _tr("A", "0", "1", "", "B"),
            _tr("B", "1", "1", "11", "B"),
            _tr("B", "0", "0", "1", "B"),
            _tr("B", "0", "0", "00", "A"),
            _tr("B", "0", "1", "", "A"),
            _tr("A", "", "Z", "Z", "F"),
            _tr("B", "", "Z", "Z", "F"),
        ],
        coordenadas={
            "S": (90.0, 210.0),
            "A": (270.0, 210.0),
            "B": (490.0, 210.0),
            "F": (680.0, 210.0),
        },
        nombre="ej356_R_estado_final",
        descripcion="Ej. 356 (Lista 5): Autómata R equivalente por estado final tal que L(R) = N(P).",
    )


def construir_pda_357() -> AutomataPila:
    """Ej. 357: L = {a^n b^m a^n : m, n >= 1} por pila vacía."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "A"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            _tr("q0", "a", "Z", "AZ", "q1"),
            _tr("q1", "a", "A", "AA", "q1"),
            _tr("q1", "b", "A", "A", "q2"),
            _tr("q2", "b", "A", "A", "q2"),
            _tr("q2", "a", "A", "", "q3"),
            _tr("q3", "a", "A", "", "q3"),
            _tr("q3", "", "Z", "", "q3"),
        ],
        coordenadas={
            "q0": (100.0, 190.0),
            "q1": (290.0, 190.0),
            "q2": (480.0, 190.0),
            "q3": (670.0, 190.0),
        },
        nombre="ej357_anbman_pila_vacia",
        descripcion="Ej. 357 (Lista 5): L = {a^n b^m a^n : m, n >= 1} por pila vacía.",
    )


def construir_pda_358() -> AutomataPila:
    """Ej. 358: L = {a^n b^{2n} : n >= 1} por pila vacía."""
    return AutomataPila(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "A"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            _tr("q0", "a", "Z", "AAZ", "q1"),
            _tr("q1", "a", "A", "AAA", "q1"),
            _tr("q1", "b", "A", "", "q2"),
            _tr("q2", "b", "A", "", "q2"),
            _tr("q2", "", "Z", "", "q2"),
        ],
        coordenadas={"q0": (120.0, 190.0), "q1": (360.0, 190.0), "q2": (600.0, 190.0)},
        nombre="ej358_anb2n_pila_vacia",
        descripcion="Ej. 358 (Lista 5): L = {a^n b^{2n} : n >= 1} por pila vacía.",
    )


def construir_pda_359() -> AutomataPila:
    """Ej. 359: L = {a^m b^m c^n : m, n >= 1} por pila vacía."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3"],
        alfabeto_entrada=["a", "b", "c"],
        alfabeto_pila=["Z", "A"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            _tr("q0", "a", "Z", "AZ", "q1"),
            _tr("q1", "a", "A", "AA", "q1"),
            _tr("q1", "b", "A", "", "q2"),
            _tr("q2", "b", "A", "", "q2"),
            _tr("q2", "c", "Z", "Z", "q3"),
            _tr("q3", "c", "Z", "Z", "q3"),
            _tr("q3", "", "Z", "", "q3"),
        ],
        coordenadas={
            "q0": (100.0, 190.0),
            "q1": (290.0, 190.0),
            "q2": (480.0, 190.0),
            "q3": (670.0, 190.0),
        },
        nombre="ej359_ambmcn_pila_vacia",
        descripcion="Ej. 359 (Lista 5): L = {a^m b^m c^n : m, n >= 1} por pila vacía.",
    )


def construir_pda_360() -> AutomataPila:
    """Ej. 360: L = {a^n b^m a^n : m, n >= 1} por estado final."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3", "q4"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "A"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q4"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            _tr("q0", "a", "Z", "AZ", "q1"),
            _tr("q1", "a", "A", "AA", "q1"),
            _tr("q1", "b", "A", "A", "q2"),
            _tr("q2", "b", "A", "A", "q2"),
            _tr("q2", "a", "A", "", "q3"),
            _tr("q3", "a", "A", "", "q3"),
            _tr("q3", "", "Z", "Z", "q4"),
        ],
        coordenadas={
            "q0": (80.0, 190.0),
            "q1": (240.0, 190.0),
            "q2": (400.0, 190.0),
            "q3": (560.0, 190.0),
            "q4": (720.0, 190.0),
        },
        nombre="ej360_anbman_estado_final",
        descripcion="Ej. 360 (Lista 5): L = {a^n b^m a^n : m, n >= 1} por estado final.",
    )


def construir_pda_361b() -> AutomataPila:
    """Ej. 361(b): L = {a^m b^n : n < m} por pila vacía."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "A"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            _tr("q0", "a", "Z", "AZ", "q1"),
            _tr("q1", "a", "A", "AA", "q1"),
            _tr("q1", "b", "A", "", "q2"),
            _tr("q2", "b", "A", "", "q2"),
            _tr("q1", "", "A", "", "q3"),
            _tr("q2", "", "A", "", "q3"),
            _tr("q3", "", "A", "", "q3"),
            _tr("q3", "", "Z", "", "q3"),
        ],
        coordenadas={
            "q0": (100.0, 200.0),
            "q1": (300.0, 200.0),
            "q2": (490.0, 120.0),
            "q3": (670.0, 200.0),
        },
        nombre="ej361b_ambn_pila_vacia",
        descripcion="Ej. 361(b) (Lista 5): L = {a^m b^n : n < m} por pila vacía.",
    )


def construir_pda_361c() -> AutomataPila:
    """Ej. 361(c): L = {a^m b^n : n < m} por estado final."""
    return AutomataPila(
        estados=["q0", "q1", "q2", "q3"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "A"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q3"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            _tr("q0", "a", "Z", "AZ", "q1"),
            _tr("q1", "a", "A", "AA", "q1"),
            _tr("q1", "b", "A", "", "q2"),
            _tr("q2", "b", "A", "", "q2"),
            _tr("q1", "", "A", "A", "q3"),
            _tr("q2", "", "A", "A", "q3"),
        ],
        coordenadas={
            "q0": (100.0, 200.0),
            "q1": (300.0, 200.0),
            "q2": (490.0, 120.0),
            "q3": (670.0, 200.0),
        },
        nombre="ej361c_ambn_estado_final",
        descripcion="Ej. 361(c) (Lista 5): L = {a^m b^n : n < m} por estado final.",
    )


def construir_gic_361a() -> GramaticaIC:
    """Ej. 361(a): GIC para L = {a^m b^n : n < m}: S -> aSb | aA, A -> aA | λ."""
    return GramaticaIC(
        variables=["S", "A"],
        terminales=["a", "b"],
        inicial="S",
        producciones=[
            Produccion("S", "aSb"),
            Produccion("S", "aA"),
            Produccion("A", "aA"),
            Produccion("A", ""),
        ],
    )


def obtener_catalogo_pda() -> list[CasoCatalogoPDA]:
    """Devuelve el catálogo completo y ordenado de los PDA de la Práctica 6."""
    return [
        CasoCatalogoPDA(
            clave="anexo1",
            ejercicio="Anexo 1 / 2",
            titulo="Anexo 1: L = {a^n b^n | n ≥ 1}",
            archivo_jff="anexo1_anbn.jff",
            lenguaje="L = {a^n b^n | n ≥ 1}",
            criterio_texto="Estado final (F = {q2})",
            pda=construir_pda_anexo1(),
            cadenas_aceptadas=("ab", "aabb", "aaabbb", "aaaaaaabbbbbbb"),
            cadenas_rechazadas=("", "a", "b", "aab", "abb", "aba", "ba"),
            cadena_demo_aceptada="aabb",
            cadena_demo_rechazada="aab",
            notas="Ejemplo base del Anexo 1 y Anexo 2 de la Práctica 6 (Z representa el fondo X).",
        ),
        CasoCatalogoPDA(
            clave="ej345",
            ejercicio="Ej. 345 (y 352)",
            titulo="Ej. 345: L = {0^n 1^n : n ∈ N}",
            archivo_jff="ej345_0n1n.jff",
            lenguaje="L = {0^n 1^n : n ∈ N}",
            criterio_texto="Estado final (F = {q2})",
            pda=construir_pda_345(),
            cadenas_aceptadas=("", "01", "0011", "000111"),
            cadenas_rechazadas=("0", "1", "00111", "001", "10", "0101"),
            cadena_demo_aceptada="0011",
            cadena_demo_rechazada="00111",
            notas="Incluye el caso de descripciones instantáneas del Ejercicio 352 (ω = 00111).",
        ),
        CasoCatalogoPDA(
            clave="ej346",
            ejercicio="Ej. 346 (y 353, 354)",
            titulo="Ej. 346: L = {a^i b^j c^k : i = j ó j = k}",
            archivo_jff="ej346_aibjck.jff",
            lenguaje="L = {a^i b^j c^k : i = j ó j = k}",
            criterio_texto="Estado final (F = {q3, q7})",
            pda=construir_pda_346(),
            cadenas_aceptadas=("", "ab", "bc", "aabbcc", "aabbc", "abbcc", "aaa", "ccc"),
            cadenas_rechazadas=("b", "aaabbc", "aabcc", "abbc", "ba", "cba"),
            cadena_demo_aceptada="aabbcc",
            cadena_demo_rechazada="aaabbc",
            notas="PDA no determinista con dos ramas; cubre Ej. 353 (aabbcc) y Ej. 354 (aaabbc).",
        ),
        CasoCatalogoPDA(
            clave="ej347",
            ejercicio="Ej. 347",
            titulo="Ej. 347: Doble de ceros que de unos",
            archivo_jff="ej347_doble_ceros_que_unos.jff",
            lenguaje="L = {w ∈ {0,1}* : |w|_0 = 2|w|_1}",
            criterio_texto="Estado final (F = {qf})",
            pda=construir_pda_347(),
            cadenas_aceptadas=("", "001", "010", "100", "010100", "110000", "000011"),
            cadenas_rechazadas=("0", "1", "01", "10", "0001", "0011", "011"),
            cadena_demo_aceptada="010100",
            cadena_demo_rechazada="0011",
            notas="Cada 0 aporta +1 (C) y cada 1 aporta -2 (UU) usando estado auxiliar q1.",
        ),
        CasoCatalogoPDA(
            clave="ej348",
            ejercicio="Ej. 348",
            titulo="Ej. 348: Prefijos con #0 ≥ #1",
            archivo_jff="ej348_prefijos_ceros_ge_unos.jff",
            lenguaje="L = {w ∈ {0,1}* : ∀k, |π_k|_0 ≥ |π_k|_1}",
            criterio_texto="Estado final (F = {q0})",
            pda=construir_pda_348(),
            cadenas_aceptadas=("", "0", "00", "01", "0011", "0101", "001011"),
            cadenas_rechazadas=("1", "011", "00111", "10", "010110"),
            cadena_demo_aceptada="001011",
            cadena_demo_rechazada="011",
            notas="Bloquea de inmediato cualquier prefijo donde un 1 no tenga un 0 previo disponible.",
        ),
        CasoCatalogoPDA(
            clave="ej349",
            ejercicio="Ej. 349",
            titulo="Ej. 349: L = {a^n b^m c^{n+m} : n, m ∈ N}",
            archivo_jff="ej349_anbmcnm.jff",
            lenguaje="L = {a^n b^m c^{n+m} : n, m ∈ N}",
            criterio_texto="Estado final (F = {q3})",
            pda=construir_pda_349(),
            cadenas_aceptadas=("", "ac", "bc", "abcc", "aabccc", "aabbcccc"),
            cadenas_rechazadas=("a", "b", "c", "ab", "abc", "aabcc", "bac", "abccc"),
            cadena_demo_aceptada="aabccc",
            cadena_demo_rechazada="aabcc",
            notas="Apila una marca X por cada a y por cada b; desapila una X por cada c.",
        ),
        CasoCatalogoPDA(
            clave="ej350",
            ejercicio="Ej. 350",
            titulo="Ej. 350: L = {ω1ω2 : |ω1|=|ω2|, ω1 ≠ ω2'}",
            archivo_jff="ej350_w1w2_no_reversa.jff",
            lenguaje="L = {ω1 ω2 ∈ {a,b}* : |ω1| = |ω2| ∧ ω1 ≠ ω2'}",
            criterio_texto="Estado final (F = {q3})",
            pda=construir_pda_350(),
            cadenas_aceptadas=("ab", "ba", "aabb", "abab", "aaab", "baba"),
            cadenas_rechazadas=("", "a", "aa", "bb", "abba", "baab", "aba", "aaaa"),
            cadena_demo_aceptada="abab",
            cadena_demo_rechazada="abba",
            notas="No determinista: adivina el punto medio y exige al menos una discrepancia entre ω1 y ω2'.",
        ),
        CasoCatalogoPDA(
            clave="ej351",
            ejercicio="Ej. 351",
            titulo="Ej. 351: L = {ab(ab)^n b(ba)^n : n ∈ N}",
            archivo_jff="ej351_ab_abn_b_ban.jff",
            lenguaje="L = {ab(ab)^n b(ba)^n : n ∈ N}",
            criterio_texto="Estado final (F = {q6})",
            pda=construir_pda_351(),
            cadenas_aceptadas=("abb", "ababbba", "abababbbaba", "ababababbbababa"),
            cadenas_rechazadas=("", "ab", "abbb", "ababba", "ababbbaba", "ababb"),
            cadena_demo_aceptada="ababbba",
            cadena_demo_rechazada="ababba",
            notas="Lee ab obligatorio, apila P por cada bloque ab, lee b central y desapila P por cada ba.",
        ),
        CasoCatalogoPDA(
            clave="ej355",
            ejercicio="Ej. 355 (Fig. 1)",
            titulo="Ej. 355: Autómata P de Figura 1 (pila vacía)",
            archivo_jff="ej355_pila_vacia.jff",
            lenguaje="N(P) dado por Figura 1 (ω = 1011)",
            criterio_texto="Pila vacía (F = ∅)",
            pda=construir_pda_355_pila_vacia(),
            cadenas_aceptadas=("000", "111", "0110", "1001", "10111"),
            cadenas_rechazadas=("", "0", "1", "00", "11", "1011", "0100"),
            cadena_demo_aceptada="0110",
            cadena_demo_rechazada="1011",
            notas="Representa exactamente la Figura 1 de Lista 5 (Z ≡ α0). ω = 1011 queda con pila 1 (rechazada).",
        ),
        CasoCatalogoPDA(
            clave="ej355_R",
            ejercicio="Ej. 355 (Equiv. R)",
            titulo="Ej. 355: Autómata R equivalente (estado final)",
            archivo_jff="ej355_R_estado_final.jff",
            lenguaje="L(R) = N(P) de Figura 1",
            criterio_texto="Estado final (F = {F})",
            pda=construir_pda_355_estado_final(),
            cadenas_aceptadas=("000", "111", "0110", "1001", "10111"),
            cadenas_rechazadas=("", "0", "1", "00", "11", "1011", "0100"),
            cadena_demo_aceptada="0110",
            cadena_demo_rechazada="1011",
            notas="Construcción estándar N(P) → L(R) usando fondo protegido Z y marcador X ≡ α0.",
        ),
        CasoCatalogoPDA(
            clave="ej356",
            ejercicio="Ej. 356 (Fig. 2)",
            titulo="Ej. 356: Autómata P de Figura 2 (pila vacía)",
            archivo_jff="ej356_pila_vacia.jff",
            lenguaje="N(P) dado por Figura 2 (ω = 0010001)",
            criterio_texto="Pila vacía (F = ∅)",
            pda=construir_pda_356_pila_vacia(),
            cadenas_aceptadas=("00", "11", "10", "0010", "0010001"),
            cadenas_rechazadas=("", "0", "1", "01", "111", "0001"),
            cadena_demo_aceptada="0010001",
            cadena_demo_rechazada="01",
            notas="Representa exactamente la Figura 2 de Lista 5 (Z ≡ α0). ω = 0010001 es aceptada por pila vacía.",
        ),
        CasoCatalogoPDA(
            clave="ej356_R",
            ejercicio="Ej. 356 (Equiv. R)",
            titulo="Ej. 356: Autómata R equivalente (estado final)",
            archivo_jff="ej356_R_estado_final.jff",
            lenguaje="L(R) = N(P) de Figura 2",
            criterio_texto="Estado final (F = {F})",
            pda=construir_pda_356_estado_final(),
            cadenas_aceptadas=("00", "11", "10", "0010", "0010001"),
            cadenas_rechazadas=("", "0", "1", "01", "111", "0001"),
            cadena_demo_aceptada="0010001",
            cadena_demo_rechazada="01",
            notas="Construcción estándar N(P) → L(R) usando fondo protegido Z y marcador X ≡ α0.",
        ),
        CasoCatalogoPDA(
            clave="ej357",
            ejercicio="Ej. 357",
            titulo="Ej. 357: L = {a^n b^m a^n : m, n ≥ 1} (pila vacía)",
            archivo_jff="ej357_anbman_pila_vacia.jff",
            lenguaje="L = {a^n b^m a^n : m, n ≥ 1}",
            criterio_texto="Pila vacía (F = ∅)",
            pda=construir_pda_357(),
            cadenas_aceptadas=("aba", "abba", "aabaa", "aabbaa", "aaabaaa"),
            cadenas_rechazadas=("", "aa", "b", "ab", "ba", "aaba", "abaa", "ababa"),
            cadena_demo_aceptada="aabbaa",
            cadena_demo_rechazada="aaba",
            notas="Aceptación por pila vacía vaciando Z mediante λ al completar los a finales.",
        ),
        CasoCatalogoPDA(
            clave="ej358",
            ejercicio="Ej. 358",
            titulo="Ej. 358: L = {a^n b^{2n} : n ≥ 1} (pila vacía)",
            archivo_jff="ej358_anb2n_pila_vacia.jff",
            lenguaje="L = {a^n b^{2n} : n ≥ 1}",
            criterio_texto="Pila vacía (F = ∅)",
            pda=construir_pda_358(),
            cadenas_aceptadas=("abb", "aabbbb", "aaabbbbbb"),
            cadenas_rechazadas=("", "a", "b", "ab", "aabb", "abbb", "aabbb", "bba"),
            cadena_demo_aceptada="aabbbb",
            cadena_demo_rechazada="aabb",
            notas="Apila dos A por cada a y desapila una A por cada b; vacía Z al terminar.",
        ),
        CasoCatalogoPDA(
            clave="ej359",
            ejercicio="Ej. 359",
            titulo="Ej. 359: L = {a^m b^m c^n : m, n ≥ 1} (pila vacía)",
            archivo_jff="ej359_ambmcn_pila_vacia.jff",
            lenguaje="L = {a^m b^m c^n : m, n ≥ 1}",
            criterio_texto="Pila vacía (F = ∅)",
            pda=construir_pda_359(),
            cadenas_aceptadas=("abc", "abcc", "aabbc", "aabbccc"),
            cadenas_rechazadas=("", "ab", "bc", "ac", "aabcc", "abbc", "abca"),
            cadena_demo_aceptada="aabbccc",
            cadena_demo_rechazada="aabcc",
            notas="Empareja a^m con b^m y exige al menos una c antes de vaciar Z.",
        ),
        CasoCatalogoPDA(
            clave="ej360",
            ejercicio="Ej. 360",
            titulo="Ej. 360: L = {a^n b^m a^n : m, n ≥ 1} (estado final)",
            archivo_jff="ej360_anbman_estado_final.jff",
            lenguaje="L = {a^n b^m a^n : m, n ≥ 1}",
            criterio_texto="Estado final (F = {q4})",
            pda=construir_pda_360(),
            cadenas_aceptadas=("aba", "abba", "aabaa", "aabbaa", "aaabaaa"),
            cadenas_rechazadas=("", "aa", "b", "ab", "ba", "aaba", "abaa", "ababa"),
            cadena_demo_aceptada="aabbaa",
            cadena_demo_rechazada="abaa",
            notas="Versión por estado final equivalente al Ejercicio 357.",
        ),
        CasoCatalogoPDA(
            clave="ej361b",
            ejercicio="Ej. 361(b)",
            titulo="Ej. 361(b): L = {a^m b^n : n < m} (pila vacía)",
            archivo_jff="ej361b_ambn_pila_vacia.jff",
            lenguaje="L = {a^m b^n : n < m}",
            criterio_texto="Pila vacía (F = ∅)",
            pda=construir_pda_361b(),
            cadenas_aceptadas=("a", "aa", "aab", "aaab", "aaabb", "aaaabbb"),
            cadenas_rechazadas=("", "b", "ab", "aabb", "abb", "aabbb", "aba"),
            cadena_demo_aceptada="aaabb",
            cadena_demo_rechazada="aabb",
            notas="Exige al menos una A remanente en pila antes de pasar a q3 y vaciar la pila.",
        ),
        CasoCatalogoPDA(
            clave="ej361c",
            ejercicio="Ej. 361(c)",
            titulo="Ej. 361(c): L = {a^m b^n : n < m} (estado final)",
            archivo_jff="ej361c_ambn_estado_final.jff",
            lenguaje="L = {a^m b^n : n < m}",
            criterio_texto="Estado final (F = {q3})",
            pda=construir_pda_361c(),
            cadenas_aceptadas=("a", "aa", "aab", "aaab", "aaabb", "aaaabbb"),
            cadenas_rechazadas=("", "b", "ab", "aabb", "abb", "aabbb", "aba"),
            cadena_demo_aceptada="aaabb",
            cadena_demo_rechazada="aabb",
            notas="Versión por estado final equivalente a 361(a) y 361(b).",
        ),
    ]


def obtener_caso_por_clave(clave: str) -> CasoCatalogoPDA:
    """Busca un caso del catálogo por su clave."""
    for caso in obtener_catalogo_pda():
        if caso.clave == clave:
            return caso
    raise KeyError(f"Caso de PDA no encontrado: '{clave}'")


def generar_archivos_practica6() -> list[Path]:
    """Genera todos los archivos `.jff` de la Práctica 6 en `automatas/practica6/` y `gramaticas/practica6/`."""
    DIR_PDA_P6.mkdir(parents=True, exist_ok=True)
    DIR_GRAM_P6.mkdir(parents=True, exist_ok=True)
    generados: list[Path] = []
    for caso in obtener_catalogo_pda():
        ruta = DIR_PDA_P6 / caso.archivo_jff
        guardar_pda(caso.pda, ruta)
        generados.append(ruta)

    ruta_gic = DIR_GRAM_P6 / "ej361a_ambn_gic.jff"
    guardar_gramatica_jff(construir_gic_361a(), ruta_gic)
    generados.append(ruta_gic)
    return generados


if __name__ == "__main__":
    archivos = generar_archivos_practica6()
    print(f"Generados {len(archivos)} archivos .jff de la Práctica 6:")
    for a in archivos:
        print(f"  - {a.relative_to(RAIZ_PROYECTO)}")
