"""Módulo `pda_ui.py`: Interfaz interactiva en Flet para la Práctica 6 (Autómatas de Pila).

Reutiliza directamente `LienzoAutomataFlet` (Práctica 5) para el dibujo y arrastre de estados
y mantiene toda la lógica de simulación estrictamente separada en `src/pda.py` y
`src/visualizacion.py`.
"""

from __future__ import annotations

from pathlib import Path
import flet as ft

try:
    from lienzo_flet import LienzoAutomataFlet
    from pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        SIMBOLO_LAMBDA,
        AutomataPila,
        ControladorSimulacionPila,
        cargar_pda,
        formatear_transiciones_pda_texto,
        guardar_pda,
        parsear_transiciones_pda_texto,
    )
    from pda_catalogo import (
        DIR_PDA_P6,
        CasoCatalogoPDA,
        obtener_caso_por_clave,
        obtener_catalogo_pda,
    )
    from visualizacion import paso_pda_a_estado_visual
except ImportError:  # pragma: no cover
    from src.lienzo_flet import LienzoAutomataFlet
    from src.pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        SIMBOLO_LAMBDA,
        AutomataPila,
        ControladorSimulacionPila,
        cargar_pda,
        formatear_transiciones_pda_texto,
        guardar_pda,
        parsear_transiciones_pda_texto,
    )
    from src.pda_catalogo import (
        DIR_PDA_P6,
        CasoCatalogoPDA,
        obtener_caso_por_clave,
        obtener_catalogo_pda,
    )
    from src.visualizacion import paso_pda_a_estado_visual


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_EXPORT = RAIZ_PROYECTO / "salidas"


def _resolver_ruta_pda(ruta: str) -> Path:
    p = Path(ruta)
    if p.is_absolute() or p.exists():
        return p
    en_raiz = RAIZ_PROYECTO / p
    return en_raiz if en_raiz.exists() else p


def construir_seccion_pda(
    page: ft.Page,
    ancho_lienzo: float = 760.0,
    alto_lienzo: float = 390.0,
    modo_compacto: bool = False,
) -> ft.Container:
    """Construye la sección interactiva completa de la Práctica 6 (Ejercicios 2.1 y 2.2)."""
    catalogo = obtener_catalogo_pda()
    caso_inicial = catalogo[0]  # Anexo 1: a^n b^n

    estado: dict[str, object] = {
        "caso": caso_inicial,
        "pda": caso_inicial.pda,
        "ctrl": None,
    }

    # --- 2.1 Definición, catálogo e importación/exportación ---
    dd_casos_pda = ft.Dropdown(
        label="Autómata de Pila (Anexo 1 y Lista 5: Ej. 345–361)",
        width=360 if not modo_compacto else 310,
        value=caso_inicial.clave,
        options=[ft.dropdown.Option(c.clave, c.titulo) for c in catalogo],
    )
    tf_ruta_pda = ft.TextField(
        label="Ruta .jff / .json",
        value=f"automatas/practica6/{caso_inicial.archivo_jff}",
        width=340 if not modo_compacto else 280,
    )
    tf_estados = ft.TextField(label="Estados Q (comas)", width=260)
    tf_alf_entrada = ft.TextField(label="Alfabeto Σ (comas)", width=155)
    tf_alf_pila = ft.TextField(label="Alfabeto pila Γ", width=155)
    tf_inicial = ft.TextField(label="Inicial q0", width=105)
    tf_z0 = ft.TextField(label="Inicial pila Z0", width=115)
    tf_finales = ft.TextField(label="Finales F (comas)", width=165)
    dd_criterio = ft.Dropdown(
        label="Criterio de aceptación",
        width=220,
        value=CRITERIO_ESTADO_FINAL,
        options=[
            ft.dropdown.Option(CRITERIO_ESTADO_FINAL, "Por estado final"),
            ft.dropdown.Option(CRITERIO_PILA_VACIA, "Por pila vacía"),
        ],
    )
    tf_transiciones = ft.TextField(
        label="Transiciones δ (origen, lee, desapila / apila -> destino; use λ para vacío)",
        multiline=True,
        min_lines=5,
        max_lines=9,
        width=540 if not modo_compacto else 320,
    )
    txt_info_pda = ft.Text(size=12, weight=ft.FontWeight.BOLD, color="#1e3a8a", selectable=True)
    txt_io_pda = ft.Text(size=12, color="#166534")

    # --- Reutilización directa del lienzo interactivo de la Práctica 5 ---
    lienzo_pda = LienzoAutomataFlet(
        titulo="Lienzo Interactivo de Autómata de Pila (reutilizado de Práctica 5)",
        ancho=ancho_lienzo,
        alto=alto_lienzo,
    )

    # --- 2.2 Simulación gráfica y vista visual de la pila ---
    tf_cadena_pda = ft.TextField(
        label="Cadena de entrada w (vacío = λ)",
        value=caso_inicial.cadena_demo_aceptada,
        width=230 if not modo_compacto else 200,
    )
    dd_rama_pda = ft.Dropdown(
        label="Recorrido / Rama (no determinismo)",
        width=300 if not modo_compacto else 260,
        options=[],
    )
    txt_veredicto_pda = ft.Text(size=14, weight=ft.FontWeight.BOLD, color="#0f172a")
    txt_estado_paso_pda = ft.Text(size=12, weight=ft.FontWeight.W_600, color="#1e293b", selectable=True)
    txt_entrada_pda = ft.Text(size=13, font_family="Consolas", weight=ft.FontWeight.BOLD, color="#0f172a")
    txt_pila_resumen = ft.Text(size=12, font_family="Consolas", color="#1d4ed8", selectable=True)
    txt_configs_nivel = ft.Text(size=11, font_family="Consolas", color="#475569", selectable=True)

    col_pila_visual = ft.Column(
        spacing=4,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        scroll=ft.ScrollMode.AUTO,
    )
    panel_pila = ft.Container(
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
                    content=col_pila_visual,
                ),
            ],
        ),
    )

    tf_traza_pda = ft.TextField(
        label="Tabla paso a paso del recorrido activo (Estado | Entrada pendiente | Pila | Operación)",
        multiline=True,
        read_only=True,
        min_lines=5,
        max_lines=10,
        width=ancho_lienzo + (195 if not modo_compacto else 0),
    )

    def _poblar_pila_visual(pila: tuple[str, ...], aceptada_final: bool | None) -> None:
        col_pila_visual.controls.clear()
        if not pila:
            color_bg = "#dcfce7" if aceptada_final is True else "#f1f5f9"
            color_bd = "#16a34a" if aceptada_final is True else "#94a3b8"
            col_pila_visual.controls.append(
                ft.Container(
                    padding=10,
                    bgcolor=color_bg,
                    border=ft.Border.all(1.5, color_bd),
                    border_radius=ft.BorderRadius.all(6),
                    content=ft.Text("λ (Pila vacía)", size=12, weight=ft.FontWeight.BOLD, color="#1e293b"),
                )
            )
            return

        total = len(pila)
        for idx_el, simbolo in enumerate(pila):
            es_tope = idx_el == 0
            es_fondo = idx_el == total - 1
            etiq = ""
            if es_tope and es_fondo:
                etiq = " ← TOPE / FONDO"
            elif es_tope:
                etiq = " ← TOPE"
            elif es_fondo:
                etiq = " (fondo)"
            bg = "#fef3c7" if es_tope else ("#e0f2fe" if es_fondo else "#ffffff")
            bd = "#d97706" if es_tope else ("#0284c7" if es_fondo else "#cbd5e1")
            col_pila_visual.controls.append(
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

    def _sincronizar_campos_desde_pda(pda: AutomataPila, titulo: str | None = None) -> None:
        tf_estados.value = ", ".join(pda.estados)
        tf_alf_entrada.value = ", ".join(pda.alfabeto_entrada)
        tf_alf_pila.value = ", ".join(pda.alfabeto_pila)
        tf_inicial.value = pda.inicial
        tf_z0.value = pda.simbolo_inicial_pila or SIMBOLO_LAMBDA
        tf_finales.value = ", ".join(pda.aceptacion)
        dd_criterio.value = pda.criterio_aceptacion
        tf_transiciones.value = formatear_transiciones_pda_texto(pda)

        f_txt = "{" + ", ".join(pda.aceptacion) + "}" if pda.aceptacion else "∅"
        det_txt = "Determinista" if pda.es_determinista else "No determinista"
        txt_info_pda.value = (
            f"M = (Q={{{', '.join(pda.estados)}}}, Σ={{{', '.join(pda.alfabeto_entrada)}}}, "
            f"Γ={{{', '.join(pda.alfabeto_pila)}}}, δ [{len(pda.transiciones)} reglas], "
            f"q0={pda.inicial}, Z0={pda.simbolo_inicial_pila or 'λ'}, F={f_txt}) | "
            f"{pda.tipo} | {det_txt}"
        )
        lienzo_pda.cargar_pda(
            pda,
            titulo=titulo or (pda.descripcion or f"Autómata de Pila: {pda.nombre or pda.tipo}"),
            actualizar_ui=False,
        )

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
        lienzo_pda.actualizar_paso_visual(paso_vis, actualizar_ui=False)
        _poblar_pila_visual(paso.pila, paso_vis.aceptada)

        txt_entrada_pda.value = (
            f"Entrada leída: [{paso.entrada_leida_texto}]  |  "
            f"Entrada pendiente: [{paso.entrada_pendiente_texto}]  |  "
            f"Estado actual: {paso.estado}"
        )
        txt_pila_resumen.value = (
            f"Tope de pila: {paso.tope}  |  "
            f"Pila completa (tope←izq): {paso.pila_tope_izq}  |  "
            f"(tope→der Anexo 1): {paso.pila_tope_der}  |  "
            f"Operación: {paso.operacion}"
        )
        if paso.transicion_aplicada is None:
            txt_estado_paso_pda.value = (
                f"Paso 0/{rec.longitud_transiciones} (Configuración inicial) — "
                f"ID: {paso.descripcion_instantanea()}"
            )
        else:
            tipo_tr = "Transición λ (sin consumir entrada)" if paso.es_lambda else "Transición con lectura"
            txt_estado_paso_pda.value = (
                f"Paso {paso.indice_paso}/{rec.longitud_transiciones} [{tipo_tr}]: "
                f"{paso.transicion_aplicada.descripcion_completa()}  →  "
                f"ID: {paso.descripcion_instantanea()}"
            )

        cfgs_txt = ", ".join(f"({q}, {w}, {g})" for q, w, g in paso.configuraciones_en_nivel[:8])
        extra_cfgs = f" (+{len(paso.configuraciones_en_nivel) - 8} más)" if len(paso.configuraciones_en_nivel) > 8 else ""
        txt_configs_nivel.value = (
            f"Configuraciones distintas en nivel {paso.indice_paso} "
            f"(estado, entrada pendiente, pila): {cfgs_txt}{extra_cfgs}"
        )

        if paso_vis.es_ultimo_paso:
            txt_veredicto_pda.value = f"{'✓ ' if rec.aceptada else '✗ '}{rec.motivo}"
            txt_veredicto_pda.color = "#15803d" if rec.aceptada else "#b91c1c"
        else:
            txt_veredicto_pda.value = (
                f"Simulando paso {paso.indice_paso}/{rec.longitud_transiciones} — "
                f"Resultado global de '{ctrl.resultado.cadena or SIMBOLO_LAMBDA}': "
                f"{'ACEPTADA' if ctrl.resultado.aceptada else 'RECHAZADA'}"
            )
            txt_veredicto_pda.color = "#1d4ed8"

        lineas_traza = [
            "Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación",
            "-" * 92,
        ]
        for ps in rec.pasos:
            marca = "▶" if ps.indice_paso == paso.indice_paso else " "
            tr_txt = ps.transicion_aplicada.etiqueta() if ps.transicion_aplicada else "Inicio"
            lineas_traza.append(
                f"{marca}{ps.indice_paso:>3} | {ps.estado:<6} | {ps.entrada_pendiente_texto:<17} | "
                f"{ps.tope:<4} | {ps.pila_tope_izq:<15} | {tr_txt} · {ps.operacion}"
            )
        tf_traza_pda.value = "\n".join(lineas_traza)

        if actualizar_ui:
            page.update()

    def ejecutar_simulacion_pda(e: ft.ControlEvent | None = None, ir_al_final: bool = False) -> None:
        pda: AutomataPila = estado["pda"]  # type: ignore[assignment]
        cadena = (tf_cadena_pda.value or "").strip()
        if cadena in (SIMBOLO_LAMBDA, "ε", "epsilon"):
            cadena = ""
        ctrl = pda.crear_controlador(cadena)
        estado["ctrl"] = ctrl

        recorridos = ctrl.resultado.todos_los_recorridos()
        dd_rama_pda.options = [
            ft.dropdown.Option(
                str(i),
                f"Rama {r.id_recorrido}: {'ACEPTA' if r.aceptada else 'RECHAZA'} ({r.longitud_transiciones} trans.)",
            )
            for i, r in enumerate(recorridos)
        ]
        dd_rama_pda.value = "0"
        if ir_al_final:
            ctrl.ir_final()
        _renderizar_paso_actual(actualizar_ui=(e is not None))

    def on_cambiar_rama(e: ft.ControlEvent) -> None:
        ctrl: ControladorSimulacionPila | None = estado["ctrl"]  # type: ignore[assignment]
        if ctrl is None or dd_rama_pda.value is None:
            return
        ctrl.seleccionar_recorrido(int(dd_rama_pda.value))
        _renderizar_paso_actual(actualizar_ui=True)

    dd_rama_pda.on_select = on_cambiar_rama

    def on_cargar_caso_catalogo(e: ft.ControlEvent | None = None) -> None:
        clave = dd_casos_pda.value or caso_inicial.clave
        caso: CasoCatalogoPDA = obtener_caso_por_clave(clave)
        ruta_jff = DIR_PDA_P6 / caso.archivo_jff
        pda_cargado = cargar_pda(ruta_jff) if ruta_jff.exists() else caso.pda
        pda_cargado.nombre = caso.pda.nombre
        pda_cargado.descripcion = caso.pda.descripcion
        estado["caso"] = caso
        estado["pda"] = pda_cargado
        tf_ruta_pda.value = f"automatas/practica6/{caso.archivo_jff}"
        tf_cadena_pda.value = caso.cadena_demo_aceptada
        txt_io_pda.value = f"Cargado {caso.titulo} ({caso.criterio_texto})."
        txt_io_pda.color = "#166534"
        _sincronizar_campos_desde_pda(pda_cargado, titulo=caso.titulo)
        ejecutar_simulacion_pda(e=e, ir_al_final=False)

    dd_casos_pda.on_select = on_cargar_caso_catalogo

    def on_aplicar_definicion_manual(e: ft.ControlEvent) -> None:
        try:
            estados_l = [x.strip() for x in (tf_estados.value or "").split(",") if x.strip()]
            alf_e = [x.strip() for x in (tf_alf_entrada.value or "").split(",") if x.strip()]
            alf_p = [x.strip() for x in (tf_alf_pila.value or "").split(",") if x.strip()]
            q0 = (tf_inicial.value or "").strip()
            z0 = (tf_z0.value or "Z").strip()
            finales = [x.strip() for x in (tf_finales.value or "").split(",") if x.strip()]
            crit = dd_criterio.value or CRITERIO_ESTADO_FINAL
            trans = parsear_transiciones_pda_texto(tf_transiciones.value or "")
            pda_nuevo = AutomataPila(
                estados=estados_l,
                alfabeto_entrada=alf_e,
                alfabeto_pila=alf_p,
                inicial=q0,
                simbolo_inicial_pila=z0,
                aceptacion=finales,
                transiciones=trans,
                criterio_aceptacion=crit,
                nombre="pda_definido_usuario",
                descripcion="Autómata de Pila definido interactivamente",
            )
            estado["pda"] = pda_nuevo
            txt_io_pda.value = f"PDA actualizado correctamente ({len(pda_nuevo.estados)} estados, {len(pda_nuevo.transiciones)} transiciones)."
            txt_io_pda.color = "#166534"
            _sincronizar_campos_desde_pda(pda_nuevo)
            ejecutar_simulacion_pda(e=e, ir_al_final=False)
        except Exception as ex:
            txt_io_pda.value = f"Error al definir el PDA: {ex}"
            txt_io_pda.color = "#b91c1c"
            page.update()

    def on_importar_pda(e: ft.ControlEvent) -> None:
        try:
            ruta = _resolver_ruta_pda((tf_ruta_pda.value or "").strip())
            pda_imp = cargar_pda(ruta)
            estado["pda"] = pda_imp
            txt_io_pda.value = f"Importado PDA desde {ruta}."
            txt_io_pda.color = "#166534"
            _sincronizar_campos_desde_pda(pda_imp, titulo=f"PDA importado: {ruta.name}")
            ejecutar_simulacion_pda(e=e, ir_al_final=False)
        except Exception as ex:
            txt_io_pda.value = f"Error al importar archivo PDA: {ex}"
            txt_io_pda.color = "#b91c1c"
            page.update()

    def on_exportar_pda(ext: str) -> None:
        try:
            pda: AutomataPila = estado["pda"]  # type: ignore[assignment]
            DIR_EXPORT.mkdir(parents=True, exist_ok=True)
            base = pda.nombre or "pda_exportado"
            destino = DIR_EXPORT / f"{base}.{ext}"
            guardar_pda(pda, destino)
            txt_io_pda.value = f"Exportado correctamente a {destino.relative_to(RAIZ_PROYECTO)}."
            txt_io_pda.color = "#166534"
        except Exception as ex:
            txt_io_pda.value = f"Error al exportar PDA: {ex}"
            txt_io_pda.color = "#b91c1c"
        page.update()

    def on_ejemplo_demo(e: ft.ControlEvent, aceptada: bool) -> None:
        caso: CasoCatalogoPDA = estado["caso"]  # type: ignore[assignment]
        tf_cadena_pda.value = caso.cadena_demo_aceptada if aceptada else caso.cadena_demo_rechazada
        ejecutar_simulacion_pda(e=e, ir_al_final=False)

    def on_nav(accion: str) -> None:
        ctrl: ControladorSimulacionPila | None = estado["ctrl"]  # type: ignore[assignment]
        if ctrl is None:
            ejecutar_simulacion_pda(e=None, ir_al_final=False)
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

    # Inicializar vista con el primer caso del catálogo (Anexo 1)
    on_cargar_caso_catalogo(e=None)

    leyenda_pda = ft.Row(
        wrap=True,
        spacing=12,
        controls=[
            ft.Text("Leyenda:", size=11, weight=ft.FontWeight.BOLD, color="#334155"),
            ft.Text("● Azul: q0 inicial", size=11, color="#1d4ed8"),
            ft.Text("◎ Doble círculo: estado final F", size=11, color="#1e293b"),
            ft.Text("● Ámbar: transición con lectura", size=11, color="#b45309"),
            ft.Text("● Violeta: transición λ (sin consumir entrada)", size=11, color="#7c3aed"),
            ft.Text("● Verde: aceptada", size=11, color="#15803d"),
            ft.Text("● Rojo: rechazada", size=11, color="#b91c1c"),
        ],
    )

    zona_visual = (
        ft.Column(
            spacing=10,
            controls=[
                ft.Row([lienzo_pda.control], scroll=ft.ScrollMode.AUTO),
                panel_pila,
            ],
        )
        if modo_compacto
        else ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
            scroll=ft.ScrollMode.AUTO,
            controls=[lienzo_pda.control, panel_pila],
        )
    )

    return ft.Container(
        bgcolor="#ffffff",
        border=ft.Border.all(1.5, "#93c5fd"),
        border_radius=ft.BorderRadius.all(12),
        padding=14,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    "Práctica 6 — Simulador Interactivo de Autómatas de Pila (PDA)",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color="#0f172a",
                ),
                ft.Text(
                    "2.1 Definición, carga de archivos .jff (Lista 5 y Anexo 1) y dibujo reutilizando el lienzo de la Práctica 5",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#1e40af",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        dd_casos_pda,
                        tf_ruta_pda,
                        ft.ElevatedButton("Importar .jff / .json", on_click=on_importar_pda),
                        ft.OutlinedButton("Exportar .jff", on_click=lambda e: on_exportar_pda("jff")),
                        ft.OutlinedButton("Exportar .json", on_click=lambda e: on_exportar_pda("json")),
                    ],
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        tf_estados,
                        tf_alf_entrada,
                        tf_alf_pila,
                        tf_inicial,
                        tf_z0,
                        dd_criterio,
                        tf_finales,
                    ],
                ),
                ft.Row(
                    wrap=True,
                    spacing=10,
                    vertical_alignment=ft.CrossAxisAlignment.END,
                    controls=[
                        tf_transiciones,
                        ft.ElevatedButton("Aplicar y Dibujar PDA", on_click=on_aplicar_definicion_manual),
                    ],
                ),
                txt_info_pda,
                txt_io_pda,
                ft.Divider(),
                ft.Text(
                    "2.2 Simulación Gráfica Paso a Paso (Estado, Entrada Pendiente, Tope y Pila Completa)",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#1e40af",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        tf_cadena_pda,
                        ft.ElevatedButton("Simular desde Inicio", on_click=lambda e: ejecutar_simulacion_pda(e, False)),
                        ft.OutlinedButton("⏮ Inicio", on_click=lambda e: on_nav("inicio")),
                        ft.OutlinedButton("◀ Retroceder", on_click=lambda e: on_nav("atras")),
                        ft.ElevatedButton("Avanzar ▶", on_click=lambda e: on_nav("adelante")),
                        ft.OutlinedButton("⏭ Final", on_click=lambda e: on_nav("final")),
                        ft.TextButton("Demo aceptada", on_click=lambda e: on_ejemplo_demo(e, True)),
                        ft.TextButton("Demo rechazada", on_click=lambda e: on_ejemplo_demo(e, False)),
                    ],
                ),
                ft.Row(wrap=True, spacing=10, controls=[dd_rama_pda, txt_veredicto_pda]),
                txt_entrada_pda,
                txt_pila_resumen,
                txt_estado_paso_pda,
                txt_configs_nivel,
                zona_visual,
                leyenda_pda,
                tf_traza_pda,
            ],
        ),
    )
