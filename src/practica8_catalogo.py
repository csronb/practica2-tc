"""Módulo `practica8_catalogo.py`: Catálogo oficial de las 16 Máquinas de Turing (Lista 7, 2027-1).

Incluye:
- Máquinas de una cinta: ejercicios 393 a 406 (14 máquinas).
- Máquinas multicinta: ejercicios 407 (3 cintas) y 408 (2 cintas).
- Máquina de prueba que nunca se detiene (`mt_no_detiene`) para validar el estado `INCONCLUSO`.
- Generador determinista de los 16 archivos `.jff` en `automatas/practica8/` con los mismos
  nombres y definiciones formales de la 7.ª Lista de Problemas y Ejercicios.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

try:
    from turing import (
        MaquinaTuring,
        ReglaCinta,
        TransicionMT,
        guardar_mt_jff,
    )
except ImportError:  # pragma: no cover
    from src.turing import (
        MaquinaTuring,
        ReglaCinta,
        TransicionMT,
        guardar_mt_jff,
    )


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_MT_P8 = RAIZ_PROYECTO / "automatas" / "practica8"


@dataclass(frozen=True)
class CasoCatalogoMT:
    """Metadatos, modelo formal y conjunto de pruebas verificables de una MT de la Lista 7."""

    clave: str
    numero: int
    titulo: str
    archivo_jff: str
    categoria: str  # "lenguaje" | "funcion" | "generadora"
    num_cintas: int
    se_detiene_siempre: bool
    clasificacion_lenguaje: str
    idea_procedimiento: str
    explicacion_sin_s: str
    maquina: MaquinaTuring
    cadenas_aceptadas: tuple[str, ...] = ()
    cadenas_rechazadas: tuple[str, ...] = ()
    casos_funcion: tuple[tuple[str, str], ...] = ()  # (entrada, cinta_final_esperada)
    primeras_generadas: tuple[str, ...] = ()
    pasos_generacion: int = 0
    cadena_id_aceptada: str = ""
    cadena_id_rechazada: str = ""


def _tr1(origen: str, lee: str, destino: str, escribe: str, mov: str) -> TransicionMT:
    return TransicionMT(origen, destino, (ReglaCinta(lee, escribe, mov),))


def _trk(
    origen: str,
    leidos: tuple[str, ...],
    destino: str,
    escritos: tuple[str, ...],
    movs: tuple[str, ...],
) -> TransicionMT:
    reglas = tuple(ReglaCinta(l, e, m) for l, e, m in zip(leidos, escritos, movs))
    return TransicionMT(origen, destino, reglas)


def _construir_ej393() -> CasoCatalogoMT:
    mt = MaquinaTuring(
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
        nombre="Ej. 393 — Igual cantidad de 0's y 1's",
        permitir_movimiento_s=False,
        posiciones_jff={
            "q0": (120.0, 220.0),
            "q1": (270.0, 110.0),
            "q2": (270.0, 330.0),
            "q3": (430.0, 220.0),
            "qf": (120.0, 380.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej393",
        numero=393,
        titulo="Ej. 393 — Binarios con igual cantidad de 0's y 1's",
        archivo_jff="ej393_igual_0s_1s.jff",
        categoria="lenguaje",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Recursivo (decidible)",
        idea_procedimiento=(
            "Empareja cada 0 con un 1 marcando ambos con X: desde q0 marca el primer símbolo "
            "no marcado (si es 0 va a q1 a buscar un 1; si es 1 va a q2 a buscar un 0), al encontrar "
            "su pareja la marca con X y regresa en q3 hasta el blanco izquierdo B para reiniciar en q0. "
            "Si q0 recorre toda la cinta viendo solo X hasta B, acepta en qf."
        ),
        explicacion_sin_s="No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.",
        maquina=mt,
        cadenas_aceptadas=("", "01", "10", "0110", "110010"),
        cadenas_rechazadas=("0", "1", "011", "001", "10101"),
        cadena_id_aceptada="0110",
        cadena_id_rechazada="011",
    )


def _construir_ej394() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["qi", "qr", "q0", "q1", "q2", "q3", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "X", "B"],
        inicial="qi",
        aceptacion=["qf"],
        transiciones=[
            _tr1("qi", "0", "qi", "0", "R"),
            _tr1("qi", "1", "qr", "X", "L"),
            _tr1("qr", "0", "qr", "0", "L"),
            _tr1("qr", "1", "qr", "1", "L"),
            _tr1("qr", "X", "qr", "X", "L"),
            _tr1("qr", "B", "q0", "B", "R"),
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
        nombre="Ej. 394 — Binarios con n ceros y n+1 unos",
        permitir_movimiento_s=False,
        posiciones_jff={
            "qi": (90.0, 140.0),
            "qr": (210.0, 175.0),
            "q0": (330.0, 230.0),
            "q1": (480.0, 125.0),
            "q2": (480.0, 335.0),
            "q3": (630.0, 230.0),
            "qf": (330.0, 390.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej394",
        numero=394,
        titulo="Ej. 394 — Binarios con n 0's y n+1 1's (n ∈ ℕ)",
        archivo_jff="ej394_n0s_n1_1s.jff",
        categoria="lenguaje",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Recursivo (decidible)",
        idea_procedimiento=(
            "En qi busca y marca primero un 1 excedente con X (si no hay ningún 1, rechaza). "
            "Luego rebobina en qr hasta el blanco izquierdo y cede el control a q0 para ejecutar "
            "el emparejamiento exacto de igual número de 0's y 1's del ejercicio 393."
        ),
        explicacion_sin_s="No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.",
        maquina=mt,
        cadenas_aceptadas=("1", "101", "011", "110", "01011"),
        cadenas_rechazadas=("", "0", "01", "11", "0011"),
        cadena_id_aceptada="101",
        cadena_id_rechazada="01",
    )


def _construir_ej395() -> CasoCatalogoMT:
    mt = MaquinaTuring(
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
            _tr1("q1", "b", "q2", "Y", "R"),
            _tr1("q1", "Y", "q1", "Y", "R"),
            _tr1("q2", "b", "q2", "b", "R"),
            _tr1("q2", "c", "q3", "Z", "L"),
            _tr1("q2", "Z", "q2", "Z", "R"),
            _tr1("q3", "a", "q3", "a", "L"),
            _tr1("q3", "b", "q3", "b", "L"),
            _tr1("q3", "X", "q0", "X", "R"),
            _tr1("q3", "Y", "q3", "Y", "L"),
            _tr1("q3", "Z", "q3", "Z", "L"),
            _tr1("q4", "Y", "q4", "Y", "R"),
            _tr1("q4", "Z", "q5", "Z", "R"),
            _tr1("q5", "Z", "q5", "Z", "R"),
            _tr1("q5", "B", "qf", "B", "R"),
        ],
        nombre="Ej. 395 — Lenguaje a^n b^n c^n",
        permitir_movimiento_s=False,
        posiciones_jff={
            "q0": (120.0, 140.0),
            "q1": (300.0, 110.0),
            "q2": (480.0, 110.0),
            "q3": (480.0, 270.0),
            "q4": (260.0, 270.0),
            "q5": (350.0, 390.0),
            "qf": (120.0, 330.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej395",
        numero=395,
        titulo="Ej. 395 — Lenguaje {aⁿbⁿcⁿ | n ∈ ℕ}",
        archivo_jff="ej395_anbncn.jff",
        categoria="lenguaje",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Recursivo (decidible, sensible al contexto)",
        idea_procedimiento=(
            "En cada ciclo marca una 'a' con X (q0), avanza saltando 'a' y Y para marcar una 'b' "
            "con Y (q1), avanza saltando 'b' y Z para marcar una 'c' con Z (q2) y retrocede en q3 "
            "hasta la última X. Al terminar las 'a's, q4 y q5 verifican que solo queden Y's seguidas "
            "de Z's hasta B y aceptan en qf (también acepta λ para n = 0)."
        ),
        explicacion_sin_s="No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.",
        maquina=mt,
        cadenas_aceptadas=("", "abc", "aabbcc", "aaabbbccc", "aaaabbbbcccc"),
        cadenas_rechazadas=("a", "ab", "aabbc", "abbcc", "abcabc"),
        cadena_id_aceptada="aabbcc",
        cadena_id_rechazada="aabbc",
    )


def _construir_ej396() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "0", "q0", "0", "R"),
            _tr1("q0", "1", "q0", "1", "R"),
            _tr1("q0", "B", "q1", "B", "L"),
            _tr1("q1", "0", "q2", "0", "L"),
            _tr1("q1", "1", "q2", "1", "L"),
            _tr1("q2", "0", "q3", "0", "L"),
            _tr1("q2", "1", "q3", "1", "L"),
            _tr1("q2", "B", "q3", "0", "L"),
            _tr1("q3", "0", "qf", "1", "S"),
            _tr1("q3", "1", "q3", "0", "L"),
            _tr1("q3", "B", "qf", "1", "S"),
        ],
        nombre="Ej. 396 — Suma binaria n + 100 (+4)",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (110.0, 180.0),
            "q1": (220.0, 290.0),
            "q2": (330.0, 170.0),
            "q3": (480.0, 290.0),
            "qf": (620.0, 210.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej396",
        numero=396,
        titulo="Ej. 396 — Función binaria n + 100₂ (n + 4)",
        archivo_jff="ej396_binario_mas_100.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función total computable (siempre se detiene)",
        idea_procedimiento=(
            "Recorre el número hasta el blanco derecho (q0), retrocede omitiendo los bits 2⁰ (q1) "
            "y 2¹ (q2, rellenando con 0 si la entrada tiene un solo bit) y suma 1 con acarreo hacia "
            "la izquierda desde la posición 2² en q3, expandiendo la cinta a la izquierda si el "
            "acarreo alcanza el blanco izquierdo."
        ),
        explicacion_sin_s=(
            "Usa S únicamente al entrar al estado final sin salidas qf desde q3. Para obtener el "
            "mismo efecto usando solo L y R basta sustituir S por R (o en general introducir un "
            "estado auxiliar q_aux que mueva R y regrese L leyendo cualquier X ∈ Γ)."
        ),
        maquina=mt,
        casos_funcion=(
            ("0", "100"),
            ("1", "101"),
            ("10", "110"),
            ("1101", "10001"),
            ("1111", "10011"),
        ),
        cadenas_rechazadas=("",),
        cadena_id_aceptada="1101",
        cadena_id_rechazada="",
    )


def _construir_ej397() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "0", "q0", "0", "R"),
            _tr1("q0", "1", "q0", "1", "R"),
            _tr1("q0", "B", "q1", "B", "L"),
            _tr1("q1", "0", "q2", "1", "L"),
            _tr1("q1", "1", "q3", "0", "L"),
            _tr1("q2", "0", "qf", "1", "S"),
            _tr1("q2", "1", "q4", "0", "L"),
            _tr1("q2", "B", "qf", "1", "S"),
            _tr1("q3", "0", "q4", "0", "L"),
            _tr1("q3", "1", "q4", "1", "L"),
            _tr1("q3", "B", "q4", "0", "L"),
            _tr1("q4", "0", "qf", "1", "S"),
            _tr1("q4", "1", "q4", "0", "L"),
            _tr1("q4", "B", "qf", "1", "S"),
        ],
        nombre="Ej. 397 — Suma binaria n + 11 (+3)",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (110.0, 170.0),
            "q1": (220.0, 300.0),
            "q2": (350.0, 130.0),
            "q3": (430.0, 360.0),
            "q4": (450.0, 240.0),
            "qf": (600.0, 130.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej397",
        numero=397,
        titulo="Ej. 397 — Función binaria n + 11₂ (n + 3)",
        archivo_jff="ej397_binario_mas_11.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función total computable (siempre se detiene)",
        idea_procedimiento=(
            "Avanza al extremo derecho (q0) y suma 11₂ de derecha a izquierda: suma 1 al bit 2⁰ "
            "en q1 (sin acarreo pasa a q2; con acarreo pasa a q3), suma el segundo 1 en el bit 2¹ "
            "y finalmente propaga el acarreo hacia la izquierda en q4 hasta escribir 1 en un 0 o "
            "en el blanco izquierdo B."
        ),
        explicacion_sin_s=(
            "Usa S únicamente al entrar al estado final sin salidas qf desde q2 y q4. Puede "
            "reemplazarse por R sin cambiar la cinta resultante, o mediante el patrón general "
            "R seguido de L con estado auxiliar q_aux."
        ),
        maquina=mt,
        casos_funcion=(
            ("0", "11"),
            ("1", "100"),
            ("10", "101"),
            ("101", "1000"),
            ("111", "1010"),
        ),
        cadenas_rechazadas=("",),
        cadena_id_aceptada="101",
        cadena_id_rechazada="",
    )


def _construir_ej398() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "X", "Y", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "0", "q0", "0", "R"),
            _tr1("q0", "1", "q0", "1", "R"),
            _tr1("q0", "B", "q1", "B", "L"),
            _tr1("q1", "0", "q2", "X", "R"),
            _tr1("q1", "1", "q3", "Y", "R"),
            _tr1("q1", "X", "q1", "X", "L"),
            _tr1("q1", "Y", "q1", "Y", "L"),
            _tr1("q1", "B", "q5", "B", "R"),
            _tr1("q2", "0", "q2", "0", "R"),
            _tr1("q2", "1", "q2", "1", "R"),
            _tr1("q2", "X", "q2", "X", "R"),
            _tr1("q2", "Y", "q2", "Y", "R"),
            _tr1("q2", "B", "q4", "0", "L"),
            _tr1("q3", "0", "q3", "0", "R"),
            _tr1("q3", "1", "q3", "1", "R"),
            _tr1("q3", "X", "q3", "X", "R"),
            _tr1("q3", "Y", "q3", "Y", "R"),
            _tr1("q3", "B", "q4", "1", "L"),
            _tr1("q4", "0", "q4", "0", "L"),
            _tr1("q4", "1", "q4", "1", "L"),
            _tr1("q4", "X", "q1", "X", "L"),
            _tr1("q4", "Y", "q1", "Y", "L"),
            _tr1("q5", "0", "qf", "0", "S"),
            _tr1("q5", "1", "qf", "1", "S"),
            _tr1("q5", "X", "q5", "0", "R"),
            _tr1("q5", "Y", "q5", "1", "R"),
            _tr1("q5", "B", "qf", "B", "S"),
        ],
        nombre="Ej. 398 — Función w -> w w^R",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (120.0, 140.0),
            "q1": (180.0, 270.0),
            "q2": (330.0, 120.0),
            "q3": (520.0, 320.0),
            "q4": (540.0, 140.0),
            "q5": (150.0, 400.0),
            "qf": (330.0, 400.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej398",
        numero=398,
        titulo="Ej. 398 — Función w ↦ w w' (palíndromo espejo)",
        archivo_jff="ej398_ww_reversa.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función total computable (siempre se detiene)",
        idea_procedimiento=(
            "Va al final derecho de w (q0) y recorre de derecha a izquierda en q1 marcando 0→X y "
            "1→Y; cada bit marcado se transporta al primer blanco derecho (q2 escribe 0, q3 escribe 1) "
            "y regresa en q4. Al llegar al blanco izquierdo, q5 restaura X→0 y Y→1 dejando ww'."
        ),
        explicacion_sin_s=(
            "Usa S únicamente al entrar al estado final sin salidas qf desde q5. Sustituirlo por R "
            "(o aplicar el estado auxiliar R→L) mantiene idéntica la cinta de salida."
        ),
        maquina=mt,
        casos_funcion=(
            ("", ""),
            ("0", "00"),
            ("1", "11"),
            ("011", "011110"),
            ("1010", "10100101"),
        ),
        cadena_id_aceptada="011",
        cadena_id_rechazada="",
    )


def _construir_ej399() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "qf"],
        alfabeto_entrada=["1"],
        alfabeto_cinta=["0", "1", "#", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "1", "q1", "1", "L"),
            _tr1("q0", "B", "qf", "0", "S"),
            _tr1("q1", "B", "q2", "#", "L"),
            _tr1("q2", "B", "q3", "0", "R"),
            _tr1("q3", "1", "q3", "1", "R"),
            _tr1("q3", "#", "q3", "#", "R"),
            _tr1("q3", "B", "q4", "B", "L"),
            _tr1("q4", "1", "q5", "B", "L"),
            _tr1("q4", "#", "qf", "B", "L"),
            _tr1("q5", "1", "q5", "1", "L"),
            _tr1("q5", "#", "q6", "#", "L"),
            _tr1("q6", "0", "q7", "1", "R"),
            _tr1("q6", "1", "q6", "0", "L"),
            _tr1("q6", "B", "q7", "1", "R"),
            _tr1("q7", "0", "q7", "0", "R"),
            _tr1("q7", "1", "q7", "1", "R"),
            _tr1("q7", "#", "q3", "#", "R"),
        ],
        nombre="Ej. 399 — Conversión de unario a binario",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (80.0, 210.0),
            "q1": (190.0, 210.0),
            "q2": (300.0, 210.0),
            "q3": (430.0, 210.0),
            "q4": (610.0, 210.0),
            "q5": (410.0, 330.0),
            "q6": (530.0, 390.0),
            "q7": (270.0, 350.0),
            "qf": (430.0, 90.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej399",
        numero=399,
        titulo="Ej. 399 — Conversión de notación unaria a binaria",
        archivo_jff="ej399_unario_a_binario.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función total computable (siempre se detiene)",
        idea_procedimiento=(
            "Si la entrada es vacía escribe 0 y acepta. En caso contrario inicializa un contador "
            "binario `0#` a la izquierda del número unario (q0–q2); en cada iteración borra el "
            "último 1 derecho (q3–q4), regresa hasta `#` (q5) e incrementa en 1 el contador binario "
            "(q6–q7, expandiendo la cinta a la izquierda en cada acarreo). Al quedar sin 1's borra `#`."
        ),
        explicacion_sin_s=(
            "Usa S solo en δ(q0, B) = (qf, 0, S) para la entrada vacía (0 unario). Como qf no tiene "
            "transiciones salientes, sustituir S por R (o usar un estado auxiliar R→L) produce el "
            "mismo resultado."
        ),
        maquina=mt,
        casos_funcion=(
            ("", "0"),
            ("1", "1"),
            ("11", "10"),
            ("11111", "101"),
            ("11111111", "1000"),
        ),
        cadena_id_aceptada="111",
        cadena_id_rechazada="",
    )


def _construir_ej400() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "qf"],
        alfabeto_entrada=["a", "b"],
        alfabeto_cinta=["a", "b", "X", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "a", "q0", "a", "R"),
            _tr1("q0", "b", "q0", "b", "R"),
            _tr1("q0", "B", "q1", "B", "L"),
            _tr1("q1", "a", "q2", "X", "R"),
            _tr1("q1", "b", "q3", "X", "R"),
            _tr1("q1", "X", "q1", "X", "L"),
            _tr1("q1", "B", "q5", "B", "R"),
            _tr1("q2", "a", "q2", "a", "R"),
            _tr1("q2", "b", "q2", "b", "R"),
            _tr1("q2", "X", "q2", "X", "R"),
            _tr1("q2", "B", "q4", "a", "L"),
            _tr1("q3", "a", "q3", "a", "R"),
            _tr1("q3", "b", "q3", "b", "R"),
            _tr1("q3", "X", "q3", "X", "R"),
            _tr1("q3", "B", "q4", "b", "L"),
            _tr1("q4", "a", "q4", "a", "L"),
            _tr1("q4", "b", "q4", "b", "L"),
            _tr1("q4", "X", "q1", "X", "L"),
            _tr1("q5", "a", "qf", "a", "S"),
            _tr1("q5", "b", "qf", "b", "S"),
            _tr1("q5", "X", "q5", "B", "R"),
            _tr1("q5", "B", "qf", "B", "S"),
        ],
        nombre="Ej. 400 — Inversión de cadena w^R sobre {a,b}*",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (120.0, 140.0),
            "q1": (210.0, 230.0),
            "q2": (360.0, 120.0),
            "q3": (370.0, 340.0),
            "q4": (520.0, 230.0),
            "q5": (180.0, 380.0),
            "qf": (310.0, 430.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej400",
        numero=400,
        titulo="Ej. 400 — Función inversión w ↦ wᴿ sobre {a, b}*",
        archivo_jff="ej400_invertir_cadena.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función total computable (siempre se detiene)",
        idea_procedimiento=(
            "Lleva la cabeza al extremo derecho de w (q0), recorre de derecha a izquierda en q1 "
            "marcando cada símbolo con X y copiándolo al extremo derecho (q2 copia 'a', q3 copia 'b') "
            "para regresar en q4. Al alcanzar el blanco izquierdo, q5 borra todas las marcas X "
            "dejando únicamente la cadena invertida wᴿ."
        ),
        explicacion_sin_s=(
            "Usa S únicamente al entrar al estado final sin salidas qf desde q5. Sustituirlo por R "
            "(o aplicar el patrón auxiliar R→L) produce exactamente la misma cinta final."
        ),
        maquina=mt,
        casos_funcion=(
            ("", ""),
            ("a", "a"),
            ("ab", "ba"),
            ("abb", "bba"),
            ("aabba", "abbaa"),
        ),
        cadena_id_aceptada="abb",
        cadena_id_rechazada="",
    )


def _construir_ej401() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "qf"],
        alfabeto_entrada=["1"],
        alfabeto_cinta=["1", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "1", "q1", "B", "R"),
            _tr1("q0", "B", "qf", "B", "S"),
            _tr1("q1", "1", "q2", "B", "R"),
            _tr1("q1", "B", "qf", "1", "S"),
            _tr1("q2", "1", "q0", "B", "R"),
            _tr1("q2", "B", "q3", "1", "R"),
            _tr1("q3", "B", "qf", "1", "S"),
        ],
        nombre="Ej. 401 — Residuo de n mod 3 en unario",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (120.0, 180.0),
            "q1": (330.0, 120.0),
            "q2": (460.0, 230.0),
            "q3": (430.0, 340.0),
            "qf": (280.0, 380.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej401",
        numero=401,
        titulo="Ej. 401 — Residuo n mod 3 en notación unaria",
        archivo_jff="ej401_residuo_mod3.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función total computable (siempre se detiene)",
        idea_procedimiento=(
            "Borra los 1's de izquierda a derecha rotando cíclicamente por q0 (residuo 0), "
            "q1 (residuo 1) y q2 (residuo 2). Al encontrar B, escribe 0, 1 o 2 unos (usando q3 "
            "para el segundo 1) y acepta en qf."
        ),
        explicacion_sin_s=(
            "Usa S únicamente al entrar al estado final sin salidas qf desde q0, q1 y q3. "
            "Cambiar S por R (o usar un estado auxiliar R→L) preserva íntegramente el residuo."
        ),
        maquina=mt,
        casos_funcion=(
            ("1", "1"),
            ("11", "11"),
            ("111", ""),
            ("1111", "1"),
            ("11111", "11"),
            ("111111", ""),
        ),
        cadena_id_aceptada="11111",
        cadena_id_rechazada="",
    )


def _construir_ej402() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8"],
        alfabeto_entrada=[],
        alfabeto_cinta=["a", "X", "#", "B"],
        inicial="q0",
        aceptacion=[],
        transiciones=[
            _tr1("q0", "B", "q1", "#", "R"),
            _tr1("q1", "B", "q2", "a", "R"),
            _tr1("q2", "B", "q3", "a", "R"),
            _tr1("q3", "B", "q4", "#", "L"),
            _tr1("q4", "a", "q5", "X", "R"),
            _tr1("q4", "X", "q4", "X", "L"),
            _tr1("q4", "#", "q7", "#", "R"),
            _tr1("q5", "a", "q5", "a", "R"),
            _tr1("q5", "X", "q5", "X", "R"),
            _tr1("q5", "#", "q5", "#", "R"),
            _tr1("q5", "B", "q6", "a", "L"),
            _tr1("q6", "a", "q6", "a", "L"),
            _tr1("q6", "#", "q4", "#", "L"),
            _tr1("q7", "X", "q7", "a", "R"),
            _tr1("q7", "#", "q8", "#", "R"),
            _tr1("q8", "a", "q8", "a", "R"),
            _tr1("q8", "B", "q2", "a", "R"),
        ],
        nombre="Ej. 402 — Generadora de {a^(2i) | i >= 1}",
        permitir_movimiento_s=False,
        posiciones_jff={
            "q0": (90.0, 170.0),
            "q1": (200.0, 120.0),
            "q2": (310.0, 160.0),
            "q3": (390.0, 210.0),
            "q4": (520.0, 140.0),
            "q5": (620.0, 260.0),
            "q6": (470.0, 370.0),
            "q7": (320.0, 380.0),
            "q8": (140.0, 350.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej402",
        numero=402,
        titulo="Ej. 402 — Generadora de L = {a²ⁱ | i ≥ 1}",
        archivo_jff="ej402_generadora_a2i.jff",
        categoria="generadora",
        num_cintas=1,
        se_detiene_siempre=False,
        clasificacion_lenguaje="Enumerador no terminante (el lenguaje enumerado es regular/recursivo)",
        idea_procedimiento=(
            "Parte de cinta vacía escribiendo `#aa#` (q0–q3). Luego entra en un ciclo infinito que "
            "copia el bloque anterior tras el último `#` (q4–q6), restaura X→a (q7) y añade `aa#` "
            "(q8→q2→q3), produciendo `#aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#...`."
        ),
        explicacion_sin_s="No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.",
        maquina=mt,
        primeras_generadas=("aa", "aaaa", "aaaaaa", "aaaaaaaa", "aaaaaaaaaa"),
        pasos_generacion=650,
        cadena_id_aceptada="",
        cadena_id_rechazada="",
    )


def _construir_ej403() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=[
            "q0", "q1", "q2", "q3", "q4", "q5", "q6", "q7",
            "q8", "q8b", "q9", "q10", "q11", "q12", "q13",
        ],
        alfabeto_entrada=[],
        alfabeto_cinta=["0", "1", "X", "Y", "#", "B"],
        inicial="q0",
        aceptacion=[],
        transiciones=[
            _tr1("q0", "B", "q1", "#", "R"),
            _tr1("q1", "B", "q2", "#", "R"),
            _tr1("q2", "B", "q3", "0", "R"),
            _tr1("q3", "B", "q4", "#", "L"),
            _tr1("q4", "0", "q4", "0", "L"),
            _tr1("q4", "1", "q4", "1", "L"),
            _tr1("q4", "#", "q5", "#", "R"),
            _tr1("q5", "0", "q6", "X", "R"),
            _tr1("q5", "1", "q7", "Y", "R"),
            _tr1("q5", "X", "q5", "X", "R"),
            _tr1("q5", "Y", "q5", "Y", "R"),
            _tr1("q5", "#", "q9", "#", "L"),
            _tr1("q6", "0", "q6", "0", "R"),
            _tr1("q6", "1", "q6", "1", "R"),
            _tr1("q6", "#", "q6", "#", "R"),
            _tr1("q6", "B", "q8", "0", "L"),
            _tr1("q7", "0", "q7", "0", "R"),
            _tr1("q7", "1", "q7", "1", "R"),
            _tr1("q7", "#", "q7", "#", "R"),
            _tr1("q7", "B", "q8", "1", "L"),
            _tr1("q8", "0", "q8", "0", "L"),
            _tr1("q8", "1", "q8", "1", "L"),
            _tr1("q8", "#", "q8b", "#", "L"),
            _tr1("q8b", "0", "q8b", "0", "L"),
            _tr1("q8b", "1", "q8b", "1", "L"),
            _tr1("q8b", "X", "q5", "X", "R"),
            _tr1("q8b", "Y", "q5", "Y", "R"),
            _tr1("q9", "X", "q9", "0", "L"),
            _tr1("q9", "Y", "q9", "1", "L"),
            _tr1("q9", "#", "q10", "#", "R"),
            _tr1("q10", "0", "q10", "0", "R"),
            _tr1("q10", "1", "q10", "1", "R"),
            _tr1("q10", "#", "q10", "#", "R"),
            _tr1("q10", "B", "q11", "B", "L"),
            _tr1("q11", "0", "q13", "1", "R"),
            _tr1("q11", "1", "q11", "0", "L"),
            _tr1("q11", "#", "q12", "#", "R"),
            _tr1("q12", "0", "q12", "0", "R"),
            _tr1("q12", "B", "q13", "0", "R"),
            _tr1("q13", "0", "q13", "0", "R"),
            _tr1("q13", "1", "q13", "1", "R"),
            _tr1("q13", "B", "q4", "#", "L"),
        ],
        nombre="Ej. 403 — Generadora de {0,1}* en orden lexicográfico",
        permitir_movimiento_s=False,
        posiciones_jff={
            "q0": (80.0, 150.0),
            "q1": (160.0, 100.0),
            "q2": (180.0, 210.0),
            "q3": (270.0, 100.0),
            "q4": (360.0, 160.0),
            "q5": (450.0, 260.0),
            "q6": (520.0, 110.0),
            "q7": (580.0, 230.0),
            "q8": (660.0, 130.0),
            "q8b": (600.0, 370.0),
            "q9": (400.0, 380.0),
            "q10": (320.0, 300.0),
            "q11": (270.0, 420.0),
            "q12": (100.0, 420.0),
            "q13": (220.0, 300.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej403",
        numero=403,
        titulo="Ej. 403 — Generadora de {0, 1}* en orden longitud-lexicográfico",
        archivo_jff="ej403_generadora_binarias_lex.jff",
        categoria="generadora",
        num_cintas=1,
        se_detiene_siempre=False,
        clasificacion_lenguaje="Enumerador no terminante (enumera {0, 1}* en orden canónico)",
        idea_procedimiento=(
            "Parte de cinta vacía escribiendo `##0#` (donde `##` representa λ). En ciclo infinito "
            "copia la última palabra tras `#` (q4–q10) y le suma 1 binario (q11–q13); si todos los "
            "bits eran 1 (el acarreo alcanza `#`), q12 agrega un 0 adicional antes de cerrar con `#` "
            "(ej. `11` → `000`), generando `##0#1#00#01#10#11#000#...`."
        ),
        explicacion_sin_s="No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.",
        maquina=mt,
        primeras_generadas=("", "0", "1", "00", "01", "10", "11"),
        pasos_generacion=650,
        cadena_id_aceptada="",
        cadena_id_rechazada="",
    )


def _construir_ej404() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "B"],
        inicial="q0",
        aceptacion=["q2"],
        transiciones=[
            _tr1("q0", "0", "q0", "0", "R"),
            _tr1("q0", "1", "q1", "0", "R"),
            _tr1("q0", "B", "q2", "B", "R"),
            _tr1("q1", "0", "q1", "0", "R"),
            _tr1("q1", "1", "q0", "1", "R"),
            _tr1("q1", "B", "q2", "B", "R"),
        ],
        nombre="Ej. 404 — Análisis de quíntuplas dadas",
        permitir_movimiento_s=False,
        posiciones_jff={
            "q0": (140.0, 160.0),
            "q1": (440.0, 160.0),
            "q2": (290.0, 340.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej404",
        numero=404,
        titulo="Ej. 404 — Análisis de quíntuplas (borra 1's de ocurrencia impar)",
        archivo_jff="ej404_analisis_quintuplas.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función total computable (siempre se detiene en |w|+1 pasos)",
        idea_procedimiento=(
            "Recorre la cadena binaria siempre hacia la derecha hasta leer B y detenerse en q2. "
            "Los 0's se conservan sin alterar el estado; q0 y q1 alternan según la paridad de los "
            "1's vistos: en q0 (1.º, 3.º, 5.º uno) sustituye el 1 por 0 y pasa a q1; en q1 (2.º, 4.º, "
            "6.º uno) conserva el 1 y vuelve a q0."
        ),
        explicacion_sin_s="No utiliza el movimiento S; todas sus transiciones usan únicamente R.",
        maquina=mt,
        casos_funcion=(
            ("", ""),
            ("000", "000"),
            ("1", "0"),
            ("1111", "0101"),
            ("101101", "001001"),
        ),
        cadena_id_aceptada="101101",
        cadena_id_rechazada="",
    )


def _construir_ej405() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "0", "q1", "1", "R"),
            _tr1("q0", "1", "q0", "1", "R"),
            _tr1("q1", "1", "q1", "1", "R"),
            _tr1("q1", "B", "q2", "B", "L"),
            _tr1("q2", "1", "qf", "B", "S"),
        ],
        nombre="Ej. 405 — Suma de dos enteros en unario",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (120.0, 220.0),
            "q1": (290.0, 220.0),
            "q2": (460.0, 220.0),
            "qf": (620.0, 220.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej405",
        numero=405,
        titulo="Ej. 405 — Suma unaria 1ⁿ01ᵐ ↦ 1ⁿ⁺ᵐ",
        archivo_jff="ej405_suma_unaria.jff",
        categoria="funcion",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función computable que siempre se detiene (rechaza entradas sin 0)",
        idea_procedimiento=(
            "Con formato de entrada 1ⁿ01ᵐ, recorre el primer bloque de unos en q0, reemplaza el "
            "separador 0 por 1 para concatenar ambos bloques y avanza hasta el blanco derecho en q1; "
            "finalmente retrocede en q2 y borra el último 1 para dejar exactamente 1ⁿ⁺ᵐ."
        ),
        explicacion_sin_s=(
            "Usa S únicamente en δ(q2, 1) = (qf, B, S). Como qf no tiene transiciones salientes, "
            "reemplazar S por R (o usar un estado auxiliar R→L) deja exactamente la misma salida."
        ),
        maquina=mt,
        casos_funcion=(
            ("0", ""),
            ("10", "1"),
            ("01", "1"),
            ("110111", "11111"),
            ("111011", "11111"),
        ),
        cadenas_rechazadas=("", "111", "10101"),
        cadena_id_aceptada="110111",
        cadena_id_rechazada="111",
    )


def _construir_ej406() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "qf"],
        alfabeto_entrada=["(", ")"],
        alfabeto_cinta=["(", ")", "X", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "(", "q0", "(", "R"),
            _tr1("q0", ")", "q1", "X", "L"),
            _tr1("q0", "X", "q0", "X", "R"),
            _tr1("q0", "B", "q2", "B", "L"),
            _tr1("q1", "(", "q0", "X", "R"),
            _tr1("q1", "X", "q1", "X", "L"),
            _tr1("q2", "X", "q2", "X", "L"),
            _tr1("q2", "B", "qf", "B", "R"),
        ],
        nombre="Ej. 406 — Paréntesis balanceados",
        permitir_movimiento_s=False,
        posiciones_jff={
            "q0": (140.0, 230.0),
            "q1": (360.0, 110.0),
            "q2": (300.0, 360.0),
            "qf": (470.0, 270.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej406",
        numero=406,
        titulo="Ej. 406 — Paréntesis balanceados sobre {(, )}",
        archivo_jff="ej406_parentesis_balanceados.jff",
        categoria="lenguaje",
        num_cintas=1,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Recursivo (decidible, libre de contexto)",
        idea_procedimiento=(
            "En q0 avanza buscando el primer paréntesis de cierre `)`, lo marca con X y retrocede "
            "en q1 saltando marcas X hasta emparejar el `(` más cercano (marcándolo con X y "
            "volviendo a q0). Si q1 alcanza B sin hallar `(`, rechaza. Al terminar los `)`, q2 "
            "retrocede comprobando que solo queden marcas X hasta B y acepta en qf."
        ),
        explicacion_sin_s="No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.",
        maquina=mt,
        cadenas_aceptadas=("", "()", "(())", "()()", "()((()))"),
        cadenas_rechazadas=("(", ")", "(()", "())", ")("),
        cadena_id_aceptada="()((()))",
        cadena_id_rechazada="(()",
    )


def _construir_ej407() -> CasoCatalogoMT:
    trans: list[TransicionMT] = [
        _trk("q0", ("1", "B", "B"), "q0", ("1", "B", "B"), ("R", "S", "S")),
        _trk("q0", ("*", "B", "B"), "q1", ("*", "B", "B"), ("R", "S", "S")),
        _trk("q1", ("1", "B", "B"), "q1", ("1", "1", "B"), ("R", "R", "S")),
        _trk("q1", ("B", "B", "B"), "q2", ("B", "B", "B"), ("L", "L", "S")),
        # q2 rebobina C1 y C2 al inicio
        _trk("q2", ("1", "1", "B"), "q2", ("1", "1", "B"), ("L", "L", "S")),
        _trk("q2", ("*", "1", "B"), "q2", ("*", "1", "B"), ("L", "L", "S")),
        _trk("q2", ("1", "B", "B"), "q2", ("1", "B", "B"), ("L", "S", "S")),
        _trk("q2", ("*", "B", "B"), "q2", ("*", "B", "B"), ("L", "S", "S")),
        _trk("q2", ("B", "1", "B"), "q2", ("B", "1", "B"), ("S", "L", "S")),
        _trk("q2", ("B", "B", "B"), "q3", ("B", "B", "B"), ("R", "R", "S")),
        # q3 controla iteraciones por cada 1 en C1
        _trk("q3", ("1", "1", "B"), "q4", ("1", "1", "B"), ("R", "S", "S")),
        _trk("q3", ("1", "B", "B"), "qf", ("1", "B", "B"), ("S", "S", "S")),
        _trk("q3", ("*", "1", "B"), "qf", ("*", "1", "B"), ("S", "S", "S")),
        _trk("q3", ("*", "B", "B"), "qf", ("*", "B", "B"), ("S", "S", "S")),
        # q4 copia C2 en C3
        _trk("q4", ("1", "1", "B"), "q4", ("1", "1", "1"), ("S", "R", "R")),
        _trk("q4", ("*", "1", "B"), "q4", ("*", "1", "1"), ("S", "R", "R")),
        _trk("q4", ("1", "B", "B"), "q5", ("1", "B", "B"), ("S", "L", "S")),
        _trk("q4", ("*", "B", "B"), "q5", ("*", "B", "B"), ("S", "L", "S")),
        # q5 rebobina C2
        _trk("q5", ("1", "1", "B"), "q5", ("1", "1", "B"), ("S", "L", "S")),
        _trk("q5", ("*", "1", "B"), "q5", ("*", "1", "B"), ("S", "L", "S")),
        _trk("q5", ("1", "B", "B"), "q3", ("1", "B", "B"), ("S", "R", "S")),
        _trk("q5", ("*", "B", "B"), "q3", ("*", "B", "B"), ("S", "R", "S")),
    ]
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "q5", "qf"],
        alfabeto_entrada=["1", "*"],
        alfabeto_cinta=["1", "*", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=trans,
        num_cintas=3,
        nombre="Ej. 407 — Multicinta (3 cintas): Multiplicación unaria",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (100.0, 150.0),
            "q1": (160.0, 380.0),
            "q2": (300.0, 170.0),
            "q3": (430.0, 310.0),
            "q4": (460.0, 170.0),
            "q5": (680.0, 350.0),
            "qf": (310.0, 420.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej407",
        numero=407,
        titulo="Ej. 407 — Multicinta (3 cintas): Multiplicación unaria 1ⁿ*1ᵐ",
        archivo_jff="ej407_multicinta_multiplicacion_unaria.jff",
        categoria="funcion",
        num_cintas=3,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Función computable en MT de 3 cintas (siempre se detiene; rechaza entradas mal formadas)",
        idea_procedimiento=(
            "MT de 3 cintas con entrada `1ⁿ*1ᵐ` en C1. En q0 valida `1ⁿ` hasta leer un único `*`; "
            "en q1 valida `1ᵐ` y lo copia en C2 (rechaza si falta o sobra `*`). En q2 rebobina C1 "
            "y C2 al inicio; luego (q3–q5), por cada 1 de `1ⁿ` en C1, copia C2 completo en C3 "
            "(acumulador del producto `1ⁿ·ᵐ`). Al leer `*` en C1 (o si C2 está vacía), acepta en qf."
        ),
        explicacion_sin_s=(
            "Usa S en las cintas que permanecen estacionarias mientras otra cabeza se desplaza. "
            "Para eliminar S en cada cinta estacionaria k basta dividir la transición en dos pasos "
            "mediante un estado auxiliar que mueva la cabeza k en R y enseguida en L sin modificar "
            "el símbolo leído."
        ),
        maquina=mt,
        casos_funcion=(
            ("*", ""),
            ("*111", ""),
            ("11*", ""),
            ("1*1", "1"),
            ("11*111", "111111"),
            ("111*11", "111111"),
        ),
        cadenas_rechazadas=("", "111", "11*1*1", "**", "*1*"),
        cadena_id_aceptada="11*111",
        cadena_id_rechazada="11*1*1",
    )


def _construir_ej408() -> CasoCatalogoMT:
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["a", "b"],
        alfabeto_cinta=["a", "b", "B"],
        inicial="q0",
        aceptacion=["q2"],
        transiciones=[
            _trk("q0", ("a", "B"), "q0", ("a", "a"), ("R", "R")),
            _trk("q0", ("b", "B"), "q1", ("b", "B"), ("R", "L")),
            _trk("q1", ("a", "a"), "q1", ("a", "a"), ("R", "L")),
            _trk("q1", ("B", "B"), "q2", ("B", "B"), ("S", "S")),
        ],
        num_cintas=2,
        nombre="Ej. 408 — Multicinta (2 cintas): {a^i b a^i | i >= 0}",
        permitir_movimiento_s=True,
        posiciones_jff={
            "q0": (140.0, 220.0),
            "q1": (360.0, 220.0),
            "q2": (580.0, 220.0),
        },
    )
    return CasoCatalogoMT(
        clave="ej408",
        numero=408,
        titulo="Ej. 408 — Multicinta (2 cintas): {aⁱ b aⁱ | i ≥ 0}",
        archivo_jff="ej408_multicinta_aibai.jff",
        categoria="lenguaje",
        num_cintas=2,
        se_detiene_siempre=True,
        clasificacion_lenguaje="Recursivo (decidible en tiempo lineal O(n) con 2 cintas)",
        idea_procedimiento=(
            "MT de 2 cintas. En q0 copia en C2 todas las 'a' previas a 'b' de C1. Al leer 'b' en "
            "C1, avanza C1 a la derecha, retrocede C2 una celda a la izquierda y pasa a q1. En q1 "
            "compara cada 'a' posterior a 'b' en C1 con cada 'a' almacenada en C2 (de derecha a "
            "izquierda) y acepta en q2 solo si ambas cintas leen B simultáneamente."
        ),
        explicacion_sin_s=(
            "Usa (S, S) solo al entrar al estado final sin salidas q2. Puede reemplazarse por "
            "(R, R) sin alterar la decisión ni el lenguaje reconocido (o mediante estado auxiliar R→L)."
        ),
        maquina=mt,
        cadenas_aceptadas=("b", "aba", "aabaa", "aaabaaa", "aaaabaaaa"),
        cadenas_rechazadas=("", "a", "ab", "aabaaa", "aaaba", "abab"),
        cadena_id_aceptada="aabaa",
        cadena_id_rechazada="aabaaa",
    )


def crear_mt_no_detiene() -> MaquinaTuring:
    """Máquina de Turing determinista que nunca se detiene (para probar `INCONCLUSO`).

    Oscila indefinidamente entre q0 y q1 sobre cualquier cadena binaria o vacía.
    """
    return MaquinaTuring(
        estados=["q0", "q1", "qf"],
        alfabeto_entrada=["0", "1"],
        alfabeto_cinta=["0", "1", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=[
            _tr1("q0", "0", "q1", "0", "R"),
            _tr1("q0", "1", "q1", "1", "R"),
            _tr1("q0", "B", "q1", "B", "R"),
            _tr1("q1", "0", "q0", "0", "L"),
            _tr1("q1", "1", "q0", "1", "L"),
            _tr1("q1", "B", "q0", "B", "L"),
        ],
        nombre="Demo No Terminante (bucle infinito → INCONCLUSO)",
        permitir_movimiento_s=False,
    )


_CACHE_CATALOGO: tuple[CasoCatalogoMT, ...] | None = None


def obtener_catalogo_practica8() -> tuple[CasoCatalogoMT, ...]:
    """Devuelve las 16 Máquinas de Turing de la Lista 7 (393–408)."""
    global _CACHE_CATALOGO
    if _CACHE_CATALOGO is None:
        _CACHE_CATALOGO = (
            _construir_ej393(),
            _construir_ej394(),
            _construir_ej395(),
            _construir_ej396(),
            _construir_ej397(),
            _construir_ej398(),
            _construir_ej399(),
            _construir_ej400(),
            _construir_ej401(),
            _construir_ej402(),
            _construir_ej403(),
            _construir_ej404(),
            _construir_ej405(),
            _construir_ej406(),
            _construir_ej407(),
            _construir_ej408(),
        )
    return _CACHE_CATALOGO


def obtener_caso_practica8_por_clave(clave: str) -> CasoCatalogoMT:
    for caso in obtener_catalogo_practica8():
        if caso.clave == clave:
            return caso
    raise KeyError(f"Caso no encontrado en catálogo Práctica 8: {clave!r}")


def generar_todos_jff_practica8(directorio: Path | None = None) -> list[Path]:
    """Genera los 16 archivos `.jff` oficiales de la Práctica 8 en `automatas/practica8/`."""
    destino = directorio or DIR_MT_P8
    destino.mkdir(parents=True, exist_ok=True)
    rutas: list[Path] = []
    for caso in obtener_catalogo_practica8():
        rutas.append(guardar_mt_jff(caso.maquina, destino / caso.archivo_jff))
    return rutas


if __name__ == "__main__":
    archivos = generar_todos_jff_practica8()
    print(f"Generados {len(archivos)} archivos .jff en {DIR_MT_P8}")
