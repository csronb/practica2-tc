"""Pruebas automatizadas de la Práctica 8 (Ejercicio 2.4 + Puntaje Adicional MTU).

Cubre:
- Las 16 Máquinas de Turing del Ejercicio 1 (Lista 7: 393–406 de 1 cinta y 407–408 multicinta)
  cargadas directamente desde sus archivos `.jff` con las mismas cadenas probadas en JFLAP.
- Eliminación del movimiento S a máquinas equivalentes solo con L y R.
- Expansión bilateral de la cinta (crecimiento hacia la izquierda con índices negativos y hacia
  la derecha más allá de la entrada).
- Validación formal de definiciones y transiciones (`estado, lee > destino, escribe, L|R`,
  símbolos en Γ, B ∉ Σ, B ∈ Γ, determinismo).
- Simulación paso a paso (avanzar, retroceder, ejecutar de corrido), descripciones instantáneas
  en forma X1···X_{i-1} q X_i···Xn y verificación por lotes con reporte.
- Máquinas que nunca se detienen: veredicto obligatorio `INCONCLUSO` (no `RECHAZADA`).
- Reutilización del lienzo de la Práctica 5 (`visualizacion.py` + `lienzo_flet.py`).
- Puntaje adicional: codificación binaria ⟨M, w⟩, decodificación, manejo de errores y
  simulación exacta con la Máquina de Turing Universal de 3 cintas.
"""

from __future__ import annotations

import pytest

from lienzo_flet import LienzoAutomataFlet
from practica8_catalogo import (
    DIR_MT_P8,
    CasoCatalogoMT,
    crear_mt_no_detiene,
    obtener_caso_practica8_por_clave,
    obtener_catalogo_practica8,
)
from turing import (
    VEREDICTO_ACEPTADA,
    VEREDICTO_INCONCLUSO,
    VEREDICTO_RECHAZADA,
    ControladorSimulacionMT,
    ErrorValidacionMT,
    MaquinaTuring,
    MaquinaTuringUniversal,
    ReglaCinta,
    TransicionMT,
    cargar_mt_jff,
    codificar_mt,
    decodificar_mt,
    formatear_transiciones_mt_texto,
    generar_reporte_lote_texto,
    guardar_mt_jff,
    parsear_transiciones_mt_texto,
)
from visualizacion import (
    construir_escena_mt,
    exportar_escena_svg,
    paso_mt_a_estado_visual,
    reubicar_estado,
)


CATALOGO_P8 = obtener_catalogo_practica8()
CASOS_LENGUAJE = [c for c in CATALOGO_P8 if c.categoria == "lenguaje"]
CASOS_FUNCION = [c for c in CATALOGO_P8 if c.categoria == "funcion"]
CASOS_GENERADORA = [c for c in CATALOGO_P8 if c.categoria == "generadora"]


# ---------------------------------------------------------------------------
# 1. Integridad e importación .jff de las 16 máquinas del Ejercicio 1
# ---------------------------------------------------------------------------

def test_catalogo_tiene_16_maquinas_lista7() -> None:
    assert len(CATALOGO_P8) == 16
    numeros = [c.numero for c in CATALOGO_P8]
    assert numeros == list(range(393, 409))
    una_cinta = [c for c in CATALOGO_P8 if c.num_cintas == 1]
    multicinta = [c for c in CATALOGO_P8 if c.num_cintas > 1]
    assert len(una_cinta) == 14
    assert len(multicinta) == 2


@pytest.mark.parametrize("caso", CATALOGO_P8, ids=[c.clave for c in CATALOGO_P8])
def test_jff_existe_e_importa_correctamente(caso: CasoCatalogoMT) -> None:
    ruta = DIR_MT_P8 / caso.archivo_jff
    assert ruta.exists(), f"Falta el archivo JFLAP {ruta}"
    mt = cargar_mt_jff(
        ruta,
        alfabeto_entrada=caso.maquina.alfabeto_entrada,
        alfabeto_cinta=caso.maquina.alfabeto_cinta,
    )
    assert mt.num_cintas == caso.num_cintas
    assert set(mt.estados) == set(caso.maquina.estados)
    assert mt.inicial == caso.maquina.inicial
    assert set(mt.aceptacion) == set(caso.maquina.aceptacion)
    assert len(mt.transiciones) == len(caso.maquina.transiciones)


@pytest.mark.parametrize("caso", CASOS_LENGUAJE, ids=[c.clave for c in CASOS_LENGUAJE])
def test_maquinas_lenguaje_coinciden_con_jflap(caso: CasoCatalogoMT) -> None:
    mt = cargar_mt_jff(
        DIR_MT_P8 / caso.archivo_jff,
        alfabeto_entrada=caso.maquina.alfabeto_entrada,
        alfabeto_cinta=caso.maquina.alfabeto_cinta,
    )
    assert len(caso.cadenas_aceptadas) >= 5
    assert len(caso.cadenas_rechazadas) >= 5
    for w in caso.cadenas_aceptadas:
        res = mt.simular(w, limite_pasos=5000)
        assert res.veredicto == VEREDICTO_ACEPTADA, f"{caso.clave} debió aceptar {w!r}"
        assert res.aceptada is True
        assert res.detenida is True
    for w in caso.cadenas_rechazadas:
        res = mt.simular(w, limite_pasos=5000)
        assert res.veredicto == VEREDICTO_RECHAZADA, f"{caso.clave} debió rechazar {w!r}"
        assert res.aceptada is False
        assert res.detenida is True


@pytest.mark.parametrize("caso", CASOS_FUNCION, ids=[c.clave for c in CASOS_FUNCION])
def test_maquinas_funcion_coinciden_con_jflap(caso: CasoCatalogoMT) -> None:
    mt = cargar_mt_jff(
        DIR_MT_P8 / caso.archivo_jff,
        alfabeto_entrada=caso.maquina.alfabeto_entrada,
        alfabeto_cinta=caso.maquina.alfabeto_cinta,
    )
    assert len(caso.casos_funcion) >= 5
    for entrada, salida_esperada in caso.casos_funcion:
        res = mt.simular(entrada, limite_pasos=5000)
        assert res.veredicto == VEREDICTO_ACEPTADA, f"{caso.clave} no aceptó entrada válida {entrada!r}"
        cinta_res = res.cintas_finales[-1].contenido_limpio if mt.num_cintas == 3 else res.contenido_final_cinta
        assert cinta_res == salida_esperada, (
            f"{caso.clave}({entrada!r}): se obtuvo {cinta_res!r}, esperado {salida_esperada!r}"
        )
    for mal in caso.cadenas_rechazadas:
        res = mt.simular(mal, limite_pasos=5000)
        assert res.veredicto == VEREDICTO_RECHAZADA, f"{caso.clave} debió rechazar entrada mal formada {mal!r}"


@pytest.mark.parametrize("caso", CASOS_GENERADORA, ids=[c.clave for c in CASOS_GENERADORA])
def test_maquinas_generadoras_producen_primeras_cinco_y_no_detienen(caso: CasoCatalogoMT) -> None:
    mt = cargar_mt_jff(
        DIR_MT_P8 / caso.archivo_jff,
        alfabeto_entrada=caso.maquina.alfabeto_entrada,
        alfabeto_cinta=caso.maquina.alfabeto_cinta,
    )
    res = mt.simular("", limite_pasos=caso.pasos_generacion)
    assert res.veredicto == VEREDICTO_INCONCLUSO
    assert res.aceptada is None
    assert res.detenida is False
    tokens = res.contenido_final_cinta.split("#")[1:-1]
    assert len(tokens) >= 5
    for idx, esperada in enumerate(caso.primeras_generadas):
        assert tokens[idx] == esperada


def test_eliminacion_movimiento_s_conserva_semantica() -> None:
    claves_con_s = ("ej396", "ej397", "ej398", "ej399", "ej400", "ej401", "ej405")
    for clave in claves_con_s:
        caso = obtener_caso_practica8_por_clave(clave)
        mt_lr = caso.maquina.eliminar_movimientos_s()
        assert not mt_lr.usa_movimiento_s
        for ent, esp in caso.casos_funcion:
            r_lr = mt_lr.simular(ent, limite_pasos=5000)
            assert r_lr.veredicto == VEREDICTO_ACEPTADA
            assert r_lr.contenido_final_cinta == esp


def test_exportar_y_reimportar_jff_temporal(tmp_path) -> None:
    caso = obtener_caso_practica8_por_clave("ej395")
    destino = tmp_path / "copia_ej395.jff"
    guardar_mt_jff(caso.maquina, destino)
    cargada = cargar_mt_jff(
        destino,
        alfabeto_entrada=caso.maquina.alfabeto_entrada,
        alfabeto_cinta=caso.maquina.alfabeto_cinta,
    )
    assert cargada.simular("aabbcc").veredicto == VEREDICTO_ACEPTADA
    assert cargada.simular("aabbc").veredicto == VEREDICTO_RECHAZADA


# ---------------------------------------------------------------------------
# 2. Ampliación de la cinta por ambos lados (izquierda y derecha)
# ---------------------------------------------------------------------------

def test_expansion_bilateral_cinta_izquierda_y_derecha() -> None:
    # Máquina que escribe 'L' en posiciones -1 y -2, luego viaja a la derecha y escribe 'R' tras la entrada
    texto_tr = """
    q0, a > q1, a, L
    q1, B > q2, L, L
    q2, B > q3, L, R
    q3, L > q3, L, R
    q3, a > q3, a, R
    q3, B > q4, R, R
    q4, B > qf, R, R
    """
    mt = MaquinaTuring(
        estados=["q0", "q1", "q2", "q3", "q4", "qf"],
        alfabeto_entrada=["a"],
        alfabeto_cinta=["a", "L", "R", "B"],
        inicial="q0",
        aceptacion=["qf"],
        transiciones=parsear_transiciones_mt_texto(texto_tr, simbolo_blanco="B"),
        simbolo_blanco="B",
    )
    res = mt.simular("a", limite_pasos=100)
    assert res.veredicto == VEREDICTO_ACEPTADA
    assert res.expandio_izquierda is True
    assert res.expandio_derecha is True
    assert res.min_cabeza <= -2
    assert res.max_cabeza >= 2
    assert res.contenido_final_cinta == "LLaRR"

    # También comprobar expansión hacia la izquierda en Ej. 396 ("0" -> "100") y Ej. 399 ("11111" -> "101")
    r396 = obtener_caso_practica8_por_clave("ej396").maquina.simular("0")
    assert r396.expandio_izquierda is True
    assert r396.contenido_final_cinta == "100"

    r399 = obtener_caso_practica8_por_clave("ej399").maquina.simular("11111")
    assert r399.expandio_izquierda is True
    assert r399.expandio_derecha is True
    assert r399.contenido_final_cinta == "101"


# ---------------------------------------------------------------------------
# 3. Validación formal de transiciones y tupla (Ejercicio 2.1)
# ---------------------------------------------------------------------------

def test_parseo_y_formateo_sintaxis_practica8() -> None:
    caso = obtener_caso_practica8_por_clave("ej393")
    texto = formatear_transiciones_mt_texto(caso.maquina)
    assert "q0, 0 > q1, X, R" in texto
    trans_parseadas = parsear_transiciones_mt_texto(texto, simbolo_blanco="B")
    assert len(trans_parseadas) == len(caso.maquina.transiciones)


def test_validacion_rechaza_blanco_en_alfabeto_entrada() -> None:
    with pytest.raises(ErrorValidacionMT, match="blanco"):
        MaquinaTuring(
            estados=["q0", "qf"],
            alfabeto_entrada=["0", "B"],
            alfabeto_cinta=["0", "B"],
            inicial="q0",
            aceptacion=["qf"],
            transiciones=[],
            simbolo_blanco="B",
        )


def test_validacion_rechaza_simbolo_fuera_de_gamma() -> None:
    with pytest.raises(ErrorValidacionMT, match="alfabeto de cinta"):
        MaquinaTuring(
            estados=["q0", "qf"],
            alfabeto_entrada=["a"],
            alfabeto_cinta=["a", "B"],
            inicial="q0",
            aceptacion=["qf"],
            transiciones=[TransicionMT("q0", "qf", (ReglaCinta("a", "Z", "R"),))],
            simbolo_blanco="B",
        )


def test_validacion_rechaza_transicion_duplicada() -> None:
    with pytest.raises(ErrorValidacionMT, match="duplicada"):
        MaquinaTuring(
            estados=["q0", "q1", "qf"],
            alfabeto_entrada=["a"],
            alfabeto_cinta=["a", "X", "B"],
            inicial="q0",
            aceptacion=["qf"],
            transiciones=[
                TransicionMT("q0", "q1", (ReglaCinta("a", "X", "R"),)),
                TransicionMT("q0", "qf", (ReglaCinta("a", "a", "L"),)),
            ],
            simbolo_blanco="B",
        )


def test_validacion_rechaza_direccion_invalida_en_captura_manual() -> None:
    with pytest.raises(ErrorValidacionMT):
        parsear_transiciones_mt_texto("q0, a > q1, X, S", simbolo_blanco="B", permitir_movimiento_s=False)
    with pytest.raises(ErrorValidacionMT):
        parsear_transiciones_mt_texto("q0, a > q1, X, U", simbolo_blanco="B", permitir_movimiento_s=False)
    with pytest.raises(ErrorValidacionMT):
        parsear_transiciones_mt_texto("q0, a -> q1, X, R", simbolo_blanco="B")


# ---------------------------------------------------------------------------
# 4. Máquina que nunca se detiene -> INCONCLUSO (no RECHAZADA)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("limite", [10, 50, 200])
def test_maquina_no_detiene_reporta_inconcluso(limite: int) -> None:
    mt_inf = crear_mt_no_detiene()
    res = mt_inf.simular("01", limite_pasos=limite)
    assert res.veredicto == VEREDICTO_INCONCLUSO
    assert res.veredicto != VEREDICTO_RECHAZADA
    assert res.aceptada is None
    assert res.detenida is False
    assert res.pasos_ejecutados == limite


# ---------------------------------------------------------------------------
# 5. Controlador paso a paso, IDs, reporte por lotes y lienzo Práctica 5
# ---------------------------------------------------------------------------

def test_controlador_avanzar_retroceder_y_descripciones_instantaneas() -> None:
    mt = obtener_caso_practica8_por_clave("ej393").maquina
    ctrl = ControladorSimulacionMT(mt, "01", limite_pasos=200)
    p0 = ctrl.instantanea()
    assert p0.numero_paso == 0
    assert p0.descripcion_instantanea == "q0 01"

    p1 = ctrl.avanzar(1)
    assert p1.numero_paso == 1
    assert p1.estado == "q1"
    assert p1.descripcion_instantanea == "X q1 1"
    assert p1.simbolo_escrito == "X"
    assert p1.movimiento == "R"

    p2 = ctrl.avanzar(1)
    assert p2.numero_paso == 2
    assert p2.estado == "q3"

    # Retroceder restaura exactamente el paso 1 y su ID
    p1_back = ctrl.retroceder()
    assert p1_back.numero_paso == 1
    assert p1_back.estado == "q1"
    assert p1_back.descripcion_instantanea == "X q1 1"

    # Ejecutar de corrido llega a ACEPTADA
    p_fin = ctrl.ejecutar_de_corrido()
    assert p_fin.veredicto_paso == VEREDICTO_ACEPTADA
    assert ctrl.veredicto == VEREDICTO_ACEPTADA
    assert len(ctrl.descripciones_instantaneas) == p_fin.numero_paso + 1


def test_reporte_lote_mezclado_incluye_inconcluso() -> None:
    mt393 = obtener_caso_practica8_por_clave("ej393").maquina
    rep = mt393.evaluar_lote(["", "0110", "011", "101"], limite_pasos=500)
    assert rep.total == 4
    assert rep.aceptadas == 2
    assert rep.rechazadas == 2
    assert rep.inconclusas == 0
    texto = generar_reporte_lote_texto(rep)
    assert "ACEPTADA" in texto and "RECHAZADA" in texto

    mt_inf = crear_mt_no_detiene()
    rep_inf = mt_inf.evaluar_lote(["0", "1"], limite_pasos=25)
    assert rep_inf.inconclusas == 2
    assert "INCONCLUSO" in generar_reporte_lote_texto(rep_inf)


def test_reutilizacion_lienzo_practica5_para_mt() -> None:
    mt = obtener_caso_practica8_por_clave("ej393").maquina
    escena = construir_escena_mt(mt)
    assert set(escena.nodos.keys()) == set(mt.estados)
    assert len(escena.aristas) > 0
    assert escena.flecha_inicial is not None

    ctrl = ControladorSimulacionMT(mt, "01")
    paso = ctrl.avanzar(1)
    pv = paso_mt_a_estado_visual(mt, paso)
    assert pv.estados_activos == ["q1"]
    assert ("q0", "q1") in pv.aristas_activas

    svg = exportar_escena_svg(escena, paso_visual=pv)
    assert "<svg" in svg and "q0" in svg and "0 ; X, R" in svg

    pos_reubicadas = reubicar_estado({k: (v.x, v.y) for k, v in escena.nodos.items()}, "q0", 200.0, 200.0)
    assert pos_reubicadas["q0"] == (200.0, 200.0)

    lienzo = LienzoAutomataFlet(titulo="Test MT")
    esc_flet = lienzo.cargar_mt(mt, paso_visual=pv, actualizar_ui=False)
    assert len(esc_flet.nodos) == len(mt.estados)
    assert len(lienzo.canvas.shapes) > 0


# ---------------------------------------------------------------------------
# 6. Puntaje adicional: Máquina de Turing Universal (codificación + 3 cintas)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("clave", "cadena"),
    [
        ("ej393", "0110"),
        ("ej393", "011"),
        ("ej395", "aabbcc"),
        ("ej395", "aabbc"),
        ("ej396", "1101"),
        ("ej400", "abb"),
        ("ej406", "()((()))"),
        ("ej406", "(()"),
    ],
)
def test_utm_coincide_con_ejecucion_directa(clave: str, cadena: str) -> None:
    mt = obtener_caso_practica8_por_clave(clave).maquina
    utm = MaquinaTuringUniversal()
    cod, res_utm = utm.simular_maquina(mt, cadena, limite_pasos=3000)

    # La codificación es estrictamente binaria {0, 1}*
    assert set(cod.codigo_completo).issubset({"0", "1"})
    assert "111" in cod.codigo_maquina
    assert "1111" in cod.codigo_completo

    res_dir = mt.simular(cadena, limite_pasos=3000)
    assert res_utm.veredicto == res_dir.veredicto
    assert res_utm.pasos_simulados == res_dir.pasos_ejecutados
    assert res_utm.cinta_final == res_dir.contenido_final_cinta
    assert res_utm.pasos_utm_totales >= res_utm.pasos_simulados
    assert len(res_utm.traza_utm) >= 1


def test_utm_detecta_no_detencion_y_errores_de_codificacion() -> None:
    utm = MaquinaTuringUniversal()
    mt_inf = crear_mt_no_detiene()
    _, res_inf = utm.simular_maquina(mt_inf, "01", limite_pasos=30)
    assert res_inf.veredicto == VEREDICTO_INCONCLUSO
    assert res_inf.aceptada is None

    # Codificaciones mal formadas deben lanzar ErrorValidacionMT
    with pytest.raises(ErrorValidacionMT):
        decodificar_mt("")
    with pytest.raises(ErrorValidacionMT):
        decodificar_mt("01201110")
    with pytest.raises(ErrorValidacionMT):
        decodificar_mt("0101010")  # sin separador 111
    with pytest.raises(ErrorValidacionMT):
        decodificar_mt("0101010100001110")  # dirección 0000 inválida
