"""Módulo `turing_ui.py`: Interfaz interactiva en Flet para la Práctica 8 (Máquinas de Turing y MTU).

Reutiliza directamente el lienzo interactivo de la Práctica 5 (`LienzoAutomataFlet`) y mantiene
toda la lógica formal, validación, simulación, verificación por lotes y Máquina de Turing
Universal estrictamente separada en `src/turing.py` y `src/practica8_catalogo.py`.
"""

from __future__ import annotations

from pathlib import Path
import flet as ft

try:
    from lienzo_flet import LienzoAutomataFlet
    from practica8_catalogo import (
        DIR_MT_P8,
        CasoCatalogoMT,
        crear_mt_no_detiene,
        obtener_caso_practica8_por_clave,
        obtener_catalogo_practica8,
    )
    from turing import (
        LIMITE_PASOS_DEFECTO,
        SIMBOLO_BLANCO_DEFECTO,
        VEREDICTO_ACEPTADA,
        VEREDICTO_EN_PROGRESO,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        ControladorSimulacionMT,
        ErrorValidacionMT,
        MaquinaTuring,
        MaquinaTuringUniversal,
        PasoSimulacionMT,
        VistaCinta,
        cargar_mt_jff,
        codificar_mt,
        formatear_transiciones_mt_texto,
        generar_reporte_lote_texto,
        guardar_mt_jff,
        parsear_transiciones_mt_texto,
    )
    from visualizacion import paso_mt_a_estado_visual
except ImportError:  # pragma: no cover
    from src.lienzo_flet import LienzoAutomataFlet
    from src.practica8_catalogo import (
        DIR_MT_P8,
        CasoCatalogoMT,
        crear_mt_no_detiene,
        obtener_caso_practica8_por_clave,
        obtener_catalogo_practica8,
    )
    from src.turing import (
        LIMITE_PASOS_DEFECTO,
        SIMBOLO_BLANCO_DEFECTO,
        VEREDICTO_ACEPTADA,
        VEREDICTO_EN_PROGRESO,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        ControladorSimulacionMT,
        ErrorValidacionMT,
        MaquinaTuring,
        MaquinaTuringUniversal,
        PasoSimulacionMT,
        VistaCinta,
        cargar_mt_jff,
        codificar_mt,
        formatear_transiciones_mt_texto,
        generar_reporte_lote_texto,
        guardar_mt_jff,
        parsear_transiciones_mt_texto,
    )
    from src.visualizacion import paso_mt_a_estado_visual


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_EXPORT = RAIZ_PROYECTO / "salidas"
CLAVE_NO_DETIENE = "demo_no_detiene"


def _resolver_ruta(ruta: str) -> Path:
    p = Path(ruta)
    if p.is_absolute() or p.exists():
        return p
    en_raiz = RAIZ_PROYECTO / p
    return en_raiz if en_raiz.exists() else p


def _parsear_lista_tokens(texto: str) -> list[str]:
    return [tok.strip() for tok in texto.split(",") if tok.strip()]


def _normalizar_entrada_usuario(texto: str) -> str:
    t = texto.strip()
    if t in ("λ", "ε", "lambda", "epsilon", "LAMBDA", "EPSILON", '""', "''"):
        return ""
    return t


def _parsear_lote_cadenas(texto: str) -> list[str]:
    cadenas: list[str] = []
    for linea in texto.splitlines():
        tok = linea.strip()
        if not tok:
            continue
        cadenas.append(_normalizar_entrada_usuario(tok))
    if not cadenas:
        cadenas.append("")
    return cadenas


def _renderizar_cinta_widget(vista: VistaCinta, simbolo_blanco: str) -> ft.Container:
    """Construye una tira visual de celdas de cinta con índices (incluidos negativos) y cabeza resaltada."""
    celdas_ctrl: list[ft.Control] = []
    for pos, sym in vista.celdas:
        es_cab = pos == vista.cabeza
        es_blanco = sym == simbolo_blanco
        celdas_ctrl.append(
            ft.Container(
                width=42,
                padding=ft.Padding.symmetric(horizontal=4, vertical=4),
                border=ft.Border.all(2.2 if es_cab else 1.0, "#d97706" if es_cab else "#94a3b8"),
                border_radius=ft.BorderRadius.all(6),
                bgcolor="#fef3c7" if es_cab else ("#f8fafc" if es_blanco else "#eff6ff"),
                content=ft.Column(
                    spacing=1,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.Text(
                            f"{pos}",
                            size=9,
                            color="#92400e" if es_cab else "#64748b",
                            weight=ft.FontWeight.BOLD if es_cab else ft.FontWeight.NORMAL,
                        ),
                        ft.Text(
                            sym,
                            size=15,
                            weight=ft.FontWeight.BOLD,
                            color="#b45309" if es_cab else ("#64748b" if es_blanco else "#0f172a"),
                            font_family="Consolas",
                        ),
                        ft.Text(
                            "▲" if es_cab else " ",
                            size=10,
                            weight=ft.FontWeight.BOLD,
                            color="#d97706",
                        ),
                    ],
                ),
            )
        )

    etiqueta_cinta = (
        f"Cinta {vista.indice_cinta} | Cabeza en pos. {vista.cabeza} | "
        f"Rango visitado: [{vista.min_indice} .. {vista.max_indice}] | "
        f"Contenido: {vista.contenido_limpio or (simbolo_blanco + ' (vacía)')}"
    )
    return ft.Container(
        bgcolor="#ffffff",
        border=ft.Border.all(1.0, "#cbd5e1"),
        border_radius=ft.BorderRadius.all(8),
        padding=8,
        content=ft.Column(
            spacing=4,
            controls=[
                ft.Text(etiqueta_cinta, size=11, weight=ft.FontWeight.BOLD, color="#1e293b"),
                ft.Row(controls=celdas_ctrl, spacing=3, scroll=ft.ScrollMode.AUTO),
            ],
        ),
    )


def _color_veredicto(veredicto: str) -> tuple[str, str]:
    if veredicto == VEREDICTO_ACEPTADA:
        return ("#166534", "#dcfce7")
    if veredicto == VEREDICTO_RECHAZADA:
        return ("#991b1b", "#fee2e2")
    if veredicto == VEREDICTO_INCONCLUSO:
        return ("#92400e", "#fef3c7")
    return ("#1e40af", "#dbeafe")


def construir_seccion_practica8(
    page: ft.Page,
    ancho_lienzo: float = 760.0,
    alto_lienzo: float = 390.0,
    modo_compacto: bool = False,
) -> ft.Container:
    """Construye la sección interactiva completa de la Práctica 8 (Ej. 2.1–2.3 + Puntaje adicional MTU)."""
    catalogo = obtener_catalogo_practica8()
    caso_ini = catalogo[0]  # Ej. 393
    utm_engine = MaquinaTuringUniversal()

    estado: dict[str, object] = {
        "mt": caso_ini.maquina,
        "ctrl": None,
        "caso": caso_ini,
        "ultimo_cod_utm": None,
    }

    # --- 2.1 Definición, catálogo e importación .jff ---
    opciones_cat = [ft.dropdown.Option(c.clave, c.titulo) for c in catalogo] + [
        ft.dropdown.Option(CLAVE_NO_DETIENE, "Demo — Máquina que nunca se detiene (INCONCLUSO)")
    ]
    dd_catalogo_mt = ft.Dropdown(
        label="Máquinas del Ejercicio 1 (Lista 7: 393–408) y Demo",
        width=410 if not modo_compacto else 310,
        value=caso_ini.clave,
        options=opciones_cat,
    )
    tf_ruta_jff_mt = ft.TextField(
        label="Archivo .jff (importar / exportar)",
        value=f"automatas/practica8/{caso_ini.archivo_jff}",
        width=360 if not modo_compacto else 280,
    )
    tf_estados_mt = ft.TextField(label="Estados Q (comas)", width=250)
    tf_sigma_mt = ft.TextField(label="Alfabeto entrada Σ (comas)", width=175)
    tf_gamma_mt = ft.TextField(label="Alfabeto cinta Γ (comas)", width=185)
    tf_blanco_mt = ft.TextField(label="Blanco B", value=SIMBOLO_BLANCO_DEFECTO, width=95)
    tf_inicial_mt = ft.TextField(label="Inicial q0", width=105)
    tf_finales_mt = ft.TextField(label="Aceptación F (comas)", width=165)
    tf_transiciones_mt = ft.TextField(
        label="Transiciones δ (formato: estado_actual, símbolo > estado_sig, escribe, L|R)",
        multiline=True,
        min_lines=5,
        max_lines=10,
        width=560 if not modo_compacto else 310,
        text_style=ft.TextStyle(font_family="Consolas", size=12),
    )
    txt_estado_def_mt = ft.Text(size=12, weight=ft.FontWeight.BOLD, color="#1e3a8a", selectable=True)

    # --- 2.2 Simulación gráfica sobre lienzo P5 + Cintas + IDs ---
    lienzo_mt = LienzoAutomataFlet(
        titulo=f"Diagrama MT — {caso_ini.titulo}",
        ancho=ancho_lienzo,
        alto=alto_lienzo,
    )
    tf_cadena_mt = ft.TextField(
        label="Cadena de entrada w (use λ o vacío para cadena vacía)",
        value="0110",
        width=280,
    )
    tf_limite_mt = ft.TextField(
        label="Límite de pasos",
        value=str(LIMITE_PASOS_DEFECTO),
        width=135,
    )
    badge_veredicto = ft.Container(
        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        border_radius=ft.BorderRadius.all(6),
        bgcolor="#dbeafe",
        content=ft.Text("EN PROGRESO", size=12, weight=ft.FontWeight.BOLD, color="#1e40af"),
    )
    txt_paso_info_mt = ft.Text(size=12, weight=ft.FontWeight.W_600, color="#0f172a", selectable=True)
    col_cintas_mt = ft.Column(spacing=6)
    tf_ids_mt = ft.TextField(
        label="Sucesión de Descripciones Instantáneas (X₁···Xᵢ₋₁ q Xᵢ···Xₙ)",
        multiline=True,
        read_only=True,
        min_lines=6,
        max_lines=11,
        width=460 if not modo_compacto else 310,
        text_style=ft.TextStyle(font_family="Consolas", size=11),
    )

    # --- 2.3 Verificación por lotes y reporte ---
    tf_lote_mt = ft.TextField(
        label="Cadenas para verificación por lotes (una por línea; use λ para cadena vacía)",
        multiline=True,
        min_lines=4,
        max_lines=7,
        width=280,
        text_style=ft.TextStyle(font_family="Consolas", size=12),
    )
    tf_reporte_lote_mt = ft.TextField(
        label="Reporte por lotes (resultado, pasos y contenido final de la cinta)",
        multiline=True,
        read_only=True,
        min_lines=5,
        max_lines=10,
        width=680 if not modo_compacto else 310,
        text_style=ft.TextStyle(font_family="Consolas", size=11),
    )

    # --- Puntaje adicional: Máquina de Turing Universal (MTU) ---
    tf_codigo_utm = ft.TextField(
        label="Codificación binaria ⟨M, w⟩ ∈ {0, 1}* (Hopcroft–Motwani–Ullman §9.2)",
        multiline=True,
        min_lines=2,
        max_lines=4,
        width=740 if not modo_compacto else 310,
        text_style=ft.TextStyle(font_family="Consolas", size=11),
    )
    txt_leyenda_utm = ft.Text(size=11, color="#334155", selectable=True, font_family="Consolas")
    txt_resumen_utm = ft.Text(size=12, weight=ft.FontWeight.BOLD, color="#1e3a8a", selectable=True)
    tf_traza_utm = ft.TextField(
        label="Traza de la Máquina de Turing Universal (3 cintas: C1 simulada | C2 ⟨M⟩ | C3 estado 0^i)",
        multiline=True,
        read_only=True,
        min_lines=5,
        max_lines=9,
        width=960 if not modo_compacto else 310,
        text_style=ft.TextStyle(font_family="Consolas", size=11),
    )

    def _leer_limite() -> int:
        try:
            v = int((tf_limite_mt.value or "").strip())
            return max(1, v)
        except ValueError:
            return LIMITE_PASOS_DEFECTO

    def _sincronizar_campos_desde_mt(mt: MaquinaTuring) -> None:
        tf_estados_mt.value = ", ".join(mt.estados)
        tf_sigma_mt.value = ", ".join(mt.alfabeto_entrada)
        tf_gamma_mt.value = ", ".join(mt.alfabeto_cinta)
        tf_blanco_mt.value = mt.simbolo_blanco
        tf_inicial_mt.value = mt.inicial
        tf_finales_mt.value = ", ".join(mt.aceptacion)
        tf_transiciones_mt.value = formatear_transiciones_mt_texto(mt)
        tf_transiciones_mt.read_only = mt.num_cintas > 1

    def _renderizar_paso(paso: PasoSimulacionMT, actualizar_ui: bool = True) -> None:
        mt: MaquinaTuring = estado["mt"]  # type: ignore[assignment]
        ctrl: ControladorSimulacionMT = estado["ctrl"]  # type: ignore[assignment]

        fg, bg = _color_veredicto(paso.veredicto_paso)
        badge_veredicto.bgcolor = bg
        badge_veredicto.content = ft.Text(
            paso.veredicto_paso, size=12, weight=ft.FontWeight.BOLD, color=fg
        )

        txt_paso_info_mt.value = (
            f"Paso {paso.numero_paso} (límite {ctrl.limite_pasos}) | Estado actual: {paso.estado} | "
            f"Operación: {paso.operacion_texto}"
        )
        col_cintas_mt.controls = [
            _renderizar_cinta_widget(vc, mt.simbolo_blanco) for vc in paso.cintas
        ]
        lineas_ids = [
            f"[{p.numero_paso:>3}] {p.descripcion_instantanea}"
            for p in ctrl.historial[-250:]
        ]
        tf_ids_mt.value = "\n⊢ ".join(lineas_ids)

        pv = paso_mt_a_estado_visual(mt, paso, total_pasos=ctrl.paso_actual)
        lienzo_mt.actualizar_paso_visual(pv, actualizar_ui=False)

        if actualizar_ui:
            page.update()

    def _iniciar_simulacion(ir_al_final: bool = False, actualizar_ui: bool = True) -> None:
        mt: MaquinaTuring = estado["mt"]  # type: ignore[assignment]
        cad = _normalizar_entrada_usuario(tf_cadena_mt.value or "")
        ctrl = ControladorSimulacionMT(mt, cad, limite_pasos=_leer_limite())
        estado["ctrl"] = ctrl
        paso = ctrl.ejecutar_de_corrido() if ir_al_final else ctrl.instantanea()
        _renderizar_paso(paso, actualizar_ui=actualizar_ui)

    def _evaluar_lote(actualizar_ui: bool = True) -> None:
        mt: MaquinaTuring = estado["mt"]  # type: ignore[assignment]
        cadenas = _parsear_lote_cadenas(tf_lote_mt.value or "")
        rep = mt.evaluar_lote(cadenas, limite_pasos=_leer_limite())
        tf_reporte_lote_mt.value = generar_reporte_lote_texto(rep)
        if actualizar_ui:
            page.update()

    def _cargar_mt_activa(
        mt: MaquinaTuring,
        titulo: str,
        cadena_defecto: str,
        lote_defecto: list[str],
        limite_sugerido: int = LIMITE_PASOS_DEFECTO,
        actualizar_ui: bool = True,
    ) -> None:
        estado["mt"] = mt
        _sincronizar_campos_desde_mt(mt)
        tf_cadena_mt.value = "λ" if cadena_defecto == "" else cadena_defecto
        tf_limite_mt.value = str(limite_sugerido)
        tf_lote_mt.value = "\n".join("λ" if c == "" else c for c in lote_defecto)
        lienzo_mt.cargar_mt(mt, titulo=titulo, actualizar_ui=False)
        _iniciar_simulacion(ir_al_final=False, actualizar_ui=False)
        _evaluar_lote(actualizar_ui=False)
        if mt.num_cintas == 1:
            _codificar_mt_actual_a_utm(actualizar_ui=False)
        else:
            tf_codigo_utm.value = ""
            txt_leyenda_utm.value = (
                "Nota: la MTU simula máquinas de una cinta (ejercicios 393–406 o definidas manualmente)."
            )
            txt_resumen_utm.value = ""
            tf_traza_utm.value = ""
        if actualizar_ui:
            page.update()

    def on_seleccionar_catalogo(e: ft.ControlEvent | None = None) -> None:
        clave = dd_catalogo_mt.value or caso_ini.clave
        if clave == CLAVE_NO_DETIENE:
            mt_inf = crear_mt_no_detiene()
            estado["caso"] = None
            tf_ruta_jff_mt.value = "salidas/demo_no_detiene.jff"
            txt_estado_def_mt.value = (
                "Cargada máquina no terminante: oscila indefinidamente entre q0 y q1 → "
                "al alcanzar el límite de pasos el veredicto debe ser INCONCLUSO."
            )
            txt_estado_def_mt.color = "#92400e"
            _cargar_mt_activa(
                mt_inf,
                titulo=mt_inf.nombre,
                cadena_defecto="01",
                lote_defecto=["", "0", "01", "110"],
                limite_sugerido=40,
                actualizar_ui=(e is not None),
            )
            return

        caso = obtener_caso_practica8_por_clave(clave)
        estado["caso"] = caso
        ruta_jff = DIR_MT_P8 / caso.archivo_jff
        tf_ruta_jff_mt.value = f"automatas/practica8/{caso.archivo_jff}"
        mt = (
            cargar_mt_jff(
                ruta_jff,
                alfabeto_entrada=caso.maquina.alfabeto_entrada,
                alfabeto_cinta=caso.maquina.alfabeto_cinta,
            )
            if ruta_jff.exists()
            else caso.maquina
        )
        mt.nombre = caso.titulo

        if caso.categoria == "lenguaje":
            lote = list(caso.cadenas_aceptadas) + list(caso.cadenas_rechazadas)
            cad_ini = caso.cadena_id_aceptada
            lim = LIMITE_PASOS_DEFECTO
        elif caso.categoria == "funcion":
            lote = [ent for ent, _ in caso.casos_funcion] + list(caso.cadenas_rechazadas)
            cad_ini = caso.cadena_id_aceptada
            lim = LIMITE_PASOS_DEFECTO
        else:
            lote = [""]
            cad_ini = ""
            lim = caso.pasos_generacion

        txt_estado_def_mt.value = (
            f"{caso.titulo} | {caso.clasificacion_lenguaje} | "
            f"{'Se detiene siempre' if caso.se_detiene_siempre else 'No se detiene (enumerador)'}"
        )
        txt_estado_def_mt.color = "#1e3a8a"
        _cargar_mt_activa(
            mt,
            titulo=caso.titulo,
            cadena_defecto=cad_ini,
            lote_defecto=lote,
            limite_sugerido=lim,
            actualizar_ui=(e is not None),
        )

    def on_definir_manual(e: ft.ControlEvent) -> None:
        try:
            estados = _parsear_lista_tokens(tf_estados_mt.value or "")
            sigma = _parsear_lista_tokens(tf_sigma_mt.value or "")
            gamma = _parsear_lista_tokens(tf_gamma_mt.value or "")
            blanco = (tf_blanco_mt.value or "").strip()
            inicial = (tf_inicial_mt.value or "").strip()
            finales = _parsear_lista_tokens(tf_finales_mt.value or "")
            trans = parsear_transiciones_mt_texto(
                tf_transiciones_mt.value or "",
                simbolo_blanco=blanco,
                permitir_movimiento_s=False,
            )
            mt = MaquinaTuring(
                estados=estados,
                alfabeto_entrada=sigma,
                alfabeto_cinta=gamma,
                inicial=inicial,
                aceptacion=finales,
                transiciones=trans,
                simbolo_blanco=blanco,
                num_cintas=1,
                nombre="MT definida manualmente",
                permitir_movimiento_s=False,
            )
            estado["mt"] = mt
            lienzo_mt.cargar_mt(mt, titulo="MT definida manualmente (L/R validada)", actualizar_ui=False)
            _iniciar_simulacion(ir_al_final=False, actualizar_ui=False)
            _evaluar_lote(actualizar_ui=False)
            _codificar_mt_actual_a_utm(actualizar_ui=False)
            txt_estado_def_mt.value = (
                f"MT válida: |Q|={len(mt.estados)}, |δ|={len(mt.transiciones)}, B='{mt.simbolo_blanco}', "
                "determinista y con movimientos estrictos L/R."
            )
            txt_estado_def_mt.color = "#166534"
        except (ErrorValidacionMT, ValueError) as ex:
            txt_estado_def_mt.value = f"Error de validación: {ex}"
            txt_estado_def_mt.color = "#b91c1c"
        page.update()

    def on_importar_jff(e: ft.ControlEvent) -> None:
        ruta = _resolver_ruta((tf_ruta_jff_mt.value or "").strip())
        try:
            blanco = (tf_blanco_mt.value or SIMBOLO_BLANCO_DEFECTO).strip() or SIMBOLO_BLANCO_DEFECTO
            mt = cargar_mt_jff(ruta, simbolo_blanco=blanco)
            estado["mt"] = mt
            _sincronizar_campos_desde_mt(mt)
            lienzo_mt.cargar_mt(mt, titulo=f"Importada desde {ruta.name} ({mt.tipo})", actualizar_ui=False)
            _iniciar_simulacion(ir_al_final=False, actualizar_ui=False)
            _evaluar_lote(actualizar_ui=False)
            if mt.num_cintas == 1:
                _codificar_mt_actual_a_utm(actualizar_ui=False)
            txt_estado_def_mt.value = (
                f"Importada '{ruta.name}' ({mt.tipo}): |Q|={len(mt.estados)}, |δ|={len(mt.transiciones)}."
            )
            txt_estado_def_mt.color = "#166534"
        except Exception as ex:
            txt_estado_def_mt.value = f"Error al importar '{ruta}': {ex}"
            txt_estado_def_mt.color = "#b91c1c"
        page.update()

    def on_exportar_jff(e: ft.ControlEvent) -> None:
        try:
            mt: MaquinaTuring = estado["mt"]  # type: ignore[assignment]
            DIR_EXPORT.mkdir(parents=True, exist_ok=True)
            nombre_f = Path((tf_ruta_jff_mt.value or "mt_exportada.jff").strip()).name
            if not nombre_f.endswith(".jff"):
                nombre_f += ".jff"
            destino = guardar_mt_jff(mt, DIR_EXPORT / nombre_f)
            txt_estado_def_mt.value = f"Exportada en formato JFLAP 7.1: {destino.relative_to(RAIZ_PROYECTO)}"
            txt_estado_def_mt.color = "#166534"
        except Exception as ex:
            txt_estado_def_mt.value = f"Error al exportar .jff: {ex}"
            txt_estado_def_mt.color = "#b91c1c"
        page.update()

    def on_convertir_sin_s(e: ft.ControlEvent) -> None:
        try:
            mt: MaquinaTuring = estado["mt"]  # type: ignore[assignment]
            mt_lr = mt.eliminar_movimientos_s()
            estado["mt"] = mt_lr
            _sincronizar_campos_desde_mt(mt_lr)
            lienzo_mt.cargar_mt(mt_lr, titulo=mt_lr.nombre or "MT equivalente solo L/R", actualizar_ui=False)
            _iniciar_simulacion(ir_al_final=False, actualizar_ui=False)
            _evaluar_lote(actualizar_ui=False)
            txt_estado_def_mt.value = (
                f"Movimientos S eliminados: |Q|={len(mt_lr.estados)}, |δ|={len(mt_lr.transiciones)} (solo L y R)."
            )
            txt_estado_def_mt.color = "#166534"
        except Exception as ex:
            txt_estado_def_mt.value = f"No se pudo eliminar S: {ex}"
            txt_estado_def_mt.color = "#b91c1c"
        page.update()

    def on_nav(accion: str) -> None:
        ctrl: ControladorSimulacionMT | None = estado["ctrl"]  # type: ignore[assignment]
        if ctrl is None or accion == "reiniciar":
            _iniciar_simulacion(ir_al_final=False, actualizar_ui=True)
            return
        if accion == "atras":
            paso = ctrl.retroceder()
        elif accion == "adelante":
            paso = ctrl.avanzar(1)
        elif accion == "corrido":
            paso = ctrl.ejecutar_de_corrido()
        else:
            paso = ctrl.instantanea()
        _renderizar_paso(paso, actualizar_ui=True)

    # --- Handlers Puntaje adicional (MTU) ---
    def _codificar_mt_actual_a_utm(actualizar_ui: bool = True) -> None:
        mt: MaquinaTuring = estado["mt"]  # type: ignore[assignment]
        cad = _normalizar_entrada_usuario(tf_cadena_mt.value or "")
        try:
            cod = codificar_mt(mt, cad)
            estado["ultimo_cod_utm"] = cod
            tf_codigo_utm.value = cod.codigo_completo
            txt_leyenda_utm.value = cod.leyenda_texto
            txt_resumen_utm.value = (
                f"Codificada ⟨M, w⟩ en {len(cod.codigo_completo)} bits "
                f"(|⟨M⟩|={len(cod.codigo_maquina)}, |w|={len(cod.codigo_entrada)}). "
                "Pulsa 'Simular en MTU (3 cintas)' para ejecutar."
            )
            txt_resumen_utm.color = "#1e3a8a"
        except Exception as ex:
            txt_resumen_utm.value = f"Error al codificar MT para MTU: {ex}"
            txt_resumen_utm.color = "#b91c1c"
        if actualizar_ui:
            page.update()

    def on_simular_utm(e: ft.ControlEvent) -> None:
        try:
            codigo = (tf_codigo_utm.value or "").strip()
            cod_prev = estado.get("ultimo_cod_utm")
            inv_est = cod_prev.inverso_estados if (cod_prev and cod_prev.codigo_completo == codigo) else None
            inv_sym = cod_prev.inverso_simbolos if (cod_prev and cod_prev.codigo_completo == codigo) else None
            lim = _leer_limite()
            res_utm = utm_engine.simular_codificada(
                codigo,
                limite_pasos=lim,
                mapa_estados_inv=inv_est,
                mapa_simbolos_inv=inv_sym,
            )
            res_dir = res_utm.maquina_decodificada.simular(
                res_utm.entrada_decodificada, limite_pasos=lim, guardar_traza=False
            )
            coincide = (
                res_utm.veredicto == res_dir.veredicto
                and res_utm.cinta_final == res_dir.contenido_final_cinta
            )
            txt_resumen_utm.value = (
                f"MTU (3 cintas): {res_utm.veredicto} | Directa M(w): {res_dir.veredicto} | "
                f"Congruencia: {'EXACTA ✓' if coincide else 'DISCREPANCIA ✗'} | "
                f"Pasos M={res_utm.pasos_simulados} | Micro-pasos MTU={res_utm.pasos_utm_totales} | "
                f"Cinta final='{res_utm.cinta_final or 'B (vacía)'}'"
            )
            txt_resumen_utm.color = "#166534" if coincide else "#b91c1c"
            lineas_utm = [
                f"[M:{p.paso_simulado:>3} | UTM:{p.pasos_utm_acumulados:>6}] "
                f"C3={p.cinta3_estado_binario} ({p.estado_simulado}) | "
                f"C1={p.cinta1_simbolos} | C2_tr={p.cinta2_transicion_activa} | {p.operacion}"
                for p in res_utm.traza_utm[:120]
            ]
            tf_traza_utm.value = "\n".join(lineas_utm)
        except Exception as ex:
            txt_resumen_utm.value = f"Error en MTU / codificación ⟨M, w⟩: {ex}"
            txt_resumen_utm.color = "#b91c1c"
            tf_traza_utm.value = ""
        page.update()

    dd_catalogo_mt.on_select = on_seleccionar_catalogo
    dd_catalogo_mt.on_change = on_seleccionar_catalogo

    # Inicializar con Ej. 393
    on_seleccionar_catalogo(e=None)

    panel_derecho_ids = ft.Container(
        width=475 if not modo_compacto else 325,
        bgcolor="#f8fafc",
        border=ft.Border.all(1.0, "#cbd5e1"),
        border_radius=ft.BorderRadius.all(10),
        padding=10,
        content=ft.Column(
            spacing=8,
            controls=[
                ft.Text(
                    "Descripciones Instantáneas y Traza de Ejecución",
                    size=13,
                    weight=ft.FontWeight.BOLD,
                    color="#0f172a",
                ),
                tf_ids_mt,
            ],
        ),
    )

    zona_visual = (
        ft.Column(
            spacing=10,
            controls=[ft.Row([lienzo_mt.control], scroll=ft.ScrollMode.AUTO), panel_derecho_ids],
        )
        if modo_compacto
        else ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
            scroll=ft.ScrollMode.AUTO,
            controls=[lienzo_mt.control, panel_derecho_ids],
        )
    )

    return ft.Container(
        bgcolor="#ffffff",
        border=ft.Border.all(2.0, "#0f766e"),
        border_radius=ft.BorderRadius.all(12),
        padding=14,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    "Práctica 8 — Simulador de Máquinas de Turing (1 Cinta, Multicinta y MTU Universal)",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color="#0f172a",
                ),
                ft.Text(
                    "2.1 Definición formal M = (Q, Σ, Γ, δ, q₀, B, F) e importación de archivos .jff del Ejercicio 1",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#0f766e",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        dd_catalogo_mt,
                        ft.OutlinedButton("Cargar máquina", on_click=on_seleccionar_catalogo),
                        tf_ruta_jff_mt,
                        ft.ElevatedButton("Importar .jff", on_click=on_importar_jff),
                        ft.OutlinedButton("Exportar .jff", on_click=on_exportar_jff),
                    ],
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        tf_estados_mt,
                        tf_sigma_mt,
                        tf_gamma_mt,
                        tf_blanco_mt,
                        tf_inicial_mt,
                        tf_finales_mt,
                    ],
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    controls=[
                        tf_transiciones_mt,
                        ft.Column(
                            spacing=6,
                            controls=[
                                ft.ElevatedButton(
                                    "Definir y Validar MT (L/R)",
                                    on_click=on_definir_manual,
                                ),
                                ft.OutlinedButton(
                                    "Eliminar movimiento S (solo L/R)",
                                    on_click=on_convertir_sin_s,
                                ),
                                ft.Text(
                                    "Formato: estado, lee > destino, escribe, L|R\nEjemplo: q0, a > q1, X, R",
                                    size=11,
                                    color="#475569",
                                ),
                            ],
                        ),
                    ],
                ),
                txt_estado_def_mt,
                ft.Divider(),
                ft.Text(
                    "2.2 Simulación gráfica paso a paso sobre lienzo P5 (cinta bilateral y límite de pasos)",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#0f766e",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        tf_cadena_mt,
                        tf_limite_mt,
                        ft.ElevatedButton("Reiniciar / Cargar", on_click=lambda e: on_nav("reiniciar")),
                        ft.OutlinedButton("◀ Paso anterior", on_click=lambda e: on_nav("atras")),
                        ft.ElevatedButton("Paso siguiente ▶", on_click=lambda e: on_nav("adelante")),
                        ft.ElevatedButton("▶▶ Ejecutar de corrido", on_click=lambda e: on_nav("corrido")),
                        badge_veredicto,
                    ],
                ),
                txt_paso_info_mt,
                col_cintas_mt,
                zona_visual,
                ft.Divider(),
                ft.Text(
                    "2.3 Verificación de múltiples cadenas y generación de reporte",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#0f766e",
                ),
                ft.Row(
                    wrap=True,
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.START,
                    controls=[
                        ft.Column(
                            spacing=6,
                            controls=[
                                tf_lote_mt,
                                ft.ElevatedButton(
                                    "Evaluar lote y generar reporte",
                                    on_click=lambda e: _evaluar_lote(actualizar_ui=True),
                                ),
                            ],
                        ),
                        tf_reporte_lote_mt,
                    ],
                ),
                ft.Divider(),
                ft.Text(
                    "Puntaje adicional — Máquina de Turing Universal (MTU de 3 cintas sobre codificación binaria ⟨M, w⟩)",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#7c2d12",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        ft.ElevatedButton(
                            "Codificar MT actual + w a ⟨M, w⟩",
                            on_click=lambda e: _codificar_mt_actual_a_utm(actualizar_ui=True),
                        ),
                        ft.ElevatedButton(
                            "Simular en MTU (3 cintas) y comparar con M directa",
                            on_click=on_simular_utm,
                        ),
                    ],
                ),
                tf_codigo_utm,
                txt_leyenda_utm,
                txt_resumen_utm,
                tf_traza_utm,
            ],
        ),
    )
