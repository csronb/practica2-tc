"""Suite de pruebas automatizadas con pytest para la Práctica 6 (Ejercicio 2.3).

Verifica de forma desacoplada de la interfaz gráfica:
1. Separación estricta entre la lógica de simulación PDA (`src/pda.py`, `src/pda_catalogo.py`,
   `src/visualizacion.py`) y la interfaz Flet (`src/lienzo_flet.py`, `src/pda_ui.py`).
2. Operaciones de pila: push, pop, nop, reemplazo, apilado múltiple (convención tope a la
   izquierda de JFLAP 7.1), lectura/desapilado vacío (λ) y símbolos multipalabra (`α0`).
3. Transiciones λ sin consumo de entrada y protección frente a ciclos λ infinitos.
4. No determinismo: distinción de configuraciones por `(estado, entrada_pendiente, pila)`,
   exploración de múltiples ramas y exigencia de consumir toda la cadena cumpliendo el
   criterio del autómata (estado final o pila vacía) en al menos un recorrido.
5. Comparación exacta del software contra TODOS los archivos `.jff` de JFLAP de la Práctica 6
   (Anexo 1 y Lista 5, Ejercicios 345–361), incluyendo oráculos exhaustivos, equivalencias
   entre pila vacía y estado final (355/355R, 356/356R, 357/360, 361a/b/c) y las
   descripciones instantáneas de los ejercicios 352–356.
6. Navegación paso a paso (`ControladorSimulacionPila`) y reutilización del lienzo de la
   Práctica 5 (`construir_escena_pda`, `LienzoAutomataFlet.cargar_pda`, `exportar_escena_svg`).
"""

from __future__ import annotations

import ast
from itertools import product
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import pytest

from gramaticas import analizar_fuerza_bruta, cargar_gramatica_jff
from lienzo_flet import LienzoAutomataFlet, construir_shapes_flet
from pda import (
    CRITERIO_ESTADO_FINAL,
    CRITERIO_PILA_VACIA,
    AutomataPila,
    TransicionPila,
    cargar_pda,
    exportar_pda_jff_texto,
    exportar_pda_json_texto,
    formatear_transiciones_pda_texto,
    importar_pda_jff_texto,
    importar_pda_json_texto,
    parsear_transiciones_pda_texto,
)
from pda_catalogo import (
    DIR_GRAM_P6,
    DIR_PDA_P6,
    CasoCatalogoPDA,
    obtener_caso_por_clave,
    obtener_catalogo_pda,
)
from visualizacion import (
    ALTO_LIENZO_DEFECTO,
    ANCHO_LIENZO_DEFECTO,
    calcular_posiciones_iniciales_pda,
    construir_escena_pda,
    exportar_escena_svg,
    paso_pda_a_estado_visual,
)

RAIZ = Path(__file__).resolve().parent.parent
CATALOGO = obtener_catalogo_pda()


# =============================================================================
# 1. SEPARACIÓN ESTRICTA ENTRE LÓGICA DE SIMULACIÓN E INTERFAZ GRÁFICA
# =============================================================================

def test_logica_pda_separada_de_interfaz_y_bibliotecas_graficas():
    """Comprueba mediante AST que pda.py, pda_catalogo.py y visualizacion.py no importan Flet ni libs de grafos."""
    prohibidos = {"flet", "graphviz", "networkx", "pydot", "matplotlib", "tkinter"}
    for nombre in ("pda.py", "pda_catalogo.py", "visualizacion.py"):
        ruta = RAIZ / "src" / nombre
        arbol = ast.parse(ruta.read_text(encoding="utf-8"), filename=str(ruta))
        importados: set[str] = set()
        for nodo in ast.walk(arbol):
            if isinstance(nodo, ast.Import):
                for alias in nodo.names:
                    importados.add(alias.name.split(".")[0])
            elif isinstance(nodo, ast.ImportFrom) and nodo.module:
                importados.add(nodo.module.split(".")[0])
        assert not (importados & prohibidos), (
            f"{nombre} no debe importar librerías gráficas: {importados & prohibidos}"
        )


# =============================================================================
# 2. OPERACIONES DE PILA, TRANSICIONES λ Y PROTECCIÓN CONTRA CICLOS
# =============================================================================

def test_operaciones_pila_push_pop_nop_replace_y_tope():
    """Verifica push, apilado múltiple (tope a la izquierda), nop, replace y pop paso a paso."""
    pda = AutomataPila(
        estados=["q0", "q1", "q2", "q3", "q4"],
        alfabeto_entrada=["a", "b", "c", "d"],
        alfabeto_pila=["Z", "A", "B", "C"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q4"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            TransicionPila("q0", "a", "Z", "ABZ", "q1"),  # push múltiple: A queda en el tope, luego B, luego Z
            TransicionPila("q1", "b", "A", "A", "q2"),    # nop sobre A
            TransicionPila("q2", "c", "A", "C", "q3"),    # replace(A -> C)
            TransicionPila("q3", "d", "C", "", "q4"),     # pop(C) -> queda BZ
        ],
    )
    res = pda.simular("abcd")
    assert res.aceptada
    pasos = res.recorrido_principal.pasos
    assert [p.pila for p in pasos] == [
        ("Z",),
        ("A", "B", "Z"),
        ("A", "B", "Z"),
        ("C", "B", "Z"),
        ("B", "Z"),
    ]
    assert [p.tope for p in pasos] == ["Z", "A", "A", "C", "B"]
    assert "push(AB)" in pasos[1].operacion
    assert "nop" in pasos[2].operacion
    assert "replace" in pasos[3].operacion
    assert "pop(C)" in pasos[4].operacion


def test_operacion_pila_sin_desapilar_lambda_pop():
    """Verifica transiciones con desapilado vacío (λ) que apilan sin inspeccionar el tope."""
    pda = AutomataPila(
        estados=["q0", "q1"],
        alfabeto_entrada=["a"],
        alfabeto_pila=["Z", "X"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q1"],
        transiciones=[
            TransicionPila("q0", "a", "", "X", "q0"),
            TransicionPila("q0", "", "X", "", "q1"),
        ],
    )
    res = pda.simular("aa")
    assert res.aceptada
    # Tras leer 'aa' la pila es XXZ; la transición λ desapila una X dejando XZ
    assert res.recorrido_principal.pasos[-1].pila == ("X", "Z")
    assert res.recorrido_principal.pasos[-1].es_lambda is True


def test_transiciones_lambda_sin_consumir_entrada_y_ciclos_lambda():
    """Verifica cadenas de transiciones λ sin consumir entrada y terminación segura ante ciclos λ."""
    pda = AutomataPila(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["a"],
        alfabeto_pila=["Z", "X"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q2"],
        transiciones=[
            # Ciclo λ de ida y vuelta sin consumo de entrada
            TransicionPila("q0", "", "Z", "Z", "q1"),
            TransicionPila("q1", "", "Z", "Z", "q0"),
            # Ciclo λ que hace crecer la pila (debe acotarse sin colgarse)
            TransicionPila("q1", "", "Z", "XZ", "q1"),
            TransicionPila("q1", "", "X", "XX", "q1"),
            # Transición útil tras leer 'a'
            TransicionPila("q1", "a", "Z", "Z", "q2"),
        ],
    )
    res_ok = pda.simular("a")
    assert res_ok.aceptada
    assert res_ok.recorrido_principal.pasos[1].es_lambda is True
    assert res_ok.recorrido_principal.pasos[1].entrada_pendiente == "a"
    assert res_ok.recorrido_principal.pasos[2].entrada_pendiente == ""

    # Cadena rechazada a pesar de ciclos λ infinitos en el autómata
    res_no = pda.simular("aa", max_configuraciones=400, max_altura_pila=20)
    assert not res_no.aceptada


def test_aceptacion_exige_consumir_toda_la_cadena_en_ambos_criterios():
    """No debe aceptarse una cadena si se alcanza estado final o pila vacía con entrada pendiente."""
    pda_ef = AutomataPila(
        estados=["q0", "q1"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q1"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[TransicionPila("q0", "a", "Z", "Z", "q1")],
    )
    assert pda_ef.acepta("a") is True
    assert pda_ef.acepta("ab") is False

    pda_pv = AutomataPila(
        estados=["q0"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[TransicionPila("q0", "a", "Z", "", "q0")],
    )
    assert pda_pv.acepta("a") is True
    assert pda_pv.acepta("ab") is False


def test_distincion_de_configuraciones_no_deterministas_por_estado_entrada_y_pila():
    """Verifica que el simulador distingue configuraciones por (estado, entrada pendiente, pila)."""
    pda = obtener_caso_por_clave("ej346").pda
    res = pda.simular("aabbcc")
    assert res.aceptada is True
    assert res.hubo_no_determinismo is True
    # En nivel 1 desde q0 con λ, deben existir dos configuraciones distintas: (q1, aabbcc, Z) y (q4, aabbcc, Z)
    cfgs_n1 = set(res.recorrido_principal.pasos[1].configuraciones_en_nivel)
    assert ("q1", "aabbcc", "Z") in cfgs_n1
    assert ("q4", "aabbcc", "Z") in cfgs_n1
    # Al menos dos recorridos de aceptación distintos (rama i=j hacia q3 y rama j=k hacia q7)
    estados_fin_acept = {
        r.pasos[-1].estado for r in res.todos_los_recorridos() if r.aceptada
    }
    assert {"q3", "q7"}.issubset(estados_fin_acept)


def test_simbolo_pila_multicaracter_alpha0():
    """Soporta símbolos de pila de más de un carácter como `α0` (notación de Lista 5, Ej. 355)."""
    pda = AutomataPila(
        estados=["A"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["α0", "0", "1"],
        inicial="A",
        simbolo_inicial_pila="α0",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            TransicionPila("A", "0", "α0", "00", "A"),
            TransicionPila("A", "1", "α0", "11", "A"),
            TransicionPila("A", "0", "0", "", "A"),
            TransicionPila("A", "0", "1", "0", "A"),
            TransicionPila("A", "1", "0", "1", "A"),
            TransicionPila("A", "1", "1", "", "A"),
        ],
    )
    res_1011 = pda.simular("1011")
    assert not res_1011.aceptada
    assert [p.descripcion_instantanea() for p in res_1011.recorrido_principal.pasos] == [
        "(A, 1011, α0)",
        "(A, 011, 11)",
        "(A, 11, 01)",
        "(A, 1, 11)",
        "(A, λ, 1)",
    ]
    assert pda.acepta("0110") is True


# =============================================================================
# 3. COMPARACIÓN CON LOS ARCHIVOS .JFF DE JFLAP (ANEXO 1 Y LISTA 5: EJ. 345–361)
# =============================================================================

@pytest.mark.parametrize("caso", CATALOGO, ids=lambda c: c.clave)
def test_jff_valido_y_coincidencia_con_casos_jflap(caso: CasoCatalogoPDA):
    """Carga cada archivo `.jff` de `automatas/practica6/`, verifica esquema JFLAP 7.1 y resultados."""
    ruta = DIR_PDA_P6 / caso.archivo_jff
    assert ruta.exists(), f"Falta el archivo JFLAP {ruta}"

    # Validar XML de JFLAP 7.1 (<structure><type>pda</type><automaton>...)
    raiz = ET.fromstring(ruta.read_text(encoding="utf-8"))
    assert raiz.tag == "structure"
    assert raiz.findtext("type") == "pda"
    aut_el = raiz.find("automaton")
    assert aut_el is not None
    assert len(aut_el.findall("state")) == len(caso.pda.estados)
    assert len(aut_el.findall("transition")) == len(caso.pda.transiciones)

    pda_jff = cargar_pda(ruta)
    assert pda_jff.criterio_aceptacion == caso.pda.criterio_aceptacion
    assert pda_jff.simbolo_inicial_pila == caso.pda.simbolo_inicial_pila

    for w in caso.cadenas_aceptadas:
        res = pda_jff.simular(w)
        assert res.aceptada is True, f"{caso.clave} (.jff) debió ACEPTAR {w!r}: {res.resumen}"
        # La última configuración debe haber consumido toda la cadena
        assert res.recorrido_principal.pasos[-1].entrada_pendiente == ""

    for w in caso.cadenas_rechazadas:
        res = pda_jff.simular(w)
        assert res.aceptada is False, f"{caso.clave} (.jff) debió RECHAZAR {w!r}: {res.resumen}"


def test_recorrido_anexo1_aabb_coincide_con_tabla_oficial():
    """Verifica el recorrido del Anexo 1 para w = 'aabb' en L = {a^n b^n | n >= 1}."""
    pda = cargar_pda(DIR_PDA_P6 / "anexo1_anbn.jff")
    res = pda.simular("aabb")
    assert res.aceptada is True
    esperado = [
        ("q0", "aabb", "Z"),
        ("q0", "abb", "ZY"),
        ("q0", "bb", "ZYY"),
        ("q1", "b", "ZY"),
        ("q1", "λ", "Z"),
        ("q2", "λ", "Z"),
    ]
    obtenido = [
        (p.estado, p.entrada_pendiente_texto, p.pila_tope_der)
        for p in res.recorrido_principal.pasos
    ]
    assert obtenido == esperado


def test_descripciones_instantaneas_ej352_ej353_ej354_ej355_ej356():
    """Comprueba las descripciones instantáneas exactas solicitadas en Lista 5 (Ej. 352–356)."""
    # Ej. 352: Ej. 345 con ω = 00111 (rechazada)
    p345 = cargar_pda(DIR_PDA_P6 / "ej345_0n1n.jff")
    r352 = p345.simular("00111")
    assert r352.aceptada is False
    ids_352 = [p.descripcion_instantanea() for p in r352.recorrido_principal.pasos]
    assert ids_352[:5] == [
        "(q0, 00111, Z)",
        "(q0, 0111, 0Z)",
        "(q0, 111, 00Z)",
        "(q1, 11, 0Z)",
        "(q1, 1, Z)",
    ]

    # Ej. 353: Ej. 346 con ω = aabbcc (aceptada) y Ej. 354: ω = aaabbc (rechazada)
    p346 = cargar_pda(DIR_PDA_P6 / "ej346_aibjck.jff")
    assert p346.acepta("aabbcc") is True
    assert p346.acepta("aaabbc") is False

    # Ej. 355: Figura 1 con ω = 1011 (rechazada por pila vacía, queda '1')
    p355 = cargar_pda(DIR_PDA_P6 / "ej355_pila_vacia.jff")
    r355 = p355.simular("1011")
    assert r355.aceptada is False
    assert [p.descripcion_instantanea() for p in r355.recorrido_principal.pasos] == [
        "(A, 1011, Z)",
        "(A, 011, 11)",
        "(A, 11, 01)",
        "(A, 1, 11)",
        "(A, λ, 1)",
    ]

    # Ej. 356: Figura 2 con ω = 0010001 (aceptada por pila vacía en 7 transiciones)
    p356 = cargar_pda(DIR_PDA_P6 / "ej356_pila_vacia.jff")
    r356 = p356.simular("0010001")
    assert r356.aceptada is True
    assert [p.descripcion_instantanea() for p in r356.recorrido_principal.pasos] == [
        "(A, 0010001, Z)",
        "(A, 010001, 0)",
        "(A, 10001, 11)",
        "(B, 0001, 001)",
        "(B, 001, 101)",
        "(A, 01, 01)",
        "(A, 1, 1)",
        "(A, λ, λ)",
    ]


def test_oraculos_exhaustivos_lenguajes_lista5():
    """Verifica exhaustivamente sobre todas las cadenas cortas que los PDA coinciden con su definición formal."""
    cadenas_01 = ["".join(t) for k in range(7) for t in product("01", repeat=k)]
    cadenas_ab = ["".join(t) for k in range(7) for t in product("ab", repeat=k)]
    cadenas_abc = ["".join(t) for k in range(6) for t in product("abc", repeat=k)]

    # Ej. 345: {0^n 1^n : n >= 0}
    p345 = cargar_pda(DIR_PDA_P6 / "ej345_0n1n.jff")
    for w in cadenas_01:
        esperado = len(w) % 2 == 0 and w == "0" * (len(w) // 2) + "1" * (len(w) // 2)
        assert p345.acepta(w) is esperado, f"Ej. 345 falló en {w!r}"

    # Ej. 346: {a^i b^j c^k : i = j o j = k}
    p346 = cargar_pda(DIR_PDA_P6 / "ej346_aibjck.jff")
    for w in cadenas_abc:
        i = len(w) - len(w.lstrip("a"))
        rest = w[i:]
        j = len(rest) - len(rest.lstrip("b"))
        rest2 = rest[j:]
        k = len(rest2) - len(rest2.lstrip("c"))
        en_orden = (i + j + k == len(w))
        esperado = en_orden and (i == j or j == k)
        assert p346.acepta(w) is esperado, f"Ej. 346 falló en {w!r}"

    # Ej. 347: |w|_0 = 2 |w|_1
    p347 = cargar_pda(DIR_PDA_P6 / "ej347_doble_ceros_que_unos.jff")
    for w in cadenas_01:
        esperado = w.count("0") == 2 * w.count("1")
        assert p347.acepta(w) is esperado, f"Ej. 347 falló en {w!r}"

    # Ej. 348: para todo prefijo, #0 >= #1
    p348 = cargar_pda(DIR_PDA_P6 / "ej348_prefijos_ceros_ge_unos.jff")
    for w in cadenas_01:
        esperado = all(w[:k].count("0") >= w[:k].count("1") for k in range(1, len(w) + 1))
        assert p348.acepta(w) is esperado, f"Ej. 348 falló en {w!r}"

    # Ej. 349: {a^n b^m c^{n+m} : n, m >= 0}
    p349 = cargar_pda(DIR_PDA_P6 / "ej349_anbmcnm.jff")
    for w in cadenas_abc:
        i = len(w) - len(w.lstrip("a"))
        rest = w[i:]
        j = len(rest) - len(rest.lstrip("b"))
        rest2 = rest[j:]
        k = len(rest2) - len(rest2.lstrip("c"))
        esperado = (i + j + k == len(w)) and (k == i + j)
        assert p349.acepta(w) is esperado, f"Ej. 349 falló en {w!r}"

    # Ej. 350: {w1 w2 : |w1| = |w2| y w1 != w2^R}
    p350 = cargar_pda(DIR_PDA_P6 / "ej350_w1w2_no_reversa.jff")
    for w in cadenas_ab:
        m = len(w) // 2
        esperado = (len(w) % 2 == 0) and (w[:m] != w[m:][::-1])
        assert p350.acepta(w) is esperado, f"Ej. 350 falló en {w!r}"

    # Ej. 357 y 360: {a^n b^m a^n : m, n >= 1} (pila vacía == estado final)
    p357 = cargar_pda(DIR_PDA_P6 / "ej357_anbman_pila_vacia.jff")
    p360 = cargar_pda(DIR_PDA_P6 / "ej360_anbman_estado_final.jff")
    for w in cadenas_ab:
        n1 = len(w) - len(w.lstrip("a"))
        rest = w[n1:]
        m = len(rest) - len(rest.lstrip("b"))
        rest2 = rest[m:]
        n2 = len(rest2) - len(rest2.lstrip("a"))
        esperado = (n1 + m + n2 == len(w)) and n1 >= 1 and m >= 1 and n1 == n2
        assert p357.acepta(w) is esperado, f"Ej. 357 falló en {w!r}"
        assert p360.acepta(w) is esperado, f"Ej. 360 falló en {w!r}"

    # Ej. 358: {a^n b^{2n} : n >= 1}
    p358 = cargar_pda(DIR_PDA_P6 / "ej358_anb2n_pila_vacia.jff")
    for w in cadenas_ab:
        n = len(w) - len(w.lstrip("a"))
        esperado = n >= 1 and w == "a" * n + "b" * (2 * n)
        assert p358.acepta(w) is esperado, f"Ej. 358 falló en {w!r}"

    # Ej. 359: {a^m b^m c^n : m, n >= 1}
    p359 = cargar_pda(DIR_PDA_P6 / "ej359_ambmcn_pila_vacia.jff")
    for w in cadenas_abc:
        m1 = len(w) - len(w.lstrip("a"))
        rest = w[m1:]
        m2 = len(rest) - len(rest.lstrip("b"))
        rest2 = rest[m2:]
        n = len(rest2) - len(rest2.lstrip("c"))
        esperado = (m1 + m2 + n == len(w)) and m1 >= 1 and m1 == m2 and n >= 1
        assert p359.acepta(w) is esperado, f"Ej. 359 falló en {w!r}"


def test_equivalencias_pila_vacia_estado_final_y_gic_361():
    """Comprueba equivalencia entre N(P) y L(R) en 355/356 y triple equivalencia GIC/PV/EF en 361."""
    # 355 y 356: N(P) == L(R) sobre todas las cadenas binarias hasta longitud 6
    cadenas_01 = ["".join(t) for k in range(7) for t in product("01", repeat=k)]
    p355 = cargar_pda(DIR_PDA_P6 / "ej355_pila_vacia.jff")
    r355 = cargar_pda(DIR_PDA_P6 / "ej355_R_estado_final.jff")
    p356 = cargar_pda(DIR_PDA_P6 / "ej356_pila_vacia.jff")
    r356 = cargar_pda(DIR_PDA_P6 / "ej356_R_estado_final.jff")
    for w in cadenas_01:
        assert p355.acepta(w) is r355.acepta(w), f"355 P vs R difiere en {w!r}"
        assert p356.acepta(w) is r356.acepta(w), f"356 P vs R difiere en {w!r}"

    # 361: GIC (a) == PDA pila vacía (b) == PDA estado final (c)
    g361 = cargar_gramatica_jff(DIR_GRAM_P6 / "ej361a_ambn_gic.jff")
    p361b = cargar_pda(DIR_PDA_P6 / "ej361b_ambn_pila_vacia.jff")
    p361c = cargar_pda(DIR_PDA_P6 / "ej361c_ambn_estado_final.jff")
    cadenas_ab = ["".join(t) for k in range(6) for t in product("ab", repeat=k)]
    for w in cadenas_ab:
        m = len(w) - len(w.lstrip("a"))
        rest = w[m:]
        n = len(rest) - len(rest.lstrip("b"))
        esperado = (m + n == len(w)) and (n < m)
        assert p361b.acepta(w) is esperado, f"361(b) falló en {w!r}"
        assert p361c.acepta(w) is esperado, f"361(c) falló en {w!r}"
        assert analizar_fuerza_bruta(g361, w).aceptada is esperado, f"361(a) GIC falló en {w!r}"


# =============================================================================
# 4. SERIALIZACIÓN, PARSEO DE TRANSICIONES, CONTROLADOR Y LIENZO DE PRÁCTICA 5
# =============================================================================

def test_roundtrip_jff_json_y_parseo_texto():
    """Exportar e importar en `.jff`, `.json` y texto editable preserva el comportamiento del PDA."""
    orig = obtener_caso_por_clave("ej347").pda
    jff_txt = exportar_pda_jff_texto(orig)
    desde_jff = importar_pda_jff_texto(jff_txt)
    json_txt = exportar_pda_json_texto(orig)
    desde_json = importar_pda_json_texto(json_txt)
    tr_texto = formatear_transiciones_pda_texto(orig)
    trans_parseadas = parsear_transiciones_pda_texto(tr_texto)
    assert len(trans_parseadas) == len(orig.transiciones)

    for w in ("", "001", "010100", "0011", "110000", "01"):
        assert desde_jff.acepta(w) is orig.acepta(w)
        assert desde_json.acepta(w) is orig.acepta(w)


def test_controlador_paso_a_paso_y_lienzo_reutilizado_practica5():
    """Verifica avance/retroceso por transición, escena geométrica única y dibujo en LienzoAutomataFlet."""
    pda = cargar_pda(DIR_PDA_P6 / "anexo1_anbn.jff")
    ctrl = pda.crear_controlador("aabb")

    assert ctrl.indice_paso == 0
    assert not ctrl.puede_retroceder()
    assert ctrl.puede_avanzar()

    estados_adelante = [ctrl.paso_actual().estado]
    while ctrl.puede_avanzar():
        estados_adelante.append(ctrl.avanzar().estado)
    assert estados_adelante == ["q0", "q0", "q0", "q1", "q1", "q2"]

    estados_atras = [ctrl.paso_actual().estado]
    while ctrl.puede_retroceder():
        estados_atras.append(ctrl.retroceder().estado)
    assert list(reversed(estados_atras)) == estados_adelante

    # Verificar reutilización del motor geométrico y lienzo Flet de la Práctica 5
    for caso in CATALOGO:
        pos = calcular_posiciones_iniciales_pda(caso.pda, ANCHO_LIENZO_DEFECTO, ALTO_LIENZO_DEFECTO)
        assert len(set(pos.values())) == len(caso.pda.estados)
        for x, y in pos.values():
            assert math.isfinite(x) and math.isfinite(y)
        escena = construir_escena_pda(caso.pda, posiciones=pos)
        assert len(escena.nodos) == len(caso.pda.estados)
        assert len(escena.aristas) >= 1

    lienzo = LienzoAutomataFlet(titulo="Prueba PDA")
    escena_pda = lienzo.cargar_pda(pda)
    paso_vis = paso_pda_a_estado_visual(pda, ctrl.resultado, 0, ctrl.total_pasos() - 1)
    assert paso_vis.es_ultimo_paso is True
    assert paso_vis.aceptada is True
    assert paso_vis.aristas_lambda_activas == [("q1", "q2")]
    lienzo.actualizar_paso_visual(paso_vis, actualizar_ui=False)
    shapes = construir_shapes_flet(escena_pda, paso_visual=paso_vis)
    assert len(shapes) > 10

    svg = exportar_escena_svg(escena_pda, paso_visual=paso_vis, titulo="Anexo 1 PDA")
    assert svg.startswith("<svg") and "</svg>" in svg and "ACEPTADA" in svg
