"""Pruebas automatizadas de la Práctica 7: Equivalencia entre GIC y Autómatas de Pila.

Cubre:
- Separación estricta de capas por AST (sin Flet ni librerías externas de grafos en el núcleo).
- Parseo y validación de GIC (formato estándar y BNF) exigiendo una sola variable en el lado izquierdo.
- Analizador general de GIC (Earley) con derivación izquierda verificada, λ, ciclos unitarios y recursión izquierda.
- Conversión GIC → ADP (modos estándar, un estado y Greibach; criterios pila vacía y estado final)
  y correspondencia numerada/coloreada.
- Simulación y comparación GIC vs. ADP distinguiendo ACEPTADA, RECHAZADA e INCONCLUSO, y refutación
  ante discrepancia concluyente.
- Ejemplo de clase (tres modelos: λ, ab, aabb aceptadas; abab, aabbab rechazadas).
- Casos de la 6.ª Lista (2027-1): Ej. 368, 369, 377, 378, 379, 380 y autómata original adicional.
- Puntaje adicional: Conversión inversa ADP → GIC para autómatas por pila vacía y por estado final
  (incluyendo transiciones con desapilado λ) y normalización JFLAP (pop=1, push ∈ {0, 2}, único final).
- Validación de todos los archivos `.jff` generados y construcción de la interfaz Flet.
"""

from __future__ import annotations

import ast
from itertools import product
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

from equivalencia_gic_pda import (
    COMPARACION_COINCIDE,
    COMPARACION_DISCREPANCIA,
    COMPARACION_INCONCLUSO,
    VEREDICTO_ACEPTADA,
    VEREDICTO_INCONCLUSO,
    VEREDICTO_RECHAZADA,
    analizar_cadena_gic,
    comparar_modelos_cadena,
    comparar_modelos_lote,
    convertir_gic_a_pda,
    convertir_pda_a_gic,
    es_forma_normal_greibach,
    generar_reporte_equivalencia_texto,
    normalizar_pda_para_jflap,
    parsear_gramatica_texto,
    verificar_derivacion_izquierda,
)
from gramaticas import cargar_gramatica_jff
from pda import (
    CRITERIO_ESTADO_FINAL,
    CRITERIO_PILA_VACIA,
    AutomataPila,
    TransicionPila,
    cargar_pda,
)
from practica7_catalogo import (
    BNF_EJ377,
    DIR_GIC_P7,
    DIR_PDA_P7,
    construir_adp_original_adicional,
    construir_ej368_pda,
    construir_ej369_pda,
    construir_ejemplo_clase_gic,
    construir_ejemplo_clase_pda,
    construir_gic_original_adicional,
    obtener_caso_practica7_por_clave,
    obtener_catalogo_practica7,
)


RAIZ = Path(__file__).resolve().parent.parent


def _todas_cadenas(alfabeto: str, max_len: int) -> list[str]:
    salida = [""]
    for longitud in range(1, max_len + 1):
        for tup in product(alfabeto, repeat=longitud):
            salida.append("".join(tup))
    return salida


# =============================================================================
# 1. SEPARACIÓN DE CAPAS (LÓGICA PURA SIN FLET NI LIBRERÍAS DE GRAFOS)
# =============================================================================

@pytest.mark.parametrize("ruta_rel", ["src/equivalencia_gic_pda.py", "src/practica7_catalogo.py"])
def test_logica_practica7_sin_dependencias_ui_ni_grafos(ruta_rel: str) -> None:
    prohibidos = {"flet", "graphviz", "networkx", "pydot", "matplotlib", "tkinter"}
    arbol = ast.parse((RAIZ / ruta_rel).read_text(encoding="utf-8"))
    importados: set[str] = set()
    for nodo in ast.walk(arbol):
        if isinstance(nodo, ast.Import):
            for alias in nodo.names:
                importados.add(alias.name.split(".")[0])
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            importados.add(nodo.module.split(".")[0])
    assert importados.isdisjoint(prohibidos), f"{ruta_rel} importó módulos prohibidos: {importados & prohibidos}"


# =============================================================================
# 2. PARSEO Y VALIDACIÓN DE GIC (ESTÁNDAR Y BNF)
# =============================================================================

def test_parseo_gic_estandar_y_bnf() -> None:
    g_est = parsear_gramatica_texto("S -> aSb | λ")
    assert g_est.inicial == "S"
    assert g_est.variables == ["S"]
    assert g_est.terminales == ["a", "b"]
    assert len(g_est.producciones) == 2

    g_bnf = parsear_gramatica_texto(BNF_EJ377, simbolo_inicial="S")
    assert g_bnf.inicial == "S"
    assert set(g_bnf.variables) == {"S", "A", "B"}
    assert set(g_bnf.terminales) == {"a", "b", "c", "d"}
    assert len(g_bnf.producciones) == 7
    es_fng, obs = es_forma_normal_greibach(g_bnf)
    assert es_fng, obs


@pytest.mark.parametrize(
    "texto_invalido",
    [
        "",
        "AB -> a",
        "a -> b",
        "S => a",
        "s -> a",
    ],
)
def test_rechaza_gramaticas_invalidas_o_no_gic(texto_invalido: str) -> None:
    with pytest.raises(ValueError):
        parsear_gramatica_texto(texto_invalido)


# =============================================================================
# 3. ANALIZADOR EARLEY (λ, CICLOS UNITARIOS, RECURSIÓN IZQUIERDA, INCONCLUSO)
# =============================================================================

def test_analizador_gic_ciclos_unitarios_y_lambda_ej378() -> None:
    caso = obtener_caso_practica7_por_clave("ej378")
    for w in _todas_cadenas("01", 6):
        n = len(w)
        comp_rev = "".join("1" if c == "0" else "0" for c in reversed(w[: n // 2]))
        esperado = (n % 2 == 0) and (w[n // 2 :] == comp_rev)
        res = analizar_cadena_gic(caso.gramatica, w)
        assert res.aceptada is esperado, f"Falló Ej. 378 en {w!r}"
        if esperado:
            assert verificar_derivacion_izquierda(caso.gramatica, res.derivacion, w)


def test_analizador_gic_recursion_izquierda_ej380_y_limite_inconcluso() -> None:
    caso = obtener_caso_practica7_por_clave("ej380")
    for w in caso.cadenas_aceptadas:
        res = analizar_cadena_gic(caso.gramatica, w)
        assert res.veredicto == VEREDICTO_ACEPTADA
        assert verificar_derivacion_izquierda(caso.gramatica, res.derivacion, w)
    for w in caso.cadenas_rechazadas:
        res = analizar_cadena_gic(caso.gramatica, w)
        assert res.veredicto == VEREDICTO_RECHAZADA

    # Límite artificialmente pequeño dispara estado INCONCLUSO en Earley
    res_inc = analizar_cadena_gic(caso.gramatica, "0101", max_items=3)
    assert res_inc.veredicto == VEREDICTO_INCONCLUSO
    assert res_inc.inconcluso is True


# =============================================================================
# 4. EJEMPLO DE CLASE: LOS TRES MODELOS (ADP INICIAL, GIC, ADP RECONSTRUIDO)
# =============================================================================

def test_ejemplo_clase_tres_modelos_y_cadenas_obligatorias() -> None:
    adp_ini = construir_ejemplo_clase_pda()
    conv_inv = convertir_pda_a_gic(adp_ini)
    gic_simp = construir_ejemplo_clase_gic()
    conv_dir = convertir_gic_a_pda(gic_simp, criterio_aceptacion=CRITERIO_PILA_VACIA, modo="estandar")
    adp_rec = conv_dir.pda
    adp_norm = normalizar_pda_para_jflap(adp_ini).pda_normalizado

    # Cadenas obligatorias indicadas en el enunciado de la Práctica 7
    obligatorias_si = ["", "ab", "aabb"]
    obligatorias_no = ["abab", "aabbab"]

    for w in obligatorias_si:
        assert adp_ini.acepta(w)
        assert adp_norm.acepta(w)
        assert analizar_cadena_gic(conv_inv.gramatica_simplificada, w).aceptada
        r_g = analizar_cadena_gic(gic_simp, w)
        assert r_g.aceptada and verificar_derivacion_izquierda(gic_simp, r_g.derivacion, w)
        assert adp_rec.acepta(w)

    for w in obligatorias_no:
        assert not adp_ini.acepta(w)
        assert not adp_norm.acepta(w)
        assert not analizar_cadena_gic(conv_inv.gramatica_simplificada, w).aceptada
        assert not analizar_cadena_gic(gic_simp, w).aceptada
        assert not adp_rec.acepta(w)

    # Verificar estructura de 4 bloques en la conversión GIC -> ADP
    assert len(conv_dir.pasos_por_categoria("inicial")) == 1
    assert len(conv_dir.pasos_por_categoria("produccion")) == len(gic_simp.producciones)
    assert len(conv_dir.pasos_por_categoria("terminal")) == len(gic_simp.terminales)
    assert len(conv_dir.pasos_por_categoria("salida")) == 1

    # Verificar recorrido paso a paso (avanzar y retroceder) sobre 'aabb'
    ctrl = adp_rec.crear_controlador("aabb")
    assert ctrl.resultado.aceptada is True
    estados_ida: list[tuple[str, str, str]] = []
    while True:
        ps = ctrl.paso_actual()
        estados_ida.append((ps.estado, ps.entrada_pendiente_texto, ps.pila_tope_izq))
        if not ctrl.puede_avanzar():
            break
        ctrl.avanzar()
    estados_vuelta: list[tuple[str, str, str]] = []
    while True:
        ps = ctrl.paso_actual()
        estados_vuelta.append((ps.estado, ps.entrada_pendiente_texto, ps.pila_tope_izq))
        if not ctrl.puede_retroceder():
            break
        ctrl.retroceder()
    estados_vuelta.reverse()
    assert estados_ida == estados_vuelta


# =============================================================================
# 5. CONVERSIÓN GIC -> ADP (EJERCICIOS 377, 378, 379, 380 Y MODOS)
# =============================================================================

@pytest.mark.parametrize("criterio", [CRITERIO_PILA_VACIA, CRITERIO_ESTADO_FINAL])
def test_gic_a_pda_ej377_fng_y_estandar(criterio: str) -> None:
    caso = obtener_caso_practica7_por_clave("ej377")
    conv_fng = convertir_gic_a_pda(caso.gramatica, criterio_aceptacion=criterio, modo="greibach")
    conv_est = convertir_gic_a_pda(caso.gramatica, criterio_aceptacion=criterio, modo="estandar")

    for w in _todas_cadenas("abcd", 4):
        rg = analizar_cadena_gic(caso.gramatica, w)
        assert conv_fng.pda.acepta(w) is rg.aceptada, f"Discrepancia FNG en {w!r}"
        assert conv_est.pda.acepta(w) is rg.aceptada, f"Discrepancia estándar en {w!r}"


def test_gic_a_pda_modo_un_estado_pila_vacia() -> None:
    gic = construir_ejemplo_clase_gic()
    conv = convertir_gic_a_pda(gic, criterio_aceptacion=CRITERIO_PILA_VACIA, modo="un_estado")
    assert conv.pda.estados == ["q"]
    assert conv.pda.simbolo_inicial_pila == "S"
    assert conv.pda.criterio_aceptacion == CRITERIO_PILA_VACIA
    for w in _todas_cadenas("ab", 6):
        assert conv.pda.acepta(w) is analizar_cadena_gic(gic, w).aceptada


def test_gic_a_pda_ej378_y_ej379_exhaustivo() -> None:
    for clave, alf, max_l in [("ej378", "01", 6), ("ej379", "ab", 5)]:
        caso = obtener_caso_practica7_por_clave(clave)
        cadenas = _todas_cadenas(alf, max_l)
        rep_pv = comparar_modelos_lote(caso.gramatica, caso.pda_principal, cadenas)
        assert rep_pv.discrepancias == 0
        assert rep_pv.inconclusos == 0
        assert rep_pv.coincidencias == len(cadenas)
        assert caso.pda_secundario is not None
        rep_ef = comparar_modelos_lote(caso.gramatica, caso.pda_secundario, cadenas)
        assert rep_ef.discrepancias == 0
        assert rep_ef.inconclusos == 0


def test_ej380_distingue_aceptada_e_inconcluso_sin_discrepancias() -> None:
    caso = obtener_caso_practica7_por_clave("ej380")
    # Las aceptadas coinciden de forma concluyente; las rechazadas en el ADP top-down
    # alcanzan el límite por la recursión izquierda S -> S0 y se reportan como INCONCLUSO.
    rep = comparar_modelos_lote(
        caso.gramatica,
        caso.pda_principal,
        list(caso.cadenas_aceptadas) + list(caso.cadenas_rechazadas),
        max_configuraciones_pda=1500,
    )
    assert rep.discrepancias == 0
    assert not rep.equivalencia_refutada
    assert rep.coincidencias == len(caso.cadenas_aceptadas)
    assert rep.inconclusos == len(caso.cadenas_rechazadas)
    texto_rep = generar_reporte_equivalencia_texto(rep)
    assert VEREDICTO_ACEPTADA in texto_rep
    assert VEREDICTO_INCONCLUSO in texto_rep


# =============================================================================
# 6. REPORTE COMPARATIVO: DETECCIÓN DE DISCREPANCIA CONCLUYENTE
# =============================================================================

def test_comparador_refuta_equivalencia_con_modelos_distintos() -> None:
    gic_anbn = construir_ejemplo_clase_gic()          # L = {a^n b^n | n >= 0}
    pda_anbn1 = construir_adp_original_adicional()    # L = {a^n b^{n+1} | n >= 0}

    comp_ab = comparar_modelos_cadena(gic_anbn, pda_anbn1, "ab")
    assert comp_ab.veredicto_gic == VEREDICTO_ACEPTADA
    assert comp_ab.veredicto_pda == VEREDICTO_RECHAZADA
    assert comp_ab.estado_comparacion == COMPARACION_DISCREPANCIA

    rep = comparar_modelos_lote(gic_anbn, pda_anbn1, ["", "ab", "b", "abb", "aa"])
    assert rep.equivalencia_refutada is True
    assert rep.discrepancias >= 3
    assert "REFUTADA" in rep.dictamen


def test_comparador_reporta_inconcluso_si_pda_alcanza_limite() -> None:
    gic = parsear_gramatica_texto("S -> Sa | b")
    pda = convertir_gic_a_pda(gic, criterio_aceptacion=CRITERIO_PILA_VACIA).pda
    comp = comparar_modelos_cadena(gic, pda, "a", max_configuraciones_pda=80)
    assert comp.veredicto_gic == VEREDICTO_RECHAZADA
    assert comp.veredicto_pda == VEREDICTO_INCONCLUSO
    assert comp.estado_comparacion == COMPARACION_INCONCLUSO


# =============================================================================
# 7. ADP -> GIC (LISTA 6: EJ. 368, 369, NORMALIZACIÓN JFLAP Y PUNTAJE ADICIONAL)
# =============================================================================

def test_ej368_adp_a_gic_normalizacion_y_alpha0() -> None:
    pda_z = construir_ej368_pda("Z")
    pda_a0 = construir_ej368_pda("α0")
    conv = convertir_pda_a_gic(pda_z)
    norm = normalizar_pda_para_jflap(pda_z)

    # Condiciones estrictas de Convert to Grammar en JFLAP 7.1
    _validar_precondiciones_jflap_convert_to_grammar(norm.pda_normalizado)
    assert any(i.rol == "original" for i in norm.transiciones_info)
    assert any(i.rol == "auxiliar" for i in norm.transiciones_info)

    for w in _todas_cadenas("01", 6):
        a_z = pda_z.acepta(w)
        a_a0 = pda_a0.acepta(w)
        a_norm = norm.pda_normalizado.acepta(w)
        a_gic = analizar_cadena_gic(conv.gramatica_simplificada, w).aceptada
        assert a_z == a_a0 == a_norm == a_gic, f"Discrepancia Ej. 368 en {w!r}"


def test_ej369_adp_a_gic_cadenas_00_y_01_y_exhaustivo() -> None:
    pda_z = construir_ej369_pda("Z")
    pda_a0 = construir_ej369_pda("α0")
    conv = convertir_pda_a_gic(pda_z)
    norm = normalizar_pda_para_jflap(pda_z)

    _validar_precondiciones_jflap_convert_to_grammar(norm.pda_normalizado)

    # Pruebas explícitas pedidas en el enunciado del Ejercicio 369
    assert pda_z.acepta("00") is True
    assert pda_z.acepta("01") is False
    assert norm.pda_normalizado.acepta("00") is True
    assert norm.pda_normalizado.acepta("01") is False
    r00 = analizar_cadena_gic(conv.gramatica_simplificada, "00")
    r01 = analizar_cadena_gic(conv.gramatica_simplificada, "01")
    assert r00.aceptada is True and verificar_derivacion_izquierda(conv.gramatica_simplificada, r00.derivacion, "00")
    assert r01.aceptada is False

    for w in _todas_cadenas("01", 6):
        assert (
            pda_z.acepta(w)
            == pda_a0.acepta(w)
            == norm.pda_normalizado.acepta(w)
            == analizar_cadena_gic(conv.gramatica_simplificada, w).aceptada
        ), f"Discrepancia Ej. 369 en {w!r}"


def test_puntaje_adicional_adp_original_anbn1() -> None:
    pda_orig = construir_adp_original_adicional()
    conv = convertir_pda_a_gic(pda_orig)
    gic_manual = construir_gic_original_adicional()
    norm = normalizar_pda_para_jflap(pda_orig)
    pda_rec = convertir_gic_a_pda(gic_manual, criterio_aceptacion=CRITERIO_PILA_VACIA).pda

    _validar_precondiciones_jflap_convert_to_grammar(norm.pda_normalizado)

    for w in _todas_cadenas("ab", 6):
        # Oráculo formal: a^n b^{n+1} con n >= 0
        esperado = False
        for n in range(0, 4):
            if w == ("a" * n) + ("b" * (n + 1)):
                esperado = True
                break
        assert pda_orig.acepta(w) is esperado
        assert norm.pda_normalizado.acepta(w) is esperado
        assert analizar_cadena_gic(conv.gramatica_simplificada, w).aceptada is esperado
        assert analizar_cadena_gic(gic_manual, w).aceptada is esperado
        assert pda_rec.acepta(w) is esperado


def test_puntaje_adicional_conversion_inversa_desde_estado_final_y_desapila_lambda() -> None:
    """Verifica la conversión inversa ADP → GIC cuando el ADP de entrada acepta por estado final
    y además tiene transiciones con desapilado λ (estilo C1/C2/C3 de Lista 6 y Anexo 1 de Práctica 6).
    """
    # 1. Anexo 1 de Práctica 6: L = {a^n b^n | n >= 1}, aceptación por estado final
    pda_anexo1 = cargar_pda(RAIZ / "automatas" / "practica6" / "anexo1_anbn.jff")
    conv_a1 = convertir_pda_a_gic(pda_anexo1)
    assert "estado final" in conv_a1.explicacion_criterio.lower()
    assert conv_a1.pda_pila_vacia.criterio_aceptacion == CRITERIO_PILA_VACIA
    for w in _todas_cadenas("ab", 6):
        assert analizar_cadena_gic(conv_a1.gramatica_simplificada, w).aceptada is pda_anexo1.acepta(w)

    # 2. Autómata estilo C2 de Lista 6 (estado final + desapila λ + pila residual no vacía):
    #    L = {0^n 1 | n >= 1}
    pda_c2 = AutomataPila(
        estados=["q0", "q1"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=["Z", "a"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=["q1"],
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        transiciones=[
            TransicionPila("q0", "0", "", "a", "q0"),
            TransicionPila("q0", "1", "a", "", "q1"),
        ],
    )
    conv_c2 = convertir_pda_a_gic(pda_c2)
    assert "estado final" in conv_c2.explicacion_criterio.lower()
    assert "desapila = λ" in conv_c2.explicacion_criterio
    for w in _todas_cadenas("01", 5):
        esperado = len(w) >= 2 and w[-1] == "1" and all(c == "0" for c in w[:-1])
        assert pda_c2.acepta(w) is esperado
        assert analizar_cadena_gic(conv_c2.gramatica_simplificada, w).aceptada is esperado


def _validar_precondiciones_jflap_convert_to_grammar(pda_norm: AutomataPila) -> None:
    assert pda_norm.simbolo_inicial_pila == "Z"
    assert pda_norm.criterio_aceptacion == CRITERIO_ESTADO_FINAL
    assert len(pda_norm.aceptacion) == 1
    qf = pda_norm.aceptacion[0]
    for tr in pda_norm.transiciones:
        toks_des = pda_norm.tokenizar_pila(tr.desapila)
        toks_ap = pda_norm.tokenizar_pila(tr.apila)
        assert len(toks_des) == 1, f"Transición {tr} no retira exactamente 1 símbolo."
        assert len(toks_ap) in (0, 2), f"Transición {tr} apila {len(toks_ap)} símbolos (JFLAP exige 0 o 2)."
        assert tr.origen != qf, "El estado final único no debe tener salidas."
        if tr.destino == qf:
            assert toks_des == ("Z",) and toks_ap == ()


# =============================================================================
# 8. INTEGRIDAD DE TODOS LOS ARCHIVOS .JFF DE LA PRÁCTICA 7 Y COMPONENTE FLET
# =============================================================================

def test_todos_los_archivos_jff_practica7_existen_y_son_validos() -> None:
    catalogo = obtener_catalogo_practica7()
    for caso in catalogo:
        ruta_g = DIR_GIC_P7 / caso.archivo_gic_jff
        ruta_p = DIR_PDA_P7 / caso.archivo_pda_jff
        assert ruta_g.exists(), f"Falta GIC .jff: {ruta_g}"
        assert ruta_p.exists(), f"Falta ADP .jff: {ruta_p}"

        # Verificar XML nativo de JFLAP 7.1
        raiz_g = ET.fromstring(ruta_g.read_text(encoding="utf-8"))
        assert raiz_g.findtext("type") == "grammar"
        raiz_p = ET.fromstring(ruta_p.read_text(encoding="utf-8"))
        assert raiz_p.findtext("type") == "pda"

        g_cargada = cargar_gramatica_jff(ruta_g)
        p_cargado = cargar_pda(ruta_p)

        comp_ok = comparar_modelos_cadena(g_cargada, p_cargado, caso.cadena_demo_aceptada)
        assert comp_ok.veredicto_gic == VEREDICTO_ACEPTADA
        assert comp_ok.veredicto_pda == VEREDICTO_ACEPTADA
        assert comp_ok.estado_comparacion == COMPARACION_COINCIDE

        comp_no = comparar_modelos_cadena(g_cargada, p_cargado, caso.cadena_demo_rechazada)
        assert comp_no.veredicto_gic == VEREDICTO_RECHAZADA
        assert comp_no.estado_comparacion != COMPARACION_DISCREPANCIA

        if caso.archivo_pda_sec_jff is not None:
            ruta_s = DIR_PDA_P7 / caso.archivo_pda_sec_jff
            assert ruta_s.exists(), f"Falta ADP secundario .jff: {ruta_s}"
            p_sec = cargar_pda(ruta_s)
            assert p_sec.acepta(caso.cadena_demo_aceptada) is True


def test_interfaz_flet_practica7_construccion_limpia() -> None:
    import flet as ft
    from equivalencia_ui import construir_seccion_practica7

    class _PaginaDummy:
        def update(self) -> None:
            pass

    contenedor = construir_seccion_practica7(_PaginaDummy())  # type: ignore[arg-type]
    assert isinstance(contenedor, ft.Container)
