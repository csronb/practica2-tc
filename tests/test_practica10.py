"""Pruebas automatizadas de la Práctica 10 (Teoría de la Computación · ESCOM — IPN).

Verifica:
- Ejercicio 1:
  - M1 y M2 deciden L1 = {n0(w) = n1(w)} y L2 = {a^n b^n c^n} en >= 5 aceptadas y >= 5 rechazadas.
  - Propiedad de detención acotada (cota cuadrática de pasos en función de |w|).
  - M1_loop y M2_loop aceptan exactamente el mismo lenguaje, pero NO se detienen (INCONCLUSO)
    con cadenas fuera del lenguaje diseñadas para disparar el ciclo de periodo 2.
- Ejercicio 2:
  - Congruencia exacta entre el decisor de fuerza bruta (2^n) y el de programación dinámica O(nW)
    para el problema de la mochila 0/1 (versión de decisión con cota K).
  - Congruencia exacta entre BFS sobre grafo de estados y el criterio polinomial de Bézout para
    el problema de los jarrones, incluyendo la ruta mínima de 6 pasos para (4 L, 3 L -> 2 L).
- Ejercicio 3:
  - AFD completo de identificadores (sobre {l, d, _} y lexemas concretos).
  - Generación reproducible de los diagramas SVG en `evidencias/practica10/`.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from src.practica10_modelos import (
    AFDIdentificadores,
    ObjetoMochila,
    PRUEBAS_M1_ACEPTADAS,
    PRUEBAS_M1_BUCLE,
    PRUEBAS_M1_RECHAZADAS,
    PRUEBAS_M2_ACEPTADAS,
    PRUEBAS_M2_BUCLE,
    PRUEBAS_M2_RECHAZADAS,
    construir_m1_igual_0s_1s,
    construir_m1_variante_no_detiene,
    construir_m2_anbncn,
    construir_m2_variante_no_detiene,
    decidir_jarrones_bezout,
    decidir_jarrones_bfs,
    decidir_mochila_dp,
    decidir_mochila_fuerza_bruta,
    generar_diagramas_practica10,
)
from src.turing import VEREDICTO_ACEPTADA, VEREDICTO_INCONCLUSO, VEREDICTO_RECHAZADA


# ---------------------------------------------------------------------------
# Ejercicio 1 — M1 y M1_loop (L1 = {w ∈ {0,1}* | n_0(w) = n_1(w)})
# ---------------------------------------------------------------------------

def test_m1_tupla_y_restriccion_blanco() -> None:
    m1 = construir_m1_igual_0s_1s()
    assert m1.simbolo_blanco in m1.alfabeto_cinta
    assert m1.simbolo_blanco not in m1.alfabeto_entrada
    assert set(m1.alfabeto_entrada).issubset(set(m1.alfabeto_cinta))
    assert not m1.usa_movimiento_s


@pytest.mark.parametrize("cadena", PRUEBAS_M1_ACEPTADAS)
def test_m1_acepta_entradas_validas(cadena: str) -> None:
    m1 = construir_m1_igual_0s_1s()
    res = m1.simular(cadena, limite_pasos=500)
    assert res.veredicto == VEREDICTO_ACEPTADA
    assert res.estado_final == "qf"


@pytest.mark.parametrize("cadena", PRUEBAS_M1_RECHAZADAS)
def test_m1_rechaza_entradas_invalidas(cadena: str) -> None:
    m1 = construir_m1_igual_0s_1s()
    res = m1.simular(cadena, limite_pasos=500)
    assert res.veredicto == VEREDICTO_RECHAZADA
    assert res.estado_final != "qf"


def test_m1_decide_exhaustivamente_todas_las_cadenas_hasta_longitud_6() -> None:
    m1 = construir_m1_igual_0s_1s()
    for longitud in range(0, 7):
        for mascara in range(1 << longitud):
            w = "".join("1" if (mascara >> i) & 1 else "0" for i in range(longitud))
            res = m1.simular(w, limite_pasos=500)
            esperado = VEREDICTO_ACEPTADA if w.count("0") == w.count("1") else VEREDICTO_RECHAZADA
            assert res.veredicto == esperado, f"Fallo en w={w!r}: {res.veredicto}"
            # Cota teórica de pasos: a lo sumo (n//2 + 1) * (2n + 3)
            cota_pasos = (longitud // 2 + 1) * (2 * longitud + 3) + 2
            assert res.pasos_ejecutados <= cota_pasos


def test_m1_variante_reconoce_l1_pero_no_detiene_en_bucle() -> None:
    m1_loop = construir_m1_variante_no_detiene()
    # Acepta exactamente las mismas cadenas que M1
    for w in PRUEBAS_M1_ACEPTADAS:
        res = m1_loop.simular(w, limite_pasos=300)
        assert res.veredicto == VEREDICTO_ACEPTADA
    # Con más 1s que 0s aún se detiene y rechaza en q2
    assert m1_loop.simular("1", limite_pasos=200).veredicto == VEREDICTO_RECHAZADA
    assert m1_loop.simular("011", limite_pasos=200).veredicto == VEREDICTO_RECHAZADA
    # Con más 0s que 1s entra en ciclo infinito (INCONCLUSO)
    for w_bucle in PRUEBAS_M1_BUCLE:
        res = m1_loop.simular(w_bucle, limite_pasos=120)
        assert res.veredicto == VEREDICTO_INCONCLUSO
        assert res.estado_final in {"q1", "q_inf"}


# ---------------------------------------------------------------------------
# Ejercicio 1 — M2 y M2_loop (L2 = {a^n b^n c^n | n >= 0})
# ---------------------------------------------------------------------------

def test_m2_tupla_y_restriccion_blanco() -> None:
    m2 = construir_m2_anbncn()
    assert m2.simbolo_blanco in m2.alfabeto_cinta
    assert m2.simbolo_blanco not in m2.alfabeto_entrada
    assert set(m2.alfabeto_entrada).issubset(set(m2.alfabeto_cinta))
    assert not m2.usa_movimiento_s


@pytest.mark.parametrize("cadena", PRUEBAS_M2_ACEPTADAS)
def test_m2_acepta_entradas_validas(cadena: str) -> None:
    m2 = construir_m2_anbncn()
    res = m2.simular(cadena, limite_pasos=500)
    assert res.veredicto == VEREDICTO_ACEPTADA
    assert res.estado_final == "qf"


@pytest.mark.parametrize("cadena", PRUEBAS_M2_RECHAZADAS)
def test_m2_rechaza_entradas_invalidas(cadena: str) -> None:
    m2 = construir_m2_anbncn()
    res = m2.simular(cadena, limite_pasos=500)
    assert res.veredicto == VEREDICTO_RECHAZADA
    assert res.estado_final != "qf"


def test_m2_variante_reconoce_l2_pero_no_detiene_en_bucle() -> None:
    m2_loop = construir_m2_variante_no_detiene()
    for w in PRUEBAS_M2_ACEPTADAS:
        res = m2_loop.simular(w, limite_pasos=300)
        assert res.veredicto == VEREDICTO_ACEPTADA
    # Cadenas que fallan en q0, q1, q4 o q5 aún rechazan
    assert m2_loop.simular("a", limite_pasos=200).veredicto == VEREDICTO_RECHAZADA
    assert m2_loop.simular("abbcc", limite_pasos=200).veredicto == VEREDICTO_RECHAZADA
    assert m2_loop.simular("abcabc", limite_pasos=200).veredicto == VEREDICTO_RECHAZADA
    # Cadenas donde q2 llega a B sin hallar 'c' entran en ciclo infinito
    for w_bucle in PRUEBAS_M2_BUCLE:
        res = m2_loop.simular(w_bucle, limite_pasos=120)
        assert res.veredicto == VEREDICTO_INCONCLUSO
        assert res.estado_final in {"q2", "q_inf"}


# ---------------------------------------------------------------------------
# Ejercicio 2 — Problema de la Mochila 0/1 (decisión) y Problema de los Jarrones
# ---------------------------------------------------------------------------

def test_mochila_fuerza_bruta_y_dp_coinciden() -> None:
    objetos = [
        ObjetoMochila("o1", peso=2, valor=3),
        ObjetoMochila("o2", peso=3, valor=4),
        ObjetoMochila("o3", peso=4, valor=5),
        ObjetoMochila("o4", peso=5, valor=8),
    ]
    # Capacidad W = 7: óptimo es {o1, o4} -> peso 7, valor 11
    ok_fb, elegidos, peso, valor = decidir_mochila_fuerza_bruta(objetos, capacidad_w=7, cota_k=11)
    ok_dp, optimo = decidir_mochila_dp(objetos, capacidad_w=7, cota_k=11)
    assert ok_fb is True and ok_dp is True
    assert optimo == 11
    assert peso <= 7 and valor >= 11
    assert set(elegidos) == {"o1", "o4"}

    # Cota inalcanzable K = 12 con W = 7
    ok_fb_no, _, _, _ = decidir_mochila_fuerza_bruta(objetos, capacidad_w=7, cota_k=12)
    ok_dp_no, optimo_no = decidir_mochila_dp(objetos, capacidad_w=7, cota_k=12)
    assert ok_fb_no is False and ok_dp_no is False
    assert optimo_no == 11

    # Barrido de capacidades y cotas
    for w_cap in range(0, 15):
        for k_cota in range(0, 22):
            a_fb, _, _, _ = decidir_mochila_fuerza_bruta(objetos, w_cap, k_cota)
            a_dp, _ = decidir_mochila_dp(objetos, w_cap, k_cota)
            assert a_fb == a_dp


def test_jarrones_bfs_y_bezout_coinciden() -> None:
    # Instancia clásica: (4 L, 3 L, meta 2 L)
    ok, camino, alcanzables = decidir_jarrones_bfs(4, 3, 2)
    assert ok is True
    assert decidir_jarrones_bezout(4, 3, 2) is True
    assert len(alcanzables) == 14
    assert len(camino) - 1 == 4  # 4 transiciones mínimas: (0,0)->(0,3)->(3,0)->(3,3)->(4,2)
    assert camino[0][1] == (0, 0)
    assert camino[-1][1][0] == 2 or camino[-1][1][1] == 2

    # Instancia no perteneciente al lenguaje: (4 L, 2 L, meta 3 L) pues gcd(4, 2) = 2 no divide a 3
    ok_no, camino_no, _ = decidir_jarrones_bfs(4, 2, 3)
    assert ok_no is False
    assert camino_no == []
    assert decidir_jarrones_bezout(4, 2, 3) is False

    # Barrido general de congruencia BFS <-> Bézout
    for c1 in range(1, 9):
        for c2 in range(1, 9):
            for meta in range(0, max(c1, c2) + 2):
                ok_bfs, _, _ = decidir_jarrones_bfs(c1, c2, meta)
                ok_bez = decidir_jarrones_bezout(c1, c2, meta)
                assert ok_bfs == ok_bez, f"Discrepancia en ({c1}, {c2}, {meta})"


# ---------------------------------------------------------------------------
# Ejercicio 3 — AFD de identificadores y diagramas SVG
# ---------------------------------------------------------------------------

def test_afd_identificadores_acepta_y_rechaza() -> None:
    afd = AFDIdentificadores()
    validos = ["x", "_tmp", "contador_1", "A9_b0", "__init__"]
    invalidos = ["", "1abc", "9", "0_var", "mi-var", "a b"]

    for lex in validos:
        ok, _, traza = afd.acepta_identificador(lex)
        assert ok is True
        assert traza[-1] == "q1"

    for lex in invalidos:
        ok, _, _ = afd.acepta_identificador(lex)
        assert ok is False

    # Verificación sobre el alfabeto abstracto {l, d, _} (usado en AUTECH)
    for w_ok in ("l", "_", "ld", "_ldd", "l_d"):
        ok, _ = afd.acepta_abstracta(w_ok)
        assert ok is True
    for w_no in ("", "d", "dl", "d_", "ddd"):
        ok, _ = afd.acepta_abstracta(w_no)
        assert ok is False


def test_generar_diagramas_practica10(tmp_path: Path) -> None:
    rutas = generar_diagramas_practica10(destino=tmp_path)
    assert len(rutas) == 3
    for ruta in rutas:
        assert ruta.exists()
        texto = ruta.read_text(encoding="utf-8")
        assert texto.startswith("<svg ")
        assert "</svg>" in texto


def test_evidencias_autech_y_jff_presentes() -> None:
    raiz = Path(__file__).resolve().parent.parent
    evid = raiz / "evidencias" / "practica10"
    esperadas = [
        "01_grafo_jarrones_4_3_meta2.svg",
        "02_fases_compilador_y_teoria.svg",
        "03_arbol_derivacion_aritmetica.svg",
        "autech_m1_grafo.png",
        "autech_m1_aceptada_simulacion.png",
        "autech_m1_rechazada_simulacion.png",
        "autech_m1_loop_simulacion.png",
        "autech_m2_grafo.png",
        "autech_m2_aceptada_simulacion.png",
        "autech_m2_rechazada_simulacion.png",
        "autech_m2_loop_simulacion.png",
        "autech_ej2_afd_jarrones.png",
        "autech_ej2_afd_jarrones_pruebas.png",
        "autech_ej3_afd_identificadores.png",
        "autech_ej3_afd_pruebas.png",
    ]
    for nombre in esperadas:
        ruta = evid / nombre
        assert ruta.exists() and ruta.stat().st_size > 1000, f"Falta o está vacía: {ruta}"

    for jff in ("ej2_afd_jarrones_4_3.jff", "ej3_afd_identificadores.jff"):
        ruta_jff = raiz / "automatas" / "practica10" / jff
        assert ruta_jff.exists()
        assert "<type>fa</type>" in ruta_jff.read_text(encoding="utf-8")
