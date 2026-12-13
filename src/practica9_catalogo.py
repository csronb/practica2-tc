"""Módulo `practica9_catalogo.py`: Catálogo oficial de la Práctica 9 (MTU en JFLAP y 18 casos).

Define:
- Las 3 Máquinas de Turing distintas del Ejercicio 2 (todas se detienen con toda entrada):
  1. `m1_palindromos`: Reconocedor de formato — Palíndromos sobre {a, b} (`L1 = {w ∈ {a,b}* | w = w^R}`).
  2. `m2_lenguaje_regular_0star1star`: Lenguaje regular sencillo `0*1*` (usa movimiento `S = 111`).
  3. `m3_suma_binaria`: Operación aritmética simple — Suma en binario `x+y` (rechaza entradas mal formadas).
- Las 18 entradas de prueba (3 aceptadas + 3 no aceptadas por máquina), sus codificaciones ⟨M, w⟩
  y los resultados esperados (veredicto y cinta final).
- Los casos de referencia de la presentación de Unidad III:
  - Ejemplo CS 154 con `w = ab` (diapositivas 198–203 y 212–222).
  - Máquina `0^n 1^n` de Hopcroft (diapositivas 208, 223–224).
  - Máquina `0^+ 1` de Copstein–Melo y su versión corregida (diapositivas 225–226).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

try:
    from turing import (
        VEREDICTO_ACEPTADA,
        VEREDICTO_RECHAZADA,
        MaquinaTuring,
        ReglaCinta,
        TransicionMT,
        guardar_mt_jff,
    )
    from utm import (
        RAIZ_PROYECTO,
        RUTA_COPSTEIN_JFLAP71,
        RUTA_MTU_P9_DEFECTO,
        codificar_esquema_p9,
    )
except ImportError:  # pragma: no cover
    from src.turing import (
        VEREDICTO_ACEPTADA,
        VEREDICTO_RECHAZADA,
        MaquinaTuring,
        ReglaCinta,
        TransicionMT,
        guardar_mt_jff,
    )
    from src.utm import (
        RAIZ_PROYECTO,
        RUTA_COPSTEIN_JFLAP71,
        RUTA_MTU_P9_DEFECTO,
        codificar_esquema_p9,
    )


DIR_MT_P9 = RAIZ_PROYECTO / "automatas" / "practica9"
RUTA_CODIFICACIONES_18 = DIR_MT_P9 / "codificaciones_18_casos.txt"


@dataclass(frozen=True)
class CasoEntradaP9:
    """Una de las 18 corridas del Ejercicio 2 (entrada w, veredicto y cinta esperada)."""

    id_caso: int
    clave_maquina: str
    entrada: str
    esperado_aceptar: bool
    cinta_final_esperada: str | None
    justificacion: str

    @property
    def veredicto_esperado(self) -> str:
        return VEREDICTO_ACEPTADA if self.esperado_aceptar else VEREDICTO_RECHAZADA

    @property
    def salida_transductor_esperada(self) -> str:
        return "A" if self.esperado_aceptar else "R"


@dataclass(frozen=True)
class MaquinaCatalogoP9:
    """Descripción formal, archivo `.jff` y los 6 casos de prueba de una MT del Ejercicio 2."""

    clave: str
    titulo: str
    categoria: str
    archivo_jff: str
    descripcion: str
    lenguaje_o_funcion: str
    maquina: MaquinaTuring
    casos: tuple[CasoEntradaP9, ...]


def _tr(origen: str, lee: str, destino: str, escribe: str, mov: str) -> TransicionMT:
    return TransicionMT(origen, destino, (ReglaCinta(lee, escribe, mov),))


def construir_m1_palindromos() -> MaquinaCatalogoP9:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "q6"],
        alfabeto_entrada=["a", "b"],
        alfabeto_cinta=["B", "a", "b"],
        inicial="q0",
        aceptacion=["q6"],
        transiciones=[
            _tr("q0", "a", "q1", "B", "R"),
            _tr("q0", "b", "q2", "B", "R"),
            _tr("q0", "B", "q6", "B", "S"),
            _tr("q1", "a", "q1", "a", "R"),
            _tr("q1", "b", "q1", "b", "R"),
            _tr("q1", "B", "q3", "B", "L"),
            _tr("q2", "a", "q2", "a", "R"),
            _tr("q2", "b", "q2", "b", "R"),
            _tr("q2", "B", "q4", "B", "L"),
            _tr("q3", "a", "q5", "B", "L"),
            _tr("q3", "B", "q6", "B", "S"),
            _tr("q4", "b", "q5", "B", "L"),
            _tr("q4", "B", "q6", "B", "S"),
            _tr("q5", "a", "q5", "a", "L"),
            _tr("q5", "b", "q5", "b", "L"),
            _tr("q5", "B", "q0", "B", "R"),
        ],
        simbolo_blanco="B",
        nombre="M1 — Palíndromos sobre {a, b}",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (90.0, 220.0),
            "q1": (270.0, 80.0),
            "q2": (270.0, 360.0),
            "q3": (480.0, 80.0),
            "q4": (480.0, 360.0),
            "q5": (670.0, 220.0),
            "q6": (375.0, 155.0),
        },
    )
    casos = (
        CasoEntradaP9(1, "m1", "", True, "", "Cadena vacía λ es palíndromo (longitud 0)."),
        CasoEntradaP9(2, "m1", "aba", True, "", "Palíndromo de longitud impar (a-b-a)."),
        CasoEntradaP9(3, "m1", "abba", True, "", "Palíndromo de longitud par (a-b-b-a)."),
        CasoEntradaP9(4, "m1", "ab", False, "b", "Extremos distintos (a ≠ b); se detiene en q3."),
        CasoEntradaP9(5, "m1", "aab", False, "ab", "Primero 'a' no coincide con último 'b'; se detiene en q3."),
        CasoEntradaP9(6, "m1", "abbb", False, "bbb", "Primero 'a' no coincide con último 'b'; se detiene en q3."),
    )
    return MaquinaCatalogoP9(
        clave="m1",
        titulo="M1 — Palíndromos sobre {a, b} (Formato)",
        categoria="Reconocedor de formato",
        archivo_jff="m1_palindromos.jff",
        descripcion=(
            "Borra recursivamente el primer y último símbolo verificando que coincidan. "
            "Acepta en q6 (con movimiento S) si la cinta queda vacía o con un único símbolo central; "
            "rechaza deteniéndose en q3 o q4 ante cualquier discrepancia. Se detiene con toda entrada en O(|w|²)."
        ),
        lenguaje_o_funcion="L₁ = { w ∈ {a, b}* | w = w^R }",
        maquina=mt,
        casos=casos,
    )


def construir_m2_regular_0star1star() -> MaquinaCatalogoP9:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["B", "0", "1"],
        inicial="q0",
        aceptacion=["q2"],
        transiciones=[
            _tr("q0", "0", "q0", "0", "R"),
            _tr("q0", "1", "q1", "1", "R"),
            _tr("q0", "B", "q2", "B", "S"),
            _tr("q1", "1", "q1", "1", "R"),
            _tr("q1", "B", "q2", "B", "S"),
        ],
        simbolo_blanco="B",
        nombre="M2 — Lenguaje regular 0*1*",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (130.0, 200.0),
            "q1": (360.0, 120.0),
            "q2": (360.0, 290.0),
        },
    )
    casos = (
        CasoEntradaP9(7, "m2", "", True, "", "Cadena vacía λ ∈ 0*1* (m=0, n=0)."),
        CasoEntradaP9(8, "m2", "001", True, "001", "Pertenece a 0*1* (m=2, n=1)."),
        CasoEntradaP9(9, "m2", "0011", True, "0011", "Pertenece a 0*1* (m=2, n=2)."),
        CasoEntradaP9(10, "m2", "10", False, "10", "Aparece un 0 después de un 1; se detiene en q1."),
        CasoEntradaP9(11, "m2", "010", False, "010", "Aparece un 0 tras el bloque de 1s; se detiene en q1."),
        CasoEntradaP9(12, "m2", "1101", False, "1101", "Contiene la subcadena 10; se detiene en q1."),
    )
    return MaquinaCatalogoP9(
        clave="m2",
        titulo="M2 — Lenguaje regular 0*1*",
        categoria="Lenguaje regular",
        archivo_jff="m2_lenguaje_regular_0star1star.jff",
        descripcion=(
            "Recorre primero todos los 0 en q0 y luego todos los 1 en q1; al leer el blanco B "
            "acepta en q2 usando el movimiento estacionario S (codificado como 111 en la MTU). "
            "Si aparece un 0 estando en q1 se detiene sin aceptar. Siempre termina en ≤ |w|+1 pasos."
        ),
        lenguaje_o_funcion="L₂ = { 0^m 1^n | m ≥ 0, n ≥ 0 }",
        maquina=mt,
        casos=casos,
    )


def construir_m3_suma_binaria() -> MaquinaCatalogoP9:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9"],
        alfabeto_entrada=["0", "1", "+"],
        alfabeto_cinta=["B", "0", "1", "+"],
        inicial="q0",
        aceptacion=["q9"],
        transiciones=[
            # Fase 1: validación estricta {0,1}+ '+' {0,1}+
            _tr("q0", "0", "q1", "0", "R"),
            _tr("q0", "1", "q1", "1", "R"),
            _tr("q1", "0", "q1", "0", "R"),
            _tr("q1", "1", "q1", "1", "R"),
            _tr("q1", "+", "q2", "+", "R"),
            _tr("q2", "0", "q3", "0", "R"),
            _tr("q2", "1", "q3", "1", "R"),
            _tr("q3", "0", "q3", "0", "R"),
            _tr("q3", "1", "q3", "1", "R"),
            _tr("q3", "B", "q4", "B", "L"),
            # Fase 2: decrementar el segundo sumando y en binario
            _tr("q4", "0", "q4", "1", "L"),
            _tr("q4", "1", "q5", "0", "L"),
            _tr("q4", "+", "q8", "B", "R"),
            # Fase 3: retroceder hasta '+'
            _tr("q5", "0", "q5", "0", "L"),
            _tr("q5", "1", "q5", "1", "L"),
            _tr("q5", "+", "q6", "+", "L"),
            # Fase 4: incrementar el primer sumando x en binario (con acarreo a la izquierda)
            _tr("q6", "1", "q6", "0", "L"),
            _tr("q6", "0", "q7", "1", "R"),
            _tr("q6", "B", "q7", "1", "R"),
            # Fase 5: regresar al extremo derecho de y
            _tr("q7", "0", "q7", "0", "R"),
            _tr("q7", "1", "q7", "1", "R"),
            _tr("q7", "+", "q7", "+", "R"),
            _tr("q7", "B", "q4", "B", "L"),
            # Fase 6: limpiar '+' y unos residuales de y=0, aceptar en q9 con S
            _tr("q8", "1", "q8", "B", "R"),
            _tr("q8", "B", "q9", "B", "S"),
        ],
        simbolo_blanco="B",
        nombre="M3 — Suma en binario (x+y)",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (80.0, 90.0),
            "q1": (220.0, 90.0),
            "q2": (360.0, 90.0),
            "q3": (500.0, 90.0),
            "q4": (640.0, 165.0),
            "q5": (490.0, 250.0),
            "q6": (330.0, 330.0),
            "q7": (490.0, 390.0),
            "q8": (730.0, 330.0),
            "q9": (890.0, 330.0),
        },
    )
    casos = (
        CasoEntradaP9(13, "m3", "1+0", True, "1", "Suma válida: 1₂ + 0₂ = 1₂ (1 + 0 = 1)."),
        CasoEntradaP9(14, "m3", "1+1", True, "10", "Suma válida con acarreo a izquierda: 1₂ + 1₂ = 10₂ (1 + 1 = 2)."),
        CasoEntradaP9(15, "m3", "10+1", True, "11", "Suma válida: 10₂ + 1₂ = 11₂ (2 + 1 = 3)."),
        CasoEntradaP9(16, "m3", "+1", False, "+1", "Entrada mal formada: falta el primer sumando (se detiene en q0)."),
        CasoEntradaP9(17, "m3", "1+", False, "1+", "Entrada mal formada: falta el segundo sumando (se detiene en q2)."),
        CasoEntradaP9(18, "m3", "1+0+1", False, "1+0+1", "Entrada mal formada: operador '+' duplicado (se detiene en q3)."),
    )
    return MaquinaCatalogoP9(
        clave="m3",
        titulo="M3 — Suma en binario x+y (Aritmética)",
        categoria="Operación aritmética",
        archivo_jff="m3_suma_binaria.jff",
        descripcion=(
            "Valida el formato {0,1}^+ '+' {0,1}^+ (rechazando entradas mal formadas) y luego suma "
            "decrementando repetidamente el operando derecho y en binario mientras incrementa el operando "
            "izquierdo x (expandiendo a la izquierda en caso de acarreo). Cuando y llega a 0 borra '+' y "
            "los bits auxiliares, dejando el resultado binario x+y y aceptando en q9 con S."
        ),
        lenguaje_o_funcion="f(x+y) = binario(val(x) + val(y)), con x, y ∈ {0, 1}^+",
        maquina=mt,
        casos=casos,
    )


def construir_mt_ejemplo_cs154() -> MaquinaTuring:
    """Ejemplo de las diapositivas 198–203 y 212–222 (M con q5, q2 y w = ab)."""
    return MaquinaTuring(
        estados=["q5", "q2"],
        alfabeto_entrada=["a", "b"],
        alfabeto_cinta=["B", "a", "b"],
        inicial="q5",
        aceptacion=["q2"],
        transiciones=[
            _tr("q5", "a", "q5", "b", "R"),
            _tr("q5", "b", "q5", "b", "L"),
            _tr("q5", "B", "q2", "B", "R"),
        ],
        simbolo_blanco="B",
        nombre="Ejemplo CS 154 (diapositivas 198–203)",
        permitir_movimiento_s=False,
    )


def construir_mt_hopcroft_0n1n() -> MaquinaTuring:
    """Máquina 0^n 1^n de Hopcroft fig. 8.9 (diapositivas 208, 223–224)."""
    return MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["B", "0", "1", "X", "Y"],
        inicial="q0",
        aceptacion=["q4"],
        transiciones=[
            _tr("q0", "0", "q1", "X", "R"),
            _tr("q0", "Y", "q3", "Y", "R"),
            _tr("q1", "0", "q1", "0", "R"),
            _tr("q1", "Y", "q1", "Y", "R"),
            _tr("q1", "1", "q2", "Y", "L"),
            _tr("q2", "0", "q2", "0", "L"),
            _tr("q2", "Y", "q2", "Y", "L"),
            _tr("q2", "X", "q0", "X", "R"),
            _tr("q3", "Y", "q3", "Y", "R"),
            _tr("q3", "B", "q4", "B", "R"),
        ],
        simbolo_blanco="B",
        nombre="Hopcroft 0^n 1^n (diapositiva 223)",
        permitir_movimiento_s=False,
    )


def construir_mt_copstein_ej2() -> MaquinaTuring:
    """Ejemplo 2 de Copstein–Melo (diapositivas 225–226): reconoce 0^+1{0,1}* en MT ordinaria."""
    return MaquinaTuring(
        estados=["q1", "q2", "q3"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["B", "0", "1"],
        inicial="q1",
        aceptacion=["q3"],
        transiciones=[
            _tr("q1", "0", "q2", "0", "R"),
            _tr("q2", "0", "q2", "0", "R"),
            _tr("q2", "1", "q3", "1", "R"),
        ],
        simbolo_blanco="B",
        nombre="Copstein–Melo Ejemplo 2 (diapositiva 225)",
        permitir_movimiento_s=False,
    )


def construir_mt_copstein_ej2_corregida() -> MaquinaTuring:
    """Versión ajustada del Ejemplo 2 para reconocer exactamente 0^+1 verificando blanco tras '1'."""
    return MaquinaTuring(
        estados=["q1", "q2", "q3", "q4"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["B", "0", "1"],
        inicial="q1",
        aceptacion=["q4"],
        transiciones=[
            _tr("q1", "0", "q2", "0", "R"),
            _tr("q2", "0", "q2", "0", "R"),
            _tr("q2", "1", "q3", "1", "R"),
            _tr("q3", "B", "q4", "B", "S"),
        ],
        simbolo_blanco="B",
        nombre="Copstein–Melo Ejemplo 2 corregida (0^+1 exacto)",
        permitir_movimiento_s=True,
    )


def obtener_catalogo_practica9() -> tuple[MaquinaCatalogoP9, ...]:
    """Devuelve las 3 Máquinas de Turing del Ejercicio 2 (18 casos de prueba en total)."""
    return (
        construir_m1_palindromos(),
        construir_m2_regular_0star1star(),
        construir_m3_suma_binaria(),
    )


def obtener_18_casos_practica9() -> list[tuple[MaquinaCatalogoP9, CasoEntradaP9, str]]:
    """Devuelve la lista plana de los 18 casos `(maquina_cat, caso, codigo_M_w)`."""
    lista: list[tuple[MaquinaCatalogoP9, CasoEntradaP9, str]] = []
    for mc in obtener_catalogo_practica9():
        for caso in mc.casos:
            cod = codificar_esquema_p9(mc.maquina, caso.entrada)
            lista.append((mc, caso, cod.codigo_completo))
    return lista


def generar_archivos_practica9() -> tuple[list[Path], Path]:
    """Exporta los archivos `.jff` de las 3 máquinas y el archivo de las 18 codificaciones."""
    DIR_MT_P9.mkdir(parents=True, exist_ok=True)
    rutas_jff: list[Path] = []
    lineas_txt: list[str] = [
        "# Práctica 9 — 18 Codificaciones <M, w> para la Máquina de Turing Universal (JFLAP 7.1)",
        "# MTU: automatas/practica9/mtu_universal_jflap71.jff",
        "# Esquema: [w] D<orig>0<lee>0<dest>0<esc>0<mov> ... F[<finales>]",
        "#   Estados: q0=1, q1=11, ... | Símbolos: B=1, Σ/Γ=11,111,... | Movimientos: L=1, R=11, S=111",
        "#   Veredicto en JFLAP (Multiple Run Transducer / Step by BuildingBlock): A = Acepta, R = Rechaza",
        "",
    ]

    for mc in obtener_catalogo_practica9():
        ruta_m = guardar_mt_jff(mc.maquina, DIR_MT_P9 / mc.archivo_jff)
        rutas_jff.append(ruta_m)
        cod_base = codificar_esquema_p9(mc.maquina, "")
        lineas_txt.append(f"# === {mc.titulo} ({mc.archivo_jff}) ===")
        for ln_leg in cod_base.leyenda_texto.splitlines():
            lineas_txt.append(f"# {ln_leg}")
        for caso in mc.casos:
            cod = codificar_esquema_p9(mc.maquina, caso.entrada)
            w_vis = "λ" if caso.entrada == "" else caso.entrada
            lineas_txt.append(
                f"# Caso {caso.id_caso:02d} | {mc.clave.upper()} | w={w_vis} | "
                f"Esperado={caso.veredicto_esperado} ({caso.salida_transductor_esperada}) | "
                f"Longitud={len(cod.codigo_completo)} | {caso.justificacion}"
            )
            lineas_txt.append(cod.codigo_completo)
        lineas_txt.append("")

    RUTA_CODIFICACIONES_18.write_text("\n".join(lineas_txt), encoding="utf-8")
    return rutas_jff, RUTA_CODIFICACIONES_18


__all__ = [
    "DIR_MT_P9",
    "RUTA_CODIFICACIONES_18",
    "RUTA_COPSTEIN_JFLAP71",
    "RUTA_MTU_P9_DEFECTO",
    "CasoEntradaP9",
    "MaquinaCatalogoP9",
    "construir_m1_palindromos",
    "construir_m2_regular_0star1star",
    "construir_m3_suma_binaria",
    "construir_mt_copstein_ej2",
    "construir_mt_copstein_ej2_corregida",
    "construir_mt_ejemplo_cs154",
    "construir_mt_hopcroft_0n1n",
    "generar_archivos_practica9",
    "obtener_18_casos_practica9",
    "obtener_catalogo_practica9",
]
