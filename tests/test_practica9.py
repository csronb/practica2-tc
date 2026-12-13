"""Pruebas automatizadas de la Práctica 9 (Ejercicio 3.3 — MTU en JFLAP y Software Interactivo).

Verifica:
- Integridad de la MTU `.jff` (`mtu_universal_jflap71.jff`), las 3 máquinas `.jff`,
  la copia compatible de Copstein–Melo (`copstein_melo_jflap71.jff`) y el archivo
  `codificaciones_18_casos.txt`.
- Los 18 casos del Ejercicio 2 (3 máquinas × 6 entradas: 3 aceptadas + 3 rechazadas):
  * La decodificación reconstruye exactamente la máquina original M y la entrada w.
  * El resultado de la MTU `.jff` importada, el de la simulación directa (Práctica 8)
    y el resultado esperado coinciden en veredicto y cinta simulada.
  * La máquina reconstruida se dibuja correctamente sobre el motor visual de Práctica 5.
- Rechazo con posición exacta de codificaciones mal formadas (`ErrorCodificacionMTU`).
- Simulación paso a paso (atómica y por bloque `BuildingBlock`), retroceso y veredicto
  `INCONCLUSO` al alcanzar el límite de pasos (tanto en simulación directa como en MTU).
- Reproducción exacta de las diapositivas de la Unidad III: ejemplo CS 154 (`w = ab`),
  Hopcroft `0^n 1^n`, soporte nativo del movimiento `S = 111` en medio de una corrida,
  y cotejo multicinta de Copstein–Melo (diapositiva 225) con sus ajustes.
"""

from __future__ import annotations

import pytest

from lienzo_flet import LienzoAutomataFlet
from practica8_catalogo import crear_mt_no_detiene
from practica9_catalogo import (
    DIR_MT_P9,
    RUTA_CODIFICACIONES_18,
    RUTA_COPSTEIN_JFLAP71,
    RUTA_MTU_P9_DEFECTO,
    CasoEntradaP9,
    MaquinaCatalogoP9,
    construir_mt_copstein_ej2,
    construir_mt_copstein_ej2_corregida,
    construir_mt_ejemplo_cs154,
    construir_mt_hopcroft_0n1n,
    obtener_18_casos_practica9,
    obtener_catalogo_practica9,
)
from turing import (
    VEREDICTO_ACEPTADA,
    VEREDICTO_INCONCLUSO,
    VEREDICTO_RECHAZADA,
    MaquinaTuring,
    ReglaCinta,
    TransicionMT,
    cargar_mt_jff,
)
from utm import (
    ControladorSimulacionJFLAP,
    ErrorCodificacionMTU,
    MaquinaTuringJFLAP,
    cargar_mtu_practica9,
    codificar_esquema_copstein,
    codificar_esquema_p9,
    decodificar_esquema_p9,
    simular_y_comparar_p9,
)
from visualizacion import construir_escena_mt, exportar_escena_svg


MTU_OFICIAL = cargar_mtu_practica9(RUTA_MTU_P9_DEFECTO)
CATALOGO_P9 = obtener_catalogo_practica9()
CASOS_18 = obtener_18_casos_practica9()


# ---------------------------------------------------------------------------
# 1. Integridad de los archivos .jff y archivo de 18 codificaciones
# ---------------------------------------------------------------------------

def test_archivos_jff_y_codificaciones_existen() -> None:
    assert RUTA_MTU_P9_DEFECTO.exists()
    assert RUTA_COPSTEIN_JFLAP71.exists()
    assert RUTA_CODIFICACIONES_18.exists()
    assert MTU_OFICIAL.es_bloques is True
    assert MTU_OFICIAL.num_bloques == 10
    assert MTU_OFICIAL.total_estados_internos == 131
    assert MTU_OFICIAL.total_transiciones_internas == 299

    for mc in CATALOGO_P9:
        ruta = DIR_MT_P9 / mc.archivo_jff
        assert ruta.exists(), f"Falta archivo .jff: {ruta}"
        mt_jff = cargar_mt_jff(
            ruta,
            alfabeto_entrada=mc.maquina.alfabeto_entrada,
            alfabeto_cinta=mc.maquina.alfabeto_cinta,
        )
        assert set(mt_jff.estados) == set(mc.maquina.estados)
        assert mt_jff.inicial == mc.maquina.inicial
        assert set(mt_jff.aceptacion) == set(mc.maquina.aceptacion)
        assert len(mt_jff.transiciones) == len(mc.maquina.transiciones)

    lineas_cod = [
        ln.strip()
        for ln in RUTA_CODIFICACIONES_18.read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    ]
    assert len(lineas_cod) == 18
    assert lineas_cod == [cod for _, _, cod in CASOS_18]


# ---------------------------------------------------------------------------
# 2. Los 18 casos del Ejercicio 2: decodificación + MTU (.jff) + directa (P8)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("mc", "caso", "codigo"),
    CASOS_18,
    ids=[f"caso_{c.id_caso:02d}_{m.clave}_{c.entrada or 'lambda'}" for m, c, _ in CASOS_18],
)
def test_18_casos_decodificacion_mtu_y_directa_coinciden(
    mc: MaquinaCatalogoP9,
    caso: CasoEntradaP9,
    codigo: str,
) -> None:
    cod_info = codificar_esquema_p9(mc.maquina, caso.entrada)
    assert cod_info.codigo_completo == codigo

    # 2a. Decodificación con nombres originales reconstruye exactamente M y w
    dec_nom = decodificar_esquema_p9(
        codigo,
        mapa_estados_inv=cod_info.inverso_estados,
        mapa_simbolos_inv=cod_info.inverso_simbolos,
    )
    assert dec_nom.entrada == caso.entrada
    assert dec_nom.maquina.inicial == mc.maquina.inicial
    assert set(dec_nom.maquina.estados) == set(mc.maquina.estados)
    assert set(dec_nom.maquina.aceptacion) == set(mc.maquina.aceptacion)
    assert set(dec_nom.maquina.transiciones) == set(mc.maquina.transiciones)

    # 2b. Decodificación autónoma (sin leyenda externa) también produce máquina isomorfa
    dec_anon = decodificar_esquema_p9(codigo)
    assert len(dec_anon.maquina.estados) == len(mc.maquina.estados)
    assert len(dec_anon.maquina.transiciones) == len(mc.maquina.transiciones)
    assert len(dec_anon.maquina.aceptacion) == len(mc.maquina.aceptacion)

    # 2c. Simulación en MTU (.jff) vs simulación directa (Práctica 8) vs resultado esperado
    comp = simular_y_comparar_p9(
        codigo,
        mtu=MTU_OFICIAL,
        mapa_estados_inv=cod_info.inverso_estados,
        mapa_simbolos_inv=cod_info.inverso_simbolos,
        guardar_traza_mtu=False,
    )
    assert comp.coincide_veredicto is True
    assert comp.resultado_directo.veredicto == caso.veredicto_esperado
    assert comp.resultado_mtu.veredicto == caso.veredicto_esperado
    assert comp.resultado_mtu.veredicto_transductor == caso.salida_transductor_esperada
    if caso.cinta_final_esperada is not None:
        assert comp.resultado_directo.contenido_final_cinta == caso.cinta_final_esperada
        assert comp.cinta_simulada_extraida == caso.cinta_final_esperada
        assert comp.coincide_cinta is True

    # 2d. La máquina decodificada autónoma coincide en resultado con M directa
    res_anon = dec_anon.maquina.simular(dec_anon.entrada, limite_pasos=2000)
    assert res_anon.veredicto == caso.veredicto_esperado


def test_maquinas_decodificadas_se_dibujan_en_lienzo_p5() -> None:
    for mc in CATALOGO_P9:
        cod = codificar_esquema_p9(mc.maquina, mc.casos[0].entrada)
        dec = decodificar_esquema_p9(
            cod.codigo_completo,
            mapa_estados_inv=cod.inverso_estados,
            mapa_simbolos_inv=cod.inverso_simbolos,
        )
        escena = construir_escena_mt(dec.maquina)
        assert len(escena.nodos) == len(mc.maquina.estados)
        svg = exportar_escena_svg(escena)
        assert "<svg" in svg and "</svg>" in svg
        lienzo = LienzoAutomataFlet(titulo=mc.titulo, ancho=740, alto=370)
        esc_flet = lienzo.cargar_mt(dec.maquina, titulo=mc.titulo, actualizar_ui=False)
        assert len(esc_flet.nodos) == len(mc.maquina.estados)
        assert len(lienzo.canvas.shapes) > 0


# ---------------------------------------------------------------------------
# 3. Rechazo de codificaciones mal formadas indicando dónde está el error
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("cadena_invalida", "pos_esperada", "fragmento_msg"),
    [
        ("", 0, "vacía"),
        ("11011XD101101011011F1", 5, "carácter inválido 'X'"),
        ("1101112D101010101F1", 6, "carácter inválido '2'"),
        ("110111F1", 0, "falta la marca 'D'"),
        ("11D101101011011", 15, "falta la marca 'F'"),
        ("11D101101011011F1F11", 17, "duplicada"),
        ("11F1D101101011011", 2, "antes de la primera regla 'D'"),
        ("11D101101011011F1D101010101", 17, "después de la sección de finales"),
        ("11DDF1", 2, "está vacía"),
        ("11D101101011F1", 2, "4 campo(s)"),
        ("11D1011010110101F1", 2, "6 campo(s)"),
        ("11D100101011011F1", 2, "6 campo(s)"),
        ("110011D101101011011F1", 3, "campo vacío"),
        ("11D10110101101111F1", 13, "código de movimiento inválido"),
        ("11D101101011011D1011011011011F1", 15, "no determinista duplicada"),
        ("11D101101011011F10", 18, "campo vacío"),
    ],
)
def test_rechazo_codificaciones_mal_formadas(
    cadena_invalida: str,
    pos_esperada: int,
    fragmento_msg: str,
) -> None:
    with pytest.raises(ErrorCodificacionMTU) as exc_info:
        decodificar_esquema_p9(cadena_invalida)
    err = exc_info.value
    assert err.posicion == pos_esperada
    assert fragmento_msg.lower() in str(err).lower()
    assert str(pos_esperada) in str(err)


# ---------------------------------------------------------------------------
# 4. Controlador paso a paso (atómico y por bloque) y veredicto INCONCLUSO
# ---------------------------------------------------------------------------

def test_controlador_paso_a_paso_y_por_bloques_cs154_ab() -> None:
    m_ab = construir_mt_ejemplo_cs154()
    cod_ab = codificar_esquema_p9(m_ab, "ab")
    assert cod_ab.codigo_completo == "110111D1011010111011D1011101011101D10101101011F11"
    assert len(cod_ab.codigo_completo) == 49

    ctrl = ControladorSimulacionJFLAP(MTU_OFICIAL, cod_ab.codigo_completo, limite_pasos=20000)
    p0 = ctrl.instantanea()
    assert p0.numero_paso == 0
    assert p0.bloque_actual == "init"

    # Avanzar 1 paso atómico y retroceder
    p1 = ctrl.avanzar(1)
    assert p1.numero_paso == 1
    p_back = ctrl.retroceder()
    assert p_back.numero_paso == 0

    # Avanzar bloque por bloque (Step by BuildingBlock): diapositiva 222 = 28 bloques hasta accept
    bloques_vistos = [p0.bloque_actual]
    for _ in range(35):
        if ctrl.terminado:
            break
        p = ctrl.avanzar_bloque()
        bloques_vistos.append(p.bloque_actual)
    assert ctrl.terminado is True
    assert ctrl.bloques_actuales == 28
    assert ctrl.paso_actual == 4658
    assert ctrl.veredicto == VEREDICTO_ACEPTADA
    assert ctrl.veredicto_transductor == "A"
    assert bloques_vistos[-1] == "accept"


def test_limite_pasos_y_veredicto_inconcluso_en_mtu() -> None:
    mt_inf = crear_mt_no_detiene()
    cod_inf = codificar_esquema_p9(mt_inf, "01")
    comp = simular_y_comparar_p9(
        cod_inf.codigo_completo,
        mtu=MTU_OFICIAL,
        limite_pasos_mt=25,
        limite_pasos_mtu=5000,
        mapa_estados_inv=cod_inf.inverso_estados,
        mapa_simbolos_inv=cod_inf.inverso_simbolos,
        guardar_traza_mtu=False,
    )
    assert comp.resultado_directo.veredicto == VEREDICTO_INCONCLUSO
    assert comp.resultado_mtu.veredicto == VEREDICTO_INCONCLUSO
    assert comp.resultado_mtu.detenida is False
    assert comp.resultado_mtu.aceptada is None
    assert comp.coincide_veredicto is True


# ---------------------------------------------------------------------------
# 5. Verificaciones de la Unidad III: Hopcroft 0^n1^n, S=111 y Copstein-Melo
# ---------------------------------------------------------------------------

def test_hopcroft_0n1n_diapositivas_223_224() -> None:
    m_hop = construir_mt_hopcroft_0n1n()
    for w, esp_ver, esp_ar in (("0011", VEREDICTO_ACEPTADA, "A"), ("00111", VEREDICTO_RECHAZADA, "R")):
        cod = codificar_esquema_p9(m_hop, w)
        comp = simular_y_comparar_p9(
            cod.codigo_completo,
            mtu=MTU_OFICIAL,
            mapa_estados_inv=cod.inverso_estados,
            mapa_simbolos_inv=cod.inverso_simbolos,
            guardar_traza_mtu=False,
        )
        assert comp.coincide_veredicto is True
        assert comp.resultado_mtu.veredicto == esp_ver
        assert comp.resultado_mtu.veredicto_transductor == esp_ar


def test_movimiento_s_en_medio_de_ejecucion() -> None:
    """Verifica que S=111 mantiene la cabeza en la misma celda permitiendo releer lo recién escrito."""
    mt_s = MaquinaTuring(
        estados=["q0", "q1", "q2"],
        alfabeto_entrada=["a", "b"],
        alfabeto_cinta=["B", "a", "b"],
        inicial="q0",
        aceptacion=["q2"],
        transiciones=[
            TransicionMT("q0", "q1", (ReglaCinta("a", "b", "S"),)),
            TransicionMT("q1", "q2", (ReglaCinta("b", "b", "R"),)),
        ],
        simbolo_blanco="B",
        permitir_movimiento_s=True,
    )
    for w, esp in (("a", VEREDICTO_ACEPTADA), ("b", VEREDICTO_RECHAZADA)):
        cod = codificar_esquema_p9(mt_s, w)
        comp = simular_y_comparar_p9(
            cod.codigo_completo,
            mtu=MTU_OFICIAL,
            mapa_estados_inv=cod.inverso_estados,
            mapa_simbolos_inv=cod.inverso_simbolos,
            guardar_traza_mtu=False,
        )
        assert comp.coincide_veredicto is True
        assert comp.resultado_mtu.veredicto == esp


def test_copstein_melo_4_cintas_diapositiva_225_y_ajuste() -> None:
    """Reproduce las coincidencias/discrepancias de Copstein–Melo (diap. 225) y valida el ajuste."""
    cop_u = MaquinaTuringJFLAP.cargar_jff(RUTA_COPSTEIN_JFLAP71)
    assert cop_u.num_cintas == 4
    m_orig = construir_mt_copstein_ej2()

    # Resultados documentados en la diapositiva 225 (pasos y estado final exactos)
    esperados_copstein = [
        ("0001", VEREDICTO_ACEPTADA, VEREDICTO_ACEPTADA, 525, "F5"),
        ("1", VEREDICTO_RECHAZADA, VEREDICTO_RECHAZADA, 160, "C6"),
        ("0101", VEREDICTO_ACEPTADA, VEREDICTO_RECHAZADA, 419, "C6"),  # Discrepancia 1
        ("0000", VEREDICTO_RECHAZADA, VEREDICTO_ACEPTADA, 477, "F5"),  # Discrepancia 2
    ]
    for w, esp_ord, esp_cop, pasos_cop, est_cop in esperados_copstein:
        r_ord = m_orig.simular(w)
        r_cop = cop_u.simular(codificar_esquema_copstein(m_orig, w), limite_pasos=5000)
        assert r_ord.veredicto == esp_ord
        assert r_cop.veredicto == esp_cop
        assert r_cop.pasos_ejecutados == pasos_cop
        assert r_cop.estado_final == est_cop

    # Con la máquina ajustada (verifica blanco tras '1') ejecutada en nuestra MTU con F y B explícitos,
    # los cuatro casos coinciden exactamente con el lenguaje L = 0^+ 1.
    m_corr = construir_mt_copstein_ej2_corregida()
    esperados_0mas1 = (
        ("0001", VEREDICTO_ACEPTADA),
        ("1", VEREDICTO_RECHAZADA),
        ("0101", VEREDICTO_RECHAZADA),
        ("0000", VEREDICTO_RECHAZADA),
    )
    for w, esp in esperados_0mas1:
        cod = codificar_esquema_p9(m_corr, w)
        comp = simular_y_comparar_p9(
            cod.codigo_completo,
            mtu=MTU_OFICIAL,
            mapa_estados_inv=cod.inverso_estados,
            mapa_simbolos_inv=cod.inverso_simbolos,
            guardar_traza_mtu=False,
        )
        assert comp.coincide_veredicto is True
        assert comp.resultado_directo.veredicto == esp
        assert comp.resultado_mtu.veredicto == esp
