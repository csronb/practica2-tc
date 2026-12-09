"""Módulo `equivalencia_ui.py`: Interfaz interactiva en Flet para la Práctica 7 (Equivalencia GIC ↔ ADP).

Reutiliza directamente:
- El lienzo interactivo arrastrable de la Práctica 5 (`LienzoAutomataFlet`).
- El simulador de autómatas de pila y controlador paso a paso de la Práctica 6 (`AutomataPila`,
  `ControladorSimulacionPila`, `paso_pda_a_estado_visual`).

Mantiene toda la lógica de conversión, análisis sintáctico, normalización y comparación estrictamente
separada en `src/equivalencia_gic_pda.py`, `src/pda.py` y `src/gramaticas.py`.
"""

from __future__ import annotations

from pathlib import Path
import flet as ft

try:
    from equivalencia_gic_pda import (
        COMPARACION_COINCIDE,
        COMPARACION_DISCREPANCIA,
        VEREDICTO_ACEPTADA,
        VEREDICTO_INCONCLUSO,
        ResultadoConversionGICaPDA,
        ResultadoConversionPDAaGIC,
        comparar_modelos_cadena,
        comparar_modelos_lote,
        convertir_gic_a_pda,
        convertir_pda_a_gic,
        formatear_cadena_mostrar,
        formatear_gramatica_texto,
        generar_reporte_equivalencia_texto,
        normalizar_pda_para_jflap,
        parsear_gramatica_texto,
    )
    from gramaticas import GramaticaIC, cargar_gramatica_jff, guardar_gramatica_jff
    from lienzo_flet import LienzoAutomataFlet
    from pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        SIMBOLO_LAMBDA,
        AutomataPila,
        ControladorSimulacionPila,
        cargar_pda,
        guardar_pda,
    )
    from practica7_catalogo import (
        CasoCatalogoPractica7,
        obtener_caso_practica7_por_clave,
        obtener_catalogo_practica7,
    )
    from visualizacion import paso_pda_a_estado_visual
except ImportError:  # pragma: no cover
    from src.equivalencia_gic_pda import (
        COMPARACION_COINCIDE,
        COMPARACION_DISCREPANCIA,
        VEREDICTO_ACEPTADA,
        VEREDICTO_INCONCLUSO,
        ResultadoConversionGICaPDA,
        ResultadoConversionPDAaGIC,
        comparar_modelos_cadena,
        comparar_modelos_lote,
        convertir_gic_a_pda,
        convertir_pda_a_gic,
        formatear_cadena_mostrar,
        formatear_gramatica_texto,
        generar_reporte_equivalencia_texto,
        normalizar_pda_para_jflap,
        parsear_gramatica_texto,
    )
    from src.gramaticas import GramaticaIC, cargar_gramatica_jff, guardar_gramatica_jff
    from src.lienzo_flet import LienzoAutomataFlet
    from src.pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        SIMBOLO_LAMBDA,
        AutomataPila,
        ControladorSimulacionPila,
        cargar_pda,
        guardar_pda,
    )
    from src.practica7_catalogo import (
        CasoCatalogoPractica7,
        obtener_caso_practica7_por_clave,
        obtener_catalogo_practica7,
    )
    from src.visualizacion import paso_pda_a_estado_visual


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_EXPORT = RAIZ_PROYECTO / "salidas"


def _resolver_ruta(ruta: str) -> Path:
    p = Path(ruta)
    if p.is_absolute() or p.exists():
        return p
    en_raiz = RAIZ_PROYECTO / p
    return en_raiz if en_raiz.exists() else p


def _parsear_lista_cadenas(texto: str) -> list[str]:
    """Convierte texto con cadenas (por línea o separadas por coma) aceptando λ/ε como vacía."""
    cadenas: list[str] = []
    for linea in texto.splitlines():
        for parte in linea.split(","):
            tok = parte.strip()
            if tok == "":
                continue
            if tok in ("λ", "ε", "lambda", "epsilon", "LAMBDA", "EPSILON", '""', "''"):
                cadenas.append("")
            else:
                cadenas.append(tok)
    if not cadenas:
        cadenas.append("")
    return cadenas


def _badge_color_paso(numero: int, color_hex: str, texto_etiqueta: str) -> ft.Container:
    return ft.Container(
        padding=ft.Padding.symmetric(horizontal=8, vertical=4),
        bgcolor=color_hex,
        border_radius=ft.BorderRadius.all(6),
        content=ft.Text(
            f"#{numero} · {texto_etiqueta}",
            size=11,
            weight=ft.FontWeight.BOLD,
            color="#ffffff",
        ),
    )


def construir_seccion_practica7(
    page: ft.Page,
    ancho_lienzo: float = 760.0,
    alto_lienzo: float = 380.0,
    modo_compacto: bool = False,
) -> ft.Container:
    """Construye la sección interactiva completa de la Práctica 7 (Ejercicios 2.1, 2.2 y Extra ADP→GIC)."""
    catalogo = obtener_catalogo_practica7()
    caso_inicial = catalogo[0]  # Ejemplo de clase: a^n b^n

    estado: dict[str, object] = {
        "caso": caso_inicial,
        "gramatica": caso_inicial.gramatica,
        "pda": caso_inicial.pda_principal,
        "ctrl": None,
        "ultima_conv_gic_pda": None,
        "ultima_conv_pda_gic": None,
    }

    # =========================================================================
    # 2.1 DEFINICIÓN DE GIC, CONVERSIÓN GIC → ADP Y CONVERSIÓN INVERSA ADP → GIC
    # =========================================================================
    dd_casos_p7 = ft.Dropdown(
        label="Caso Práctica 7 (Ejemplo de clase, Lista 6: 368–369, 377–380 y Extra)",
        width=420 if not modo_compacto else 310,
        value=caso_inicial.clave,
        options=[ft.dropdown.Option(c.clave, c.titulo) for c in catalogo],
    )
    dd_modo_conv = ft.Dropdown(
        label="Modo GIC → ADP",
        width=230,
        value="estandar",
        options=[
            ft.dropdown.Option("estandar", "Estándar 4 bloques (JFLAP)"),
            ft.dropdown.Option("un_estado", "Un estado (pila vacía, Z0=S)"),
            ft.dropdown.Option("greibach", "Directo FNG (Greibach)"),
        ],
    )
    dd_criterio_p7 = ft.Dropdown(
        label="Criterio del ADP",
        width=185,
        value=CRITERIO_PILA_VACIA,
        options=[
            ft.dropdown.Option(CRITERIO_PILA_VACIA, "Por pila vacía"),
            ft.dropdown.Option(CRITERIO_ESTADO_FINAL, "Por estado final"),
        ],
    )
    tf_inicial_gic = ft.TextField(label="Símbolo inicial", value="S", width=115)
    tf_gramatica_p7 = ft.TextField(
        label="Gramática GIC (una variable en el lado izquierdo: 'S -> aSb | λ' o BNF '<S> ::= ...')",
        value=caso_inicial.texto_fuente_gramatica,
        multiline=True,
        min_lines=4,
        max_lines=7,
        width=560 if not modo_compacto else 320,
    )
    tf_ruta_archivo_p7 = ft.TextField(
        label="Archivo .jff de GIC o ADP (para importar / conversión inversa)",
        value=f"automatas/practica7/{caso_inicial.archivo_pda_jff}",
        width=420 if not modo_compacto else 290,
    )
    txt_estado_p7 = ft.Text(size=12, weight=ft.FontWeight.BOLD, color="#1e3a8a", selectable=True)
    txt_criterio_p7 = ft.Text(size=12, color="#166534", selectable=True)

    col_correspondencia = ft.Column(spacing=5, scroll=ft.ScrollMode.AUTO)
    panel_correspondencia = ft.Container(
        height=205,
        bgcolor="#f8fafc",
        border=ft.Border.all(1.0, "#cbd5e1"),
        border_radius=ft.BorderRadius.all(8),
        padding=8,
        content=col_correspondencia,
    )
    md_inversa_p7 = ft.Markdown(
        value="",
        selectable=True,
        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
    )

    # Lienzo interactivo reutilizado de la Práctica 5
    lienzo_p7 = LienzoAutomataFlet(
        titulo="Lienzo Interactivo del ADP Equivalente (reutilizado de Prácticas 5 y 6)",
        ancho=ancho_lienzo,
        alto=alto_lienzo,
    )

    # =========================================================================
    # 2.2 SIMULACIÓN PASO A PASO (GIC + ADP) Y REPORTE COMPARATIVO
    # =========================================================================
    tf_cadena_p7 = ft.TextField(
        label="Cadena de prueba w (vacío = λ)",
        value=caso_inicial.cadena_demo_aceptada,
        width=220,
    )
    tf_limite_cfg_p7 = ft.TextField(
        label="Límite confs. ADP",
        value="4000",
        width=135,
    )
    dd_rama_p7 = ft.Dropdown(
        label="Recorrido / Rama del ADP",
        width=310 if not modo_compacto else 260,
        options=[],
    )
    txt_veredicto_gic_p7 = ft.Text(size=13, weight=ft.FontWeight.BOLD, color="#0f172a", selectable=True)
    txt_derivacion_gic_p7 = ft.Text(
        size=12, font_family="Consolas", weight=ft.FontWeight.W_600, color="#1e3a8a", selectable=True
    )
    txt_veredicto_pda_p7 = ft.Text(size=13, weight=ft.FontWeight.BOLD, color="#0f172a", selectable=True)
    txt_veredicto_comp_p7 = ft.Text(size=13, weight=ft.FontWeight.BOLD, color="#0f172a", selectable=True)
    txt_entrada_p7 = ft.Text(size=13, font_family="Consolas", weight=ft.FontWeight.BOLD, color="#0f172a")
    txt_pila_resumen_p7 = ft.Text(size=12, font_family="Consolas", color="#1d4ed8", selectable=True)
    txt_paso_p7 = ft.Text(size=12, weight=ft.FontWeight.W_600, color="#1e293b", selectable=True)

    col_pila_p7 = ft.Column(
        spacing=4,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        scroll=ft.ScrollMode.AUTO,
    )
    panel_pila_p7 = ft.Container(
        width=185 if not modo_compacto else 300,
        height=alto_lienzo + 66 if not modo_compacto else 220,
        bgcolor="#ffffff",
        border=ft.Border.all(1.5, "#cbd5e1"),
        border_radius=ft.BorderRadius.all(10),
        padding=10,
        content=ft.Column(
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Text("Pila en Vivo", size=14, weight=ft.FontWeight.BOLD, color="#0f172a"),
                ft.Text("Tope arriba · Fondo abajo", size=10, color="#64748b"),
                ft.Divider(height=4),
                ft.Container(
                    expand=True,
                    width=160 if not modo_compacto else 270,
                    bgcolor="#f8fafc",
                    border=ft.Border.all(1.0, "#e2e8f0"),
                    border_radius=ft.BorderRadius.all(8),
                    padding=8,
                    content=col_pila_p7,
                ),
            ],
        ),
    )

    tf_traza_p7 = ft.TextField(
        label="Recorrido del ADP paso a paso (Estado | Entrada pendiente | Tope | Pila | Transición)",
        multiline=True,
        read_only=True,
        min_lines=5,
        max_lines=9,
        width=ancho_lienzo + (195 if not modo_compacto else 0),
    )

    tf_lote_cadenas_p7 = ft.TextField(
        label="Lote de cadenas para reporte comparativo (separadas por coma o línea; use λ para vacía)",
        value="λ, ab, aabb, aaabbb, abab, aabbab",
        multiline=True,
        min_lines=2,
        max_lines=4,
        width=620 if not modo_compacto else 320,
    )
    md_reporte_p7 = ft.Markdown(
        value="",
        selectable=True,
        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
    )

    # =========================================================================
    # FUNCIONES AUXILIARES DE RENDERIZADO
    # =========================================================================
    def _poblar_pila(pila: tuple[str, ...], aceptada_final: bool | None) -> None:
        col_pila_p7.controls.clear()
        if not pila:
            bg = "#dcfce7" if aceptada_final is True else "#f1f5f9"
            bd = "#16a34a" if aceptada_final is True else "#94a3b8"
            col_pila_p7.controls.append(
                ft.Container(
                    padding=10,
                    bgcolor=bg,
                    border=ft.Border.all(1.5, bd),
                    border_radius=ft.BorderRadius.all(6),
                    content=ft.Text("λ (Pila vacía)", size=12, weight=ft.FontWeight.BOLD, color="#1e293b"),
                )
            )
            return

        total = len(pila)
        for idx_el, simbolo in enumerate(pila):
            es_tope = idx_el == 0
            es_fondo = idx_el == total - 1
            etiq = " ← TOPE / FONDO" if (es_tope and es_fondo) else (" ← TOPE" if es_tope else (" (fondo)" if es_fondo else ""))
            bg = "#fef3c7" if es_tope else ("#e0f2fe" if es_fondo else "#ffffff")
            bd = "#d97706" if es_tope else ("#0284c7" if es_fondo else "#cbd5e1")
            col_pila_p7.controls.append(
                ft.Container(
                    width=138 if not modo_compacto else 240,
                    padding=ft.Padding.symmetric(horizontal=8, vertical=6),
                    bgcolor=bg,
                    border=ft.Border.all(1.8 if es_tope else 1.0, bd),
                    border_radius=ft.BorderRadius.all(6),
                    content=ft.Text(
                        f"{simbolo}{etiq}",
                        size=12,
                        weight=ft.FontWeight.BOLD if es_tope else ft.FontWeight.W_500,
                        color="#0f172a",
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            )

    def _mostrar_correspondencia_gic_pda(conv: ResultadoConversionGICaPDA) -> None:
        col_correspondencia.controls.clear()
        titulos_cat = {
            "inicial": "Inicial",
            "produccion": "Producción λ",
            "terminal": "Lectura terminal",
            "salida": "Salida",
        }
        for paso in conv.pasos:
            cat_txt = titulos_cat.get(paso.categoria, paso.categoria)
            col_correspondencia.controls.append(
                ft.Row(
                    wrap=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        _badge_color_paso(paso.numero, paso.color, cat_txt),
                        ft.Text(
                            f"{paso.etiqueta_origen}  ⇒  {paso.transicion.descripcion_completa()}",
                            size=12,
                            font_family="Consolas",
                            weight=ft.FontWeight.W_600,
                            color="#0f172a",
                            selectable=True,
                        ),
                    ],
                )
            )
        txt_criterio_p7.value = f"Criterio de aceptación: {conv.explicacion_criterio}"

    def _mostrar_correspondencia_pda_gic(conv: ResultadoConversionPDAaGIC) -> None:
        col_correspondencia.controls.clear()
        reglas_ini = " | ".join(p.texto().split("-> ", 1)[1] for p in conv.reglas_iniciales)
        col_correspondencia.controls.append(
            ft.Row(
                wrap=True,
                spacing=8,
                controls=[
                    _badge_color_paso(0, "#0f172a", "Inicial S"),
                    ft.Text(
                        f"S -> {reglas_ini}",
                        size=12,
                        font_family="Consolas",
                        weight=ft.FontWeight.BOLD,
                        color="#0f172a",
                        selectable=True,
                    ),
                ],
            )
        )
        for paso in conv.pasos:
            prods_txt = "; ".join(p.texto() for p in (paso.producciones_utiles or paso.producciones_aportadas)[:4])
            extra = ""
            total_ap = len(paso.producciones_aportadas)
            total_ut = len(paso.producciones_utiles)
            if total_ap > 4:
                extra = f" ... ({total_ut}/{total_ap} útiles)"
            col_correspondencia.controls.append(
                ft.Row(
                    wrap=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        _badge_color_paso(paso.numero, paso.color, paso.rol[:14]),
                        ft.Text(
                            f"{paso.transicion.descripcion_completa()}  ⇒  {prods_txt}{extra}",
                            size=11,
                            font_family="Consolas",
                            color="#0f172a",
                            selectable=True,
                        ),
                    ],
                )
            )
        txt_criterio_p7.value = f"Tratamiento del criterio de aceptación (ADP → GIC): {conv.explicacion_criterio}"

    def _renderizar_paso_actual(actualizar_ui: bool = True) -> None:
        ctrl: ControladorSimulacionPila | None = estado["ctrl"]  # type: ignore[assignment]
        pda: AutomataPila = estado["pda"]  # type: ignore[assignment]
        if ctrl is None:
            return
        rec = ctrl.recorrido_actual()
        paso = ctrl.paso_actual()
        paso_vis = paso_pda_a_estado_visual(
            pda,
            ctrl.resultado,
            indice_recorrido=ctrl.indice_recorrido,
            indice_paso=ctrl.indice_paso,
        )
        lienzo_p7.actualizar_paso_visual(paso_vis, actualizar_ui=False)
        _poblar_pila(paso.pila, paso_vis.aceptada)

        txt_entrada_p7.value = (
            f"Entrada leída: [{paso.entrada_leida_texto}]  |  "
            f"Entrada pendiente: [{paso.entrada_pendiente_texto}]  |  "
            f"Estado actual: {paso.estado}"
        )
        txt_pila_resumen_p7.value = (
            f"Tope de pila: {paso.tope}  |  "
            f"Pila completa (tope←izq): {paso.pila_tope_izq}  |  "
            f"(tope→der): {paso.pila_tope_der}  |  "
            f"Operación: {paso.operacion}"
        )
        if paso.transicion_aplicada is None:
            txt_paso_p7.value = (
                f"Paso 0/{rec.longitud_transiciones} (Configuración inicial) — ID: {paso.descripcion_instantanea()}"
            )
        else:
            tipo_tr = "Transición λ" if paso.es_lambda else "Lectura terminal"
            txt_paso_p7.value = (
                f"Paso {paso.indice_paso}/{rec.longitud_transiciones} [{tipo_tr}]: "
                f"{paso.transicion_aplicada.descripcion_completa()}  →  ID: {paso.descripcion_instantanea()}"
            )

        lineas = [
            "Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación",
            "-" * 92,
        ]
        for ps in rec.pasos:
            marca = "▶" if ps.indice_paso == paso.indice_paso else " "
            tr_txt = ps.transicion_aplicada.etiqueta() if ps.transicion_aplicada else "Inicio"
            lineas.append(
                f"{marca}{ps.indice_paso:>3} | {ps.estado:<6} | {ps.entrada_pendiente_texto:<17} | "
                f"{ps.tope:<4} | {ps.pila_tope_izq:<15} | {tr_txt} · {ps.operacion}"
            )
        tf_traza_p7.value = "\n".join(lineas)

        if actualizar_ui:
            page.update()

    # =========================================================================
    # ACCIONES INTERACTIVAS
    # =========================================================================
    def _obtener_limite_cfg() -> int:
        try:
            return max(50, min(int((tf_limite_cfg_p7.value or "4000").strip()), 30000))
        except ValueError:
            return 4000

    def ejecutar_comparacion_cadena(e: ft.ControlEvent | None = None, ir_al_final: bool = False) -> None:
        gic: GramaticaIC = estado["gramatica"]  # type: ignore[assignment]
        pda: AutomataPila = estado["pda"]  # type: ignore[assignment]
        w_raw = (tf_cadena_p7.value or "").strip()
        w = "" if w_raw in ("λ", "ε", "lambda", "epsilon") else w_raw
        max_cfg = _obtener_limite_cfg()

        comp = comparar_modelos_cadena(gic, pda, w, max_configuraciones_pda=max_cfg)
        ctrl = ControladorSimulacionPila(pda=pda, resultado=comp.resultado_pda)
        if ir_al_final:
            ctrl.ir_final()
        estado["ctrl"] = ctrl

        # Actualizar selector de ramas no deterministas
        recs = comp.resultado_pda.todos_los_recorridos()
        dd_rama_p7.options = [
            ft.dropdown.Option(
                str(idx),
                f"Rama {r.id_recorrido}: {'ACEPTADA' if r.aceptada else ('INCONCLUSO' if r.es_parcial_por_limite else 'RECHAZADA')} "
                f"({r.longitud_transiciones} trans.)",
            )
            for idx, r in enumerate(recs)
        ]
        dd_rama_p7.value = "0"

        # Veredictos GIC, ADP y comparación
        txt_veredicto_gic_p7.value = f"Analizador GIC ({comp.veredicto_gic}): {comp.resultado_gic.motivo}"
        txt_veredicto_gic_p7.color = (
            "#15803d" if comp.veredicto_gic == VEREDICTO_ACEPTADA
            else ("#b45309" if comp.veredicto_gic == VEREDICTO_INCONCLUSO else "#b91c1c")
        )
        if comp.resultado_gic.aceptada and comp.resultado_gic.derivacion:
            der_txt = " ⇒ ".join(formatear_cadena_mostrar(f) for f in comp.resultado_gic.derivacion)
            reglas_txt = " ; ".join(comp.resultado_gic.reglas_aplicadas)
            txt_derivacion_gic_p7.value = f"Derivación izquierda: {der_txt}\nReglas: {reglas_txt}"
        else:
            txt_derivacion_gic_p7.value = "Derivación izquierda: (sin derivación — cadena no generada por la GIC)."

        txt_veredicto_pda_p7.value = (
            f"Simulador ADP ({comp.veredicto_pda}): {comp.resultado_pda.resumen}"
            + (" [Límite de exploración alcanzado]" if comp.resultado_pda.limite_alcanzado else "")
        )
        txt_veredicto_pda_p7.color = (
            "#15803d" if comp.veredicto_pda == VEREDICTO_ACEPTADA
            else ("#b45309" if comp.veredicto_pda == VEREDICTO_INCONCLUSO else "#b91c1c")
        )

        txt_veredicto_comp_p7.value = f"Comparación [{comp.estado_comparacion}]: {comp.observacion}"
        txt_veredicto_comp_p7.color = (
            "#15803d" if comp.estado_comparacion == COMPARACION_COINCIDE
            else ("#b91c1c" if comp.estado_comparacion == COMPARACION_DISCREPANCIA else "#b45309")
        )

        _renderizar_paso_actual(actualizar_ui=(e is not None))

    def on_generar_reporte_lote(e: ft.ControlEvent | None = None) -> None:
        gic: GramaticaIC = estado["gramatica"]  # type: ignore[assignment]
        pda: AutomataPila = estado["pda"]  # type: ignore[assignment]
        cadenas = _parsear_lista_cadenas(tf_lote_cadenas_p7.value or "")
        max_cfg = _obtener_limite_cfg()
        reporte = comparar_modelos_lote(gic, pda, cadenas, max_configuraciones_pda=max_cfg)
        md_reporte_p7.value = "### Reporte Comparativo GIC vs. ADP\n\n" + generar_reporte_equivalencia_texto(reporte)
        if e is not None:
            page.update()

    def on_convertir_gic_a_pda(e: ft.ControlEvent | None = None) -> None:
        try:
            gic = parsear_gramatica_texto(
                tf_gramatica_p7.value or "",
                simbolo_inicial=(tf_inicial_gic.value or "S").strip(),
            )
            modo = dd_modo_conv.value or "estandar"
            criterio = dd_criterio_p7.value or CRITERIO_PILA_VACIA
            conv = convertir_gic_a_pda(gic, criterio_aceptacion=criterio, modo=modo)
            estado["gramatica"] = gic
            estado["pda"] = conv.pda
            estado["ultima_conv_gic_pda"] = conv
            _mostrar_correspondencia_gic_pda(conv)
            lienzo_p7.cargar_pda(
                conv.pda,
                titulo=f"ADP generado desde GIC ({modo} · {conv.pda.tipo} · {len(conv.pda.transiciones)} trans.)",
                actualizar_ui=False,
            )
            txt_estado_p7.value = (
                f"Conversión GIC → ADP exitosa: V={{{', '.join(gic.variables)}}}, "
                f"Σ={{{', '.join(gic.terminales)}}}, |P|={len(gic.producciones)} ⇒ "
                f"ADP con {len(conv.pda.estados)} estado(s) y {len(conv.pda.transiciones)} transición(es)."
            )
            txt_estado_p7.color = "#1e3a8a"
            md_inversa_p7.value = ""
            ejecutar_comparacion_cadena(e=None, ir_al_final=False)
            on_generar_reporte_lote(e=None)
        except Exception as ex:
            txt_estado_p7.value = f"Error en conversión GIC → ADP: {ex}"
            txt_estado_p7.color = "#b91c1c"
        if e is not None:
            page.update()

    def on_convertir_pda_a_gic(e: ft.ControlEvent | None = None) -> None:
        try:
            pda_actual: AutomataPila = estado["pda"]  # type: ignore[assignment]
            conv_inv = convertir_pda_a_gic(pda_actual)
            estado["ultima_conv_pda_gic"] = conv_inv
            estado["gramatica"] = conv_inv.gramatica_simplificada
            tf_inicial_gic.value = conv_inv.gramatica_simplificada.inicial
            tf_gramatica_p7.value = formatear_gramatica_texto(conv_inv.gramatica_simplificada)
            _mostrar_correspondencia_pda_gic(conv_inv)

            mapa_lineas = ", ".join(f"`{k}` ≡ `{v}`" for k, v in conv_inv.mapa_variables_jflap.items())
            md_inversa_p7.value = (
                "### Conversión Inversa ADP → GIC (Puntaje Adicional)\n"
                f"- **Tratamiento del criterio de aceptación:** {conv_inv.explicacion_criterio}\n"
                f"- **Producciones crudas generadas:** `{len(conv_inv.producciones_crudas)}` → "
                f"**Producciones útiles conservadas:** `{len(conv_inv.producciones_utiles)}` (sin eliminar $\\lambda$).\n"
                f"- **Mapeo de variables JFLAP:** {mapa_lineas}\n"
                f"- **GIC simplificada:** `{' ; '.join(conv_inv.gramatica_simplificada.formatear_reglas())}`"
            )
            txt_estado_p7.value = (
                f"Conversión inversa ADP → GIC completada: {len(conv_inv.gramatica_simplificada.variables)} variable(s) útiles "
                f"y {len(conv_inv.gramatica_simplificada.producciones)} producción(es) equivalentes cargadas."
            )
            txt_estado_p7.color = "#166534"
            ejecutar_comparacion_cadena(e=None, ir_al_final=False)
            on_generar_reporte_lote(e=None)
        except Exception as ex:
            txt_estado_p7.value = f"Error en conversión inversa ADP → GIC: {ex}"
            txt_estado_p7.color = "#b91c1c"
        if e is not None:
            page.update()

    def on_normalizar_jflap(e: ft.ControlEvent | None = None) -> None:
        try:
            pda_actual: AutomataPila = estado["pda"]  # type: ignore[assignment]
            res_norm = normalizar_pda_para_jflap(pda_actual)
            estado["pda"] = res_norm.pda_normalizado
            lienzo_p7.cargar_pda(
                res_norm.pda_normalizado,
                titulo=f"Copia normalizada JFLAP ({len(res_norm.pda_normalizado.estados)} estados, pop=1, push ∈ {{0,2}})",
                actualizar_ui=False,
            )
            col_correspondencia.controls.clear()
            for info in res_norm.transiciones_info:
                col_correspondencia.controls.append(
                    ft.Row(
                        wrap=True,
                        spacing=8,
                        controls=[
                            _badge_color_paso(info.numero, info.color, info.rol.upper()),
                            ft.Text(
                                f"{info.transicion.descripcion_completa()} — {info.origen_explicacion}",
                                size=11,
                                font_family="Consolas",
                                color="#0f172a",
                                selectable=True,
                            ),
                        ],
                    )
                )
            txt_estado_p7.value = res_norm.resumen
            txt_estado_p7.color = "#1e3a8a"
            ejecutar_comparacion_cadena(e=None, ir_al_final=False)
            on_generar_reporte_lote(e=None)
        except Exception as ex:
            txt_estado_p7.value = f"Error al normalizar para JFLAP: {ex}"
            txt_estado_p7.color = "#b91c1c"
        if e is not None:
            page.update()

    def on_cargar_caso_p7(e: ft.ControlEvent | None = None) -> None:
        clave = dd_casos_p7.value or caso_inicial.clave
        caso = obtener_caso_practica7_por_clave(clave)
        estado["caso"] = caso
        estado["gramatica"] = caso.gramatica
        estado["pda"] = caso.pda_principal

        tf_inicial_gic.value = caso.gramatica.inicial
        tf_gramatica_p7.value = caso.texto_fuente_gramatica or formatear_gramatica_texto(caso.gramatica)
        dd_modo_conv.value = caso.modo_gic_a_pda
        dd_criterio_p7.value = caso.pda_principal.criterio_aceptacion
        tf_ruta_archivo_p7.value = f"automatas/practica7/{caso.archivo_pda_jff}"
        tf_cadena_p7.value = caso.cadena_demo_aceptada or SIMBOLO_LAMBDA
        cads_lote = [formatear_cadena_mostrar(c) for c in caso.cadenas_aceptadas[:4]] + [
            formatear_cadena_mostrar(c) for c in caso.cadenas_rechazadas[:4]
        ]
        tf_lote_cadenas_p7.value = ", ".join(cads_lote)

        lienzo_p7.cargar_pda(
            caso.pda_principal,
            titulo=f"{caso.reactivo} — {caso.lenguaje}",
            actualizar_ui=False,
        )

        if caso.direccion in ("gic_a_adp", "ciclo_completo"):
            conv = convertir_gic_a_pda(
                caso.gramatica,
                criterio_aceptacion=caso.pda_principal.criterio_aceptacion,
                modo=caso.modo_gic_a_pda,
            )
            estado["pda"] = conv.pda
            estado["ultima_conv_gic_pda"] = conv
            _mostrar_correspondencia_gic_pda(conv)
            md_inversa_p7.value = ""
        else:
            conv_inv = convertir_pda_a_gic(caso.pda_principal)
            estado["ultima_conv_pda_gic"] = conv_inv
            _mostrar_correspondencia_pda_gic(conv_inv)
            mapa_lineas = ", ".join(f"`{k}` ≡ `{v}`" for k, v in conv_inv.mapa_variables_jflap.items())
            md_inversa_p7.value = (
                f"### Conversión ADP → GIC ({caso.reactivo})\n"
                f"- **Criterio:** {conv_inv.explicacion_criterio}\n"
                f"- **Mapeo de variables:** {mapa_lineas}"
            )

        txt_estado_p7.value = f"Caso cargado: {caso.titulo} | {caso.descripcion}"
        txt_estado_p7.color = "#1e3a8a"
        ejecutar_comparacion_cadena(e=None, ir_al_final=False)
        on_generar_reporte_lote(e=None)
        if e is not None:
            page.update()

    def on_importar_archivo_p7(e: ft.ControlEvent) -> None:
        ruta = _resolver_ruta((tf_ruta_archivo_p7.value or "").strip())
        try:
            texto = ruta.read_text(encoding="utf-8")
            if "<type>grammar</type>" in texto:
                gic = cargar_gramatica_jff(ruta)
                estado["gramatica"] = gic
                tf_inicial_gic.value = gic.inicial
                tf_gramatica_p7.value = formatear_gramatica_texto(gic)
                on_convertir_gic_a_pda(e=e)
            else:
                pda = cargar_pda(ruta)
                estado["pda"] = pda
                dd_criterio_p7.value = pda.criterio_aceptacion
                lienzo_p7.cargar_pda(pda, titulo=f"ADP importado: {ruta.name}", actualizar_ui=False)
                on_convertir_pda_a_gic(e=e)
        except Exception as ex:
            txt_estado_p7.value = f"Error al importar '{ruta}': {ex}"
            txt_estado_p7.color = "#b91c1c"
            page.update()

    def on_exportar_par_jff(e: ft.ControlEvent) -> None:
        try:
            gic: GramaticaIC = estado["gramatica"]  # type: ignore[assignment]
            pda: AutomataPila = estado["pda"]  # type: ignore[assignment]
            DIR_EXPORT.mkdir(parents=True, exist_ok=True)
            base = pda.nombre or "practica7_equivalencia"
            r_g = guardar_gramatica_jff(gic, DIR_EXPORT / f"{base}_gic.jff")
            r_p = guardar_pda(pda, DIR_EXPORT / f"{base}_adp.jff")
            txt_estado_p7.value = (
                f"Exportados en salidas/: {r_g.name} (GIC .jff) y {r_p.name} (ADP .jff)."
            )
            txt_estado_p7.color = "#166534"
        except Exception as ex:
            txt_estado_p7.value = f"Error al exportar .jff: {ex}"
            txt_estado_p7.color = "#b91c1c"
        page.update()

    def on_cambiar_rama(e: ft.ControlEvent) -> None:
        ctrl: ControladorSimulacionPila | None = estado["ctrl"]  # type: ignore[assignment]
        if ctrl is not None and dd_rama_p7.value is not None:
            ctrl.seleccionar_recorrido(int(dd_rama_p7.value))
            _renderizar_paso_actual(actualizar_ui=True)

    def on_nav(accion: str) -> None:
        ctrl: ControladorSimulacionPila | None = estado["ctrl"]  # type: ignore[assignment]
        if ctrl is None:
            ejecutar_comparacion_cadena(e=None, ir_al_final=False)
            ctrl = estado["ctrl"]  # type: ignore[assignment]
        if ctrl is None:
            return
        if accion == "inicio":
            ctrl.ir_inicio()
        elif accion == "atras":
            ctrl.retroceder()
        elif accion == "adelante":
            ctrl.avanzar()
        elif accion == "final":
            ctrl.ir_final()
        _renderizar_paso_actual(actualizar_ui=True)

    def on_demo(e: ft.ControlEvent, aceptada: bool) -> None:
        caso: CasoCatalogoPractica7 = estado["caso"]  # type: ignore[assignment]
        tf_cadena_p7.value = (
            formatear_cadena_mostrar(caso.cadena_demo_aceptada)
            if aceptada
            else formatear_cadena_mostrar(caso.cadena_demo_rechazada)
        )
        ejecutar_comparacion_cadena(e=e, ir_al_final=False)

    dd_casos_p7.on_change = on_cargar_caso_p7
    dd_rama_p7.on_change = on_cambiar_rama

    # Cargar ejemplo de clase por defecto
    on_cargar_caso_p7(e=None)

    zona_visual_p7 = (
        ft.Column(
            spacing=10,
            controls=[ft.Row([lienzo_p7.control], scroll=ft.ScrollMode.AUTO), panel_pila_p7],
        )
        if modo_compacto
        else ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
            scroll=ft.ScrollMode.AUTO,
            controls=[lienzo_p7.control, panel_pila_p7],
        )
    )

    return ft.Container(
        bgcolor="#ffffff",
        border=ft.Border.all(2.0, "#4f46e5"),
        border_radius=ft.BorderRadius.all(12),
        padding=14,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    "Práctica 7 — Equivalencia entre Gramáticas Independientes del Contexto (GIC) y Autómatas de Pila (ADP)",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color="#0f172a",
                ),
                ft.Text(
                    "2.1 Definición de GIC, conversión GIC → ADP, normalización JFLAP y conversión inversa ADP → GIC (Extra)",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#4338ca",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        dd_casos_p7,
                        dd_modo_conv,
                        dd_criterio_p7,
                        tf_inicial_gic,
                    ],
                ),
                ft.Row(
                    wrap=True,
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.END,
                    controls=[
                        tf_gramatica_p7,
                        ft.Column(
                            spacing=6,
                            controls=[
                                ft.Button("Convertir GIC → ADP y Dibujar", on_click=on_convertir_gic_a_pda),
                                ft.OutlinedButton("Convertir ADP → GIC (Inversa Extra)", on_click=on_convertir_pda_a_gic),
                                ft.OutlinedButton("Normalizar ADP para JFLAP", on_click=on_normalizar_jflap),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        tf_ruta_archivo_p7,
                        ft.OutlinedButton("Importar .jff (GIC o ADP)", on_click=on_importar_archivo_p7),
                        ft.OutlinedButton("Exportar GIC + ADP (.jff)", on_click=on_exportar_par_jff),
                    ],
                ),
                txt_estado_p7,
                txt_criterio_p7,
                ft.Text(
                    "Correspondencia numerada y coloreada (paso ↔ transición):",
                    size=12,
                    weight=ft.FontWeight.BOLD,
                    color="#334155",
                ),
                panel_correspondencia,
                md_inversa_p7,
                ft.Divider(),
                ft.Text(
                    "2.2 Simulación Comparativa (Analizador GIC + Simulador ADP Paso a Paso) y Reporte de Equivalencia",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#4338ca",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        tf_cadena_p7,
                        tf_limite_cfg_p7,
                        ft.Button("Simular y Comparar", on_click=lambda e: ejecutar_comparacion_cadena(e, False)),
                        ft.OutlinedButton("⏮ Inicio", on_click=lambda e: on_nav("inicio")),
                        ft.OutlinedButton("◀ Retroceder", on_click=lambda e: on_nav("atras")),
                        ft.Button("Avanzar ▶", on_click=lambda e: on_nav("adelante")),
                        ft.OutlinedButton("⏭ Final", on_click=lambda e: on_nav("final")),
                        ft.TextButton("Demo aceptada", on_click=lambda e: on_demo(e, True)),
                        ft.TextButton("Demo rechazada", on_click=lambda e: on_demo(e, False)),
                    ],
                ),
                txt_veredicto_gic_p7,
                txt_derivacion_gic_p7,
                ft.Row(wrap=True, spacing=10, controls=[dd_rama_p7, txt_veredicto_pda_p7]),
                txt_veredicto_comp_p7,
                txt_entrada_p7,
                txt_pila_resumen_p7,
                txt_paso_p7,
                zona_visual_p7,
                tf_traza_p7,
                ft.Divider(),
                ft.Row(
                    wrap=True,
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.END,
                    controls=[
                        tf_lote_cadenas_p7,
                        ft.Button("Generar Reporte Comparativo", on_click=on_generar_reporte_lote),
                    ],
                ),
                md_reporte_p7,
            ],
        ),
    )
