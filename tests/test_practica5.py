"""Suite de pruebas automatizadas con pytest para la Práctica 5 (Ejercicio 3.3 y etapas previas de Ejercicio 1).

Verifica de forma desacoplada de la interfaz gráfica:
1. Separación estricta entre el módulo puro de cálculo (`src/visualizacion.py`) y el dibujo
   en Flet (`src/lienzo_flet.py`).
2. Que el algoritmo propio de posicionamiento asigna una posición única y dentro del lienzo a
   cada estado en todos los autómatas (AFD, AFN, AFN-λ) y en los resultados de las Prácticas
   3 y 4, además de validar ciclos, aristas bidireccionales sin encimamiento y arrastre.
3. Que la secuencia de estados y transiciones resaltados durante la simulación gráfica (al
   avanzar y al retroceder símbolo por símbolo) coincide exactamente con el recorrido calculado
   por el simulador del núcleo (`AutomataFinito.simular`).
4. Que el resultado final de la simulación gráfica coincide con el de las Prácticas 2, 3 y 4.
5. Que la gramática propia (alcance previo a Forma Normal: eliminación de λ, unitarias y
   símbolos inútiles) se serializa en formato `.jff` válido de JFLAP 7.1 y preserva la
   equivalencia sobre cinco cadenas que pertenecen al lenguaje y cinco que no pertenecen.
"""

from __future__ import annotations

import ast
import math
from pathlib import Path
import xml.etree.ElementTree as ET
import pytest

from automata import AutomataFinito
from expresiones import er_a_automata_completo
from formatos import cargar_automata
from gramaticas import (
    CADENAS_PRUEBA_GRAMATICA_PROPIA,
    analizar_fuerza_bruta,
    cargar_gramatica_jff,
    gramatica_propia_practica5,
    simplificar_gramatica,
    verificar_tipo_gic,
)
from lienzo_flet import LienzoAutomataFlet, construir_shapes_flet
from validadores import ESPECIFICACIONES_VALIDADORES, obtener_validador
from visualizacion import (
    ALTO_LIENZO_DEFECTO,
    ANCHO_LIENZO_DEFECTO,
    calcular_posiciones_iniciales,
    calcular_recorrido_visual,
    construir_escena_automata,
    crear_controlador_simulacion,
    encontrar_estado_en_punto,
    exportar_escena_svg,
    formatear_etiqueta_simbolos,
    reubicar_estado,
)

RAIZ = Path(__file__).resolve().parent.parent
DIR_P3_CASOS = RAIZ / "automatas" / "practica3" / "casos-de-prueba"
DIR_P4_EJ3 = RAIZ / "automatas" / "practica4" / "afd-a-er"
DIR_GRAM_P5 = RAIZ / "gramaticas" / "practica5"

ARCHIVOS_P3 = sorted(DIR_P3_CASOS.glob("*.jff"))
ARCHIVOS_P4_EJ3 = sorted(DIR_P4_EJ3.glob("*.jff"))


def _verificar_posiciones_unicas_y_validas(
    automata: AutomataFinito,
    ancho: float = ANCHO_LIENZO_DEFECTO,
    alto: float = ALTO_LIENZO_DEFECTO,
) -> dict[str, tuple[float, float]]:
    pos = calcular_posiciones_iniciales(automata, ancho=ancho, alto=alto)
    assert set(pos.keys()) == set(automata.estados)
    assert len(set(pos.values())) == len(automata.estados), (
        f"Se detectaron coordenadas repetidas en {automata.estados}: {pos}"
    )
    for estado, (x, y) in pos.items():
        assert math.isfinite(x) and math.isfinite(y), f"Coordenada no finita para {estado}"
        assert 0.0 <= x <= ancho, f"x={x} fuera de [0, {ancho}] para {estado}"
        assert 0.0 <= y <= alto, f"y={y} fuera de [0, {alto}] para {estado}"
    # Comprobar distancia estrictamente positiva entre todo par de estados distintos
    lista = list(pos.items())
    for i in range(len(lista)):
        q1, (x1, y1) = lista[i]
        for j in range(i + 1, len(lista)):
            q2, (x2, y2) = lista[j]
            assert math.hypot(x2 - x1, y2 - y1) > 1.0, (
                f"Los estados {q1} y {q2} quedaron encimados en {(x1, y1)} y {(x2, y2)}"
            )
    return pos


# =============================================================================
# 1. SEPARACIÓN ESTRICTA ENTRE CÁLCULO PURO Y DIBUJO EN FLET (3.3)
# =============================================================================

def test_calculo_separado_del_dibujo_sin_dependencias_externas():
    """Verifica mediante AST que visualizacion.py y gramaticas.py no importan Flet ni libs de grafos."""
    prohibidos = {"flet", "graphviz", "networkx", "pydot", "matplotlib", "tkinter"}
    for nombre in ("visualizacion.py", "gramaticas.py"):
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
            f"{nombre} no debe importar bibliotecas gráficas ni de grafos: {importados & prohibidos}"
        )


# =============================================================================
# 2. POSICIÓN ÚNICA POR ESTADO EN TODOS LOS AUTÓMATAS Y CONVERSIONES (3.1 y 3.3)
# =============================================================================

@pytest.mark.parametrize("ruta_jff", ARCHIVOS_P3, ids=lambda p: p.stem)
def test_posiciones_unicas_casos_practica3_y_conversiones(ruta_jff: Path):
    """Comprueba posición única en cada autómata de Práctica 3 y en sus conversiones."""
    orig = cargar_automata(ruta_jff)
    _verificar_posiciones_unicas_y_validas(orig)

    sin_l = orig.eliminar_transiciones_lambda_detallado().automata_sin_lambda
    _verificar_posiciones_unicas_y_validas(sin_l)

    afd = orig.construccion_subconjuntos_detallada().afd
    _verificar_posiciones_unicas_y_validas(afd)

    afd_min = afd.minimizar_afd_detallado().afd_minimo
    _verificar_posiciones_unicas_y_validas(afd_min)


@pytest.mark.parametrize("ruta_jff", ARCHIVOS_P4_EJ3, ids=lambda p: p.stem)
def test_posiciones_unicas_casos_practica4_afd_a_er(ruta_jff: Path):
    """Comprueba posición única en los AFD del Ejercicio 3 de la Práctica 4."""
    afd = cargar_automata(ruta_jff)
    _verificar_posiciones_unicas_y_validas(afd)


@pytest.mark.parametrize(
    "er,alfabeto",
    [
        ("a + b*", ["a", "b"]),
        ("(ab)*a", ["a", "b"]),
        ("(a + b)*abb", ["a", "b"]),
        ("a(ba)* + b", ["a", "b"]),
        ("(a + b)*b", ["a", "b"]),
    ],
)
def test_posiciones_unicas_practica4_er_a_automata(er: str, alfabeto: list[str]):
    """Comprueba posición única en AFN-λ (Kleene I), AFN, AFD y AFD mínimo de Práctica 4."""
    res = er_a_automata_completo(er, alfabeto=alfabeto)
    for aut in (res.afn_lambda, res.afn, res.afd, res.afd_minimo):
        _verificar_posiciones_unicas_y_validas(aut)


@pytest.mark.parametrize("clave_val", list(ESPECIFICACIONES_VALIDADORES.keys()))
def test_posiciones_unicas_validadores_practica4(clave_val: str):
    """Comprueba posición única en el AFD y el AFD mínimo de los 4 validadores de Práctica 4."""
    val = obtener_validador(clave_val)
    _verificar_posiciones_unicas_y_validas(val.afd)
    _verificar_posiciones_unicas_y_validas(val.afd_minimo)


def test_posiciones_unicas_casos_borde_un_estado_y_grafo_grande():
    """Verifica casos límite: autómata de 1 estado, inaccesibles y grafo de 25 estados."""
    unico = AutomataFinito(
        alfabeto=["0"],
        estados=["q0"],
        inicial="q0",
        aceptacion=["q0"],
        transiciones={("q0", "0"): ["q0"]},
    )
    _verificar_posiciones_unicas_y_validas(unico)

    estados_25 = [f"q{i}" for i in range(25)]
    trans_25 = {(f"q{i}", "a"): [f"q{i + 1}"] for i in range(20)}
    trans_25[("q20", "b")] = ["q0"]
    # q21..q24 son inaccesibles desde q0
    grande = AutomataFinito(
        alfabeto=["a", "b"],
        estados=estados_25,
        inicial="q0",
        aceptacion=["q20"],
        transiciones=trans_25,
    )
    _verificar_posiciones_unicas_y_validas(grande)


# =============================================================================
# 3. GEOMETRÍA: CICLOS, BIDIRECCIONALES SIN ENCIMAMIENTO Y ARRASTRE (3.1)
# =============================================================================

def test_geometria_ciclos_bidireccionales_sin_encimamiento_y_arrastre():
    """Comprueba que ciclos y transiciones bidireccionales no se enciman y que el arrastre recalcula la escena."""
    m254 = cargar_automata(DIR_P4_EJ3 / "ej254_termina_en_1.jff")
    escena = construir_escena_automata(m254)

    assert escena.flecha_inicial is not None
    assert escena.nodos["A"].es_inicial is True
    assert escena.nodos["B"].es_aceptacion is True

    por_par = {(a.origen, a.destino): a for a in escena.aristas}
    # Ciclos sobre A y sobre B
    for q in ("A", "B"):
        ciclo = por_par[(q, q)]
        assert ciclo.tipo == "ciclo"
        assert ciclo.control2 is not None
        nodo = escena.nodos[q]
        dist_etiq = math.hypot(ciclo.pos_etiqueta[0] - nodo.x, ciclo.pos_etiqueta[1] - nodo.y)
        assert dist_etiq > nodo.radio, "La etiqueta del ciclo no debe quedar sobre el círculo del estado."

    # Transiciones bidireccionales A -> B y B -> A curvadas en lados opuestos
    ab = por_par[("A", "B")]
    ba = por_par[("B", "A")]
    assert ab.tipo == "curva" and ba.tipo == "curva"
    assert ab.es_bidireccional and ba.es_bidireccional
    assert ab.control1 != ba.control1
    assert ab.pos_etiqueta != ba.pos_etiqueta

    # Verificar con producto cruzado respecto al vector A->B que los controles están en lados opuestos
    na, nb = escena.nodos["A"], escena.nodos["B"]
    vx, vy = nb.x - na.x, nb.y - na.y
    cruz_ab = vx * (ab.control1[1] - na.y) - vy * (ab.control1[0] - na.x)
    cruz_ba = vx * (ba.control1[1] - na.y) - vy * (ba.control1[0] - na.x)
    assert cruz_ab * cruz_ba < 0.0, "Las curvas bidireccionales deben separarse hacia lados opuestos."

    # Prueba de detección bajo puntero y arrastre manual
    pos_ini = {q: (n.x, n.y) for q, n in escena.nodos.items()}
    assert encontrar_estado_en_punto(pos_ini, na.x + 3.0, na.y - 2.0, radio=escena.radio_estado) == "A"
    pos_nueva = reubicar_estado(pos_ini, "B", 680.0, 120.0)
    assert pos_nueva["A"] == pos_ini["A"]
    assert pos_nueva["B"] == (680.0, 120.0)
    escena_movida = construir_escena_automata(m254, posiciones=pos_nueva)
    assert (escena_movida.nodos["B"].x, escena_movida.nodos["B"].y) == (680.0, 120.0)


# =============================================================================
# 4. SIMULACIÓN GRÁFICA: SECUENCIA RESALTADA == RECORRIDO DEL SIMULADOR (3.2 y 3.3)
# =============================================================================

@pytest.mark.parametrize(
    "ruta_jff,cadenas",
    [
        (DIR_P4_EJ3 / "ej254_termina_en_1.jff", ["", "0", "1", "0101", "0100"]),
        (DIR_P4_EJ3 / "ej276_multiplo_3_a.jff", ["", "bbb", "aaa", "ababa", "aabba"]),
        (DIR_P3_CASOS / "ej191_subconjuntos.jff", ["", "01", "001", "1101", "000"]),
        (DIR_P3_CASOS / "ej192_subconjuntos.jff", ["", "a", "ab", "aba", "bbb"]),
        (DIR_P3_CASOS / "ej196_afnd_lambda.jff", ["", "0", "1", "01", "001", "10", "110"]),
        (DIR_P3_CASOS / "ej197_afnd_lambda.jff", ["", "0", "010", "111"]),
        (DIR_P3_CASOS / "ej199_afnd_lambda.jff", ["", "011", "101", "000"]),
        (DIR_P3_CASOS / "ej200_afnd_lambda.jff", ["", "01", "1011", "00"]),
    ],
)
def test_secuencia_estados_resaltados_coincide_con_simulador(ruta_jff: Path, cadenas: list[str]):
    """Verifica avance y retroceso símbolo por símbolo contra AutomataFinito.simular."""
    aut = cargar_automata(ruta_jff)
    for w in cadenas:
        res_sim = aut.simular(w)
        ctrl = crear_controlador_simulacion(aut, w)
        rec = ctrl.recorrido

        assert len(rec.pasos_visuales) == len(res_sim.pasos)
        assert rec.aceptada == res_sim.aceptada
        assert rec.estados_finales_alcanzados == res_sim.estados_finales_alcanzados

        # Recorrido hacia adelante paso a paso
        for i in range(len(res_sim.pasos)):
            pv = ctrl.paso_actual()
            ps = res_sim.pasos[i]

            assert pv.indice_paso == i
            assert pv.estados_activos == ps.estados_despues_de_lambda
            assert pv.estados_antes_lambda == ps.estados_antes_de_lambda
            assert pv.cadena_leida == w[:i]
            assert pv.cadena_restante == w[i:]

            if i < len(res_sim.pasos) - 1:
                assert pv.es_ultimo_paso is False
                assert pv.aceptada is None
            else:
                assert pv.es_ultimo_paso is True
                assert pv.aceptada == res_sim.aceptada

            # Toda arista resaltada debe existir realmente en δ del autómata
            for u, v in pv.aristas_activas:
                assert v in aut.destinos(u, pv.simbolo_actual)
            for u, v in pv.aristas_lambda_activas:
                assert v in aut.destinos(u, "")

            if ctrl.puede_avanzar():
                ctrl.avanzar()

        # Recorrido hacia atrás paso a paso verificando exactamente los mismos estados
        for i in range(len(res_sim.pasos) - 1, -1, -1):
            pv = ctrl.paso_actual()
            assert pv.indice_paso == i
            assert pv.estados_activos == res_sim.pasos[i].estados_despues_de_lambda
            assert pv.cadena_leida == w[:i]
            if ctrl.puede_retroceder():
                ctrl.retroceder()


def test_simulacion_grafica_resalta_conjunto_activos_en_afn_lambda_y_simbolo_invalido():
    """Comprueba resaltado simultáneo de múltiples estados activos en AFN-λ y símbolo fuera de Σ."""
    m196 = cargar_automata(DIR_P3_CASOS / "ej196_afnd_lambda.jff")
    rec = calcular_recorrido_visual(m196, "01")
    # Paso 0: A --λ--> B ⇒ conjunto activo inicial = {A, B}
    assert rec.pasos_visuales[0].estados_activos == ["A", "B"]
    assert ("A", "B") in rec.pasos_visuales[0].aristas_lambda_activas
    # Paso 1 ('0'): desde {A,B} con '0' va a {A,B}
    assert rec.pasos_visuales[1].estados_activos == ["A", "B"]
    assert ("A", "A") in rec.pasos_visuales[1].aristas_activas
    assert ("B", "B") in rec.pasos_visuales[1].aristas_activas
    # Paso 2 ('1'): B --1--> C (aceptación)
    assert rec.pasos_visuales[2].estados_activos == ["C"]
    assert ("B", "C") in rec.pasos_visuales[2].aristas_activas
    assert rec.pasos_visuales[2].aceptada is True

    # Símbolo fuera del alfabeto Σ = {0, 1}
    rec_inv = calcular_recorrido_visual(m196, "0x1")
    assert rec_inv.aceptada is False
    assert rec_inv.pasos_visuales[-1].estados_activos == []
    assert rec_inv.pasos_visuales[-1].aceptada is False


# =============================================================================
# 5. COINCIDENCIA DEL RESULTADO FINAL CON LAS PRÁCTICAS 2, 3 Y 4 (3.3)
# =============================================================================

def test_resultado_final_coincide_con_practicas_anteriores():
    """Contrasta la simulación gráfica contra los resultados exactos de las Prácticas 2, 3 y 4."""
    # Práctica 2: Autómata de aplicación Pac-Man ampliado
    pacman = cargar_automata(RAIZ / "automatas/aplicacion/ej5_pacman_ampliado.jff")
    for w in ["", "p", "pc", "pcr", "f", "pf"]:
        rec = calcular_recorrido_visual(pacman, w)
        assert rec.aceptada == pacman.acepta(w)

    # Práctica 3: Equivalencia entre original, sin λ, subconjuntos y mínimo (Ej. 196 y Ej. 199)
    for nombre in ("ej196_afnd_lambda.jff", "ej199_afnd_lambda.jff", "ej191_subconjuntos.jff"):
        orig = cargar_automata(DIR_P3_CASOS / nombre)
        sin_l = orig.eliminar_transiciones_lambda_detallado().automata_sin_lambda
        afd = orig.construccion_subconjuntos_detallada().afd
        afd_min = afd.minimizar_afd_detallado().afd_minimo
        for w in ["", "0", "1", "01", "10", "011", "001", "101"]:
            v_orig = calcular_recorrido_visual(orig, w).aceptada
            v_sin_l = calcular_recorrido_visual(sin_l, w).aceptada
            v_afd = calcular_recorrido_visual(afd, w).aceptada
            v_min = calcular_recorrido_visual(afd_min, w).aceptada
            assert v_orig == v_sin_l == v_afd == v_min == orig.acepta(w)

    # Práctica 4 (Ejercicio 2): ER -> AFN-λ vs AFD mínimo sobre casos de Ej. 273
    r_272b = er_a_automata_completo("(ab)*a", alfabeto=["a", "b"])
    for w, esperado in [("aba", True), ("ab", False), ("babb", False), ("abab", False)]:
        assert calcular_recorrido_visual(r_272b.afn_lambda, w).aceptada is esperado
        assert calcular_recorrido_visual(r_272b.afd_minimo, w).aceptada is esperado

    r_272c = er_a_automata_completo("(a + b)*abb", alfabeto=["a", "b"])
    for w, esperado in [("aba", False), ("ab", False), ("babb", True), ("abab", False)]:
        assert calcular_recorrido_visual(r_272c.afn_lambda, w).aceptada is esperado
        assert calcular_recorrido_visual(r_272c.afd_minimo, w).aceptada is esperado

    # Práctica 4 (Ejercicio 4): Validadores correo, teléfono, URL y fecha
    for clave, esp in ESPECIFICACIONES_VALIDADORES.items():
        val = obtener_validador(clave)
        for ej in esp.ejemplos_validos[:2]:
            rec_v = calcular_recorrido_visual(val.afd_minimo, ej)
            res_val = val.validar(ej)
            assert rec_v.aceptada is True
            assert rec_v.aceptada == res_val.aceptada_automata == res_val.aceptada_re_python
        for ej in esp.ejemplos_invalidos[:2]:
            rec_i = calcular_recorrido_visual(val.afd_minimo, ej)
            res_val = val.validar(ej)
            assert rec_i.aceptada is False
            assert rec_i.aceptada == res_val.aceptada_automata == res_val.aceptada_re_python


def test_renderizado_flet_canvas_y_exportacion_svg():
    """Verifica que el componente de lienzo Flet y el exportador SVG generan salida válida."""
    m196 = cargar_automata(DIR_P3_CASOS / "ej196_afnd_lambda.jff")
    ctrl = crear_controlador_simulacion(m196, "01")
    lienzo = LienzoAutomataFlet(titulo="Prueba")
    escena = lienzo.cargar_automata(m196, paso_visual=ctrl.paso_actual(), actualizar_ui=False)
    assert len(lienzo.canvas.shapes) > 10

    shapes_fin = construir_shapes_flet(escena, paso_visual=ctrl.ir_final(), estado_arrastrado="C")
    assert len(shapes_fin) > len(escena.nodos)

    svg = exportar_escena_svg(escena, paso_visual=ctrl.paso_actual(), titulo="Demo")
    raiz_xml = ET.fromstring(svg)
    assert raiz_xml.tag.endswith("svg")


def test_etiquetas_compactas_para_alfabetos_grandes_validadores():
    """Comprueba que los rangos grandes (a-z, 0-9) se compactan sin alterar alfabetos pequeños."""
    assert formatear_etiqueta_simbolos(["0", "1"]) == "0, 1"
    assert formatear_etiqueta_simbolos(["0", "1", "2"]) == "0, 1, 2"
    assert formatear_etiqueta_simbolos([chr(c) for c in range(ord("a"), ord("z") + 1)]) == "a-z"
    alfa_correo = [chr(c) for c in range(ord("a"), ord("z") + 1)] + [str(d) for d in range(10)] + ["_"]
    assert formatear_etiqueta_simbolos(alfa_correo) == "a-z, 0-9, _"

    # En todos los validadores de la Práctica 4 ninguna etiqueta debe desbordar el lienzo
    for clave in ESPECIFICACIONES_VALIDADORES:
        val = obtener_validador(clave)
        for aut in (val.afd, val.afd_minimo):
            esc = construir_escena_automata(aut, ancho=560, alto=420)
            for ar in esc.aristas:
                assert len(ar.etiqueta) <= 22, f"Etiqueta demasiado larga en {clave}: {ar.etiqueta!r}"


# =============================================================================
# 6. EJERCICIO 1 (ETAPAS PREVIAS A FORMA NORMAL): GRAMÁTICA PROPIA (.JFF)
# =============================================================================

def test_gramatica_propia_simplificacion_previa_a_forma_normal():
    """Verifica formato .jff, tipo GIC, etapas 1-3 (sin FNC) y equivalencia en 10 cadenas."""
    ruta_orig = DIR_GRAM_P5 / "gramatica_propia_original.jff"
    ruta_simp = DIR_GRAM_P5 / "gramatica_propia_simplificada.jff"
    assert ruta_orig.exists() and ruta_simp.exists()

    g0 = cargar_gramatica_jff(ruta_orig)
    g_simp_arch = cargar_gramatica_jff(ruta_simp)

    # 1. Comprobar que es GIC no regular (Test for Grammar Type)
    tipo = verificar_tipo_gic(g0)
    assert tipo.es_gic is True
    assert tipo.es_regular is False

    # 2. Comprobar que incluye λ, unitarias y símbolos inútiles
    assert any(p.derecha == "" for p in g0.producciones)
    assert any(len(p.derecha) == 1 and p.derecha in g0.variables for p in g0.producciones)

    # 3. Simplificación paso a paso (sin pasar a FNC)
    res = simplificar_gramatica(g0)
    assert res.etapa_lambda.anulables == ["B", "C"]
    assert res.etapa_lambda.genera_lambda_original is False
    assert not any(p.derecha == "" for p in res.etapa_lambda.gramatica_resultante.producciones)

    assert not any(
        len(p.derecha) == 1 and p.derecha in res.etapa_unitarias.gramatica_resultante.variables
        for p in res.etapa_unitarias.gramatica_resultante.producciones
    )

    assert res.etapa_inutiles.variables_no_generadoras_eliminadas == ["D"]
    assert res.etapa_inutiles.variables_inalcanzables_eliminadas == ["C", "U"]
    assert res.simplificada.variables == ["S", "A", "B"]
    assert res.simplificada.producciones == g_simp_arch.producciones

    # 4. Comprobar equivalencia sobre 5 cadenas aceptadas y 5 rechazadas
    assert len(CADENAS_PRUEBA_GRAMATICA_PROPIA["pertenecen"]) >= 5
    assert len(CADENAS_PRUEBA_GRAMATICA_PROPIA["no_pertenecen"]) >= 5
    for w in CADENAS_PRUEBA_GRAMATICA_PROPIA["pertenecen"]:
        r0 = analizar_fuerza_bruta(g0, w)
        rs = analizar_fuerza_bruta(res.simplificada, w)
        assert r0.aceptada is True and rs.aceptada is True
        assert r0.derivacion[0] == "S" and r0.derivacion[-1] == w
        assert rs.derivacion[0] == "S" and rs.derivacion[-1] == w
    for w in CADENAS_PRUEBA_GRAMATICA_PROPIA["no_pertenecen"]:
        assert analizar_fuerza_bruta(g0, w).aceptada is False
        assert analizar_fuerza_bruta(res.simplificada, w).aceptada is False
