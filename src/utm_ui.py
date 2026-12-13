"""Módulo `utm_ui.py`: Interfaz interactiva en Flet para la Práctica 9 (MTU Universal).

Cumple el Ejercicio 3 manteniendo toda la lógica formal separada en `src/utm.py`,
`src/practica9_catalogo.py` y `src/turing.py`, y reutilizando el lienzo de la Práctica 5
(`LienzoAutomataFlet`) y el simulador directo de la Práctica 8 (`MaquinaTuring`):
- 3.1 Decodificación de ⟨M, w⟩ como una sola cadena, reconstrucción de M, tabla de transiciones δ,
  diagrama en el lienzo P5 y rechazo detallado con posición exacta ante codificaciones mal formadas.
- 3.2 Importación directa del archivo `.jff` de la MTU (1 cinta por bloques o multicinta),
  simulación paso a paso (transición atómica `Step…` y por bloque `Step by BuildingBlock`),
  visualización de estado/bloque actual, cada cinta y posición de cabeza, y ejecución comparativa
  contra el simulador directo de la Práctica 8 conservando el límite de pasos y `INCONCLUSO`.
"""

from __future__ import annotations

from pathlib import Path
import flet as ft

try:
    from lienzo_flet import LienzoAutomataFlet
    from practica9_catalogo import (
        construir_mt_ejemplo_cs154,
        construir_mt_hopcroft_0n1n,
        obtener_18_casos_practica9,
    )
    from turing import (
        LIMITE_PASOS_DEFECTO,
        VEREDICTO_ACEPTADA,
        VEREDICTO_EN_PROGRESO,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        MaquinaTuring,
    )
    from turing_ui import _color_veredicto, _renderizar_cinta_widget
    from utm import (
        LIMITE_PASOS_MTU_DEFECTO,
        RAIZ_PROYECTO,
        RUTA_MTU_P9_DEFECTO,
        ControladorSimulacionJFLAP,
        ErrorCodificacionMTU,
        MaquinaTuringJFLAP,
        PasoSimulacionJFLAP,
        ResultadoDecodificacionMTUP9,
        cargar_mtu_practica9,
        codificar_esquema_p9,
        decodificar_esquema_p9,
        extraer_cinta_simulada_desde_mtu,
        simular_y_comparar_p9,
    )
except ImportError:  # pragma: no cover
    from src.lienzo_flet import LienzoAutomataFlet
    from src.practica9_catalogo import (
        construir_mt_ejemplo_cs154,
        construir_mt_hopcroft_0n1n,
        obtener_18_casos_practica9,
    )
    from src.turing import (
        LIMITE_PASOS_DEFECTO,
        VEREDICTO_ACEPTADA,
        VEREDICTO_EN_PROGRESO,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        MaquinaTuring,
    )
    from src.turing_ui import _color_veredicto, _renderizar_cinta_widget
    from src.utm import (
        LIMITE_PASOS_MTU_DEFECTO,
        RAIZ_PROYECTO,
        RUTA_MTU_P9_DEFECTO,
        ControladorSimulacionJFLAP,
        ErrorCodificacionMTU,
        MaquinaTuringJFLAP,
        PasoSimulacionJFLAP,
        ResultadoDecodificacionMTUP9,
        cargar_mtu_practica9,
        codificar_esquema_p9,
        decodificar_esquema_p9,
        extraer_cinta_simulada_desde_mtu,
        simular_y_comparar_p9,
    )


def _resolver_ruta_p9(ruta: str) -> Path:
    p = Path(ruta)
    if p.is_absolute() or p.exists():
        return p
    en_raiz = RAIZ_PROYECTO / p
    return en_raiz if en_raiz.exists() else p


def _tabla_transicion_md(mt: MaquinaTuring) -> str:
    """Genera una tabla Markdown legible de la función de transición δ de la máquina reconstruida."""
    columnas, filas = mt.tabla_transicion_matriz()
    enc = "| Estado | " + " | ".join(f"`{c}`" for c in columnas) + " |\n"
    sep = "| :--- | " + " | ".join(":---:" for _ in columnas) + " |\n"
    cuerpo: list[str] = []
    for q, celdas in filas:
        pref = ""
        if q == mt.inicial:
            pref += "→ "
        if q in mt.aceptacion_set:
            pref += "* "
        cuerpo.append(f"| {pref}**`{q}`** | " + " | ".join(f"`{c}`" for c in celdas) + " |")
    return enc + sep + "\n".join(cuerpo)


def construir_seccion_practica9(
    page: ft.Page,
    ancho_lienzo: float = 740.0,
    alto_lienzo: float = 370.0,
    modo_compacto: bool = False,
) -> ft.Container:
    """Construye la sección interactiva de la Práctica 9 (Decodificación ⟨M, w⟩ y MTU .jff)."""
    casos_18 = obtener_18_casos_practica9()
    mtu_inicial = cargar_mtu_practica9(RUTA_MTU_P9_DEFECTO)

    # Preparar presets: los 18 casos del Ejercicio 2 + ejemplo CS 154 (ab) + Hopcroft 0^n1^n + mal formados
    presets: dict[str, tuple[str, str, dict[int, str] | None, dict[int, str] | None]] = {}
    opciones_dd: list[ft.dropdown.Option] = []

    for mc, caso, cod in casos_18:
        clave = f"caso_{caso.id_caso:02d}"
        w_vis = "λ" if caso.entrada == "" else caso.entrada
        etiqueta = (
            f"Caso {caso.id_caso:02d} — {mc.clave.upper()} ({mc.categoria}) | "
            f"w={w_vis} → {caso.veredicto_esperado}"
        )
        cinfo = codificar_esquema_p9(mc.maquina, caso.entrada)
        presets[clave] = (etiqueta, cod, cinfo.inverso_estados, cinfo.inverso_simbolos)
        opciones_dd.append(ft.dropdown.Option(clave, etiqueta))

    # Presets de diapositivas de Unidad III
    m_cs154 = construir_mt_ejemplo_cs154()
    c_cs154 = codificar_esquema_p9(m_cs154, "ab")
    presets["slide_cs154_ab"] = (
        "Diapositivas 198–222 — Ejemplo CS 154 con w=ab (49 símbolos → A)",
        c_cs154.codigo_completo,
        c_cs154.inverso_estados,
        c_cs154.inverso_simbolos,
    )
    opciones_dd.append(ft.dropdown.Option("slide_cs154_ab", presets["slide_cs154_ab"][0]))

    m_hop = construir_mt_hopcroft_0n1n()
    c_hop = codificar_esquema_p9(m_hop, "0011")
    presets["slide_hopcroft_0011"] = (
        "Diapositiva 223 — Hopcroft 0ⁿ1ⁿ con w=0011 (212 símbolos → A)",
        c_hop.codigo_completo,
        c_hop.inverso_estados,
        c_hop.inverso_simbolos,
    )
    opciones_dd.append(ft.dropdown.Option("slide_hopcroft_0011", presets["slide_hopcroft_0011"][0]))

    # Presets mal formados para probar 3.1
    presets["malformado_campos"] = (
        "Error demo — Regla con solo 4 campos (falta movimiento)",
        "11D101101011F1",
        None,
        None,
    )
    opciones_dd.append(ft.dropdown.Option("malformado_campos", presets["malformado_campos"][0]))

    presets["malformado_caracter"] = (
        "Error demo — Carácter inválido 'X' en la cadena ⟨M, w⟩",
        "11D10110101101XF1",
        None,
        None,
    )
    opciones_dd.append(ft.dropdown.Option("malformado_caracter", presets["malformado_caracter"][0]))

    estado: dict[str, object] = {
        "mtu": mtu_inicial,
        "dec": None,
        "ctrl": None,
        "inv_est": presets["caso_09"][2],
        "inv_sym": presets["caso_09"][3],
        "codigo_preset": presets["caso_09"][1],
    }

    # --- 3.1 Controles de decodificación ---
    dd_casos_p9 = ft.Dropdown(
        label="Casos precargados (18 casos Ej. 2, diapositivas y demos de error)",
        width=470 if not modo_compacto else 310,
        value="caso_09",  # M2 0*1* con w=0011 (usa S=111)
        options=opciones_dd,
    )
    tf_codigo_p9 = ft.TextField(
        label="Codificación ⟨M, w⟩ como una sola cadena (formato: [w] D<reglas> F[<finales>])",
        value=presets["caso_09"][1],
        multiline=True,
        min_lines=2,
        max_lines=5,
        width=920 if not modo_compacto else 310,
        text_style=ft.TextStyle(font_family="Consolas", size=11),
    )
    txt_estado_dec = ft.Text(size=12, weight=ft.FontWeight.BOLD, color="#1e3a8a", selectable=True)
    md_tabla_dec = ft.Markdown(
        value="",
        selectable=True,
        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
    )
    lienzo_dec_p9 = LienzoAutomataFlet(
        titulo="Diagrama de M reconstruida desde ⟨M, w⟩ (Lienzo P5)",
        ancho=ancho_lienzo,
        alto=alto_lienzo,
    )

    # --- 3.2 Controles de importación y simulación de la MTU .jff ---
    tf_ruta_mtu = ft.TextField(
        label="Archivo .jff de la MTU (1 cinta por bloques o multicinta)",
        value="automatas/practica9/mtu_universal_jflap71.jff",
        width=390 if not modo_compacto else 290,
    )
    txt_info_mtu = ft.Text(size=12, color="#0f766e", weight=ft.FontWeight.W_600, selectable=True)
    tf_limite_mtu = ft.TextField(
        label="Límite pasos MTU",
        value=str(LIMITE_PASOS_MTU_DEFECTO),
        width=145,
    )
    tf_limite_mt = ft.TextField(
        label="Límite pasos M directa",
        value=str(LIMITE_PASOS_DEFECTO),
        width=155,
    )
    badge_ver_mtu = ft.Container(
        padding=ft.Padding.symmetric(horizontal=10, vertical=6),
        border_radius=ft.BorderRadius.all(6),
        bgcolor="#dbeafe",
        content=ft.Text("EN PROGRESO", size=12, weight=ft.FontWeight.BOLD, color="#1e40af"),
    )
    txt_paso_mtu = ft.Text(size=12, weight=ft.FontWeight.W_600, color="#0f172a", selectable=True)
    col_cintas_mtu = ft.Column(spacing=6)
    txt_comparacion_p9 = ft.Text(size=12, weight=ft.FontWeight.BOLD, color="#166534", selectable=True)
    tf_traza_mtu = ft.TextField(
        label="Traza paso a paso de la MTU importada (.jff)",
        multiline=True,
        read_only=True,
        min_lines=5,
        max_lines=10,
        width=940 if not modo_compacto else 310,
        text_style=ft.TextStyle(font_family="Consolas", size=11),
    )

    def _leer_int(tf: ft.TextField, defecto: int) -> int:
        try:
            return max(1, int((tf.value or "").strip()))
        except ValueError:
            return defecto

    def _actualizar_info_mtu() -> None:
        mtu: MaquinaTuringJFLAP = estado["mtu"]  # type: ignore[assignment]
        if mtu.es_bloques:
            txt_info_mtu.value = (
                f"MTU activa: {mtu.nombre_archivo} | {mtu.num_cintas} cinta (Building Blocks: "
                f"{mtu.num_bloques} bloques, {mtu.total_estados_internos} estados internos, "
                f"{mtu.total_transiciones_internas} transiciones)"
            )
        else:
            txt_info_mtu.value = (
                f"MTU activa: {mtu.nombre_archivo} | {mtu.num_cintas} cinta(s) | "
                f"{mtu.total_estados_internos} estados, {mtu.total_transiciones_internas} transiciones"
            )

    def _renderizar_paso_mtu(paso: PasoSimulacionJFLAP, actualizar_ui: bool = True) -> None:
        ctrl: ControladorSimulacionJFLAP = estado["ctrl"]  # type: ignore[assignment]
        fg, bg = _color_veredicto(paso.veredicto_paso)
        etiqueta_v = paso.veredicto_paso
        if ctrl.veredicto_transductor:
            etiqueta_v += f" ({ctrl.veredicto_transductor})"
        badge_ver_mtu.bgcolor = bg
        badge_ver_mtu.content = ft.Text(etiqueta_v, size=12, weight=ft.FontWeight.BOLD, color=fg)

        txt_paso_mtu.value = (
            f"Paso MTU: {paso.numero_paso} (límite {ctrl.limite_pasos}) | "
            f"Bloque #{paso.numero_bloque}: {paso.bloque_actual} | "
            f"Estado actual: {paso.estado_actual} | {paso.operacion_texto}"
        )
        col_cintas_mtu.controls = [
            _renderizar_cinta_widget(vc, "□") for vc in paso.cintas
        ]
        lineas = [
            f"[Paso {p.numero_paso:>6} | Blk {p.numero_bloque:>3} | {p.bloque_actual}:{p.estado_actual}] "
            f"{p.operacion_texto} | C1={p.cintas[0].ventana_texto}"
            for p in ctrl.historial[-150:]
        ]
        tf_traza_mtu.value = "\n".join(lineas)
        if actualizar_ui:
            page.update()

    def _iniciar_ctrl_mtu(actualizar_ui: bool = True) -> None:
        mtu: MaquinaTuringJFLAP = estado["mtu"]  # type: ignore[assignment]
        cod_limpio = "".join((tf_codigo_p9.value or "").split())
        ctrl = ControladorSimulacionJFLAP(
            mtu,
            cod_limpio,
            limite_pasos=_leer_int(tf_limite_mtu, LIMITE_PASOS_MTU_DEFECTO),
        )
        estado["ctrl"] = ctrl
        _renderizar_paso_mtu(ctrl.instantanea(), actualizar_ui=actualizar_ui)

    def on_decodificar(e: ft.ControlEvent | None = None, actualizar_ui: bool = True) -> bool:
        cod_raw = (tf_codigo_p9.value or "").strip()
        cod_limpio = "".join(cod_raw.split())
        usar_inv = cod_limpio == estado.get("codigo_preset")
        inv_est = estado.get("inv_est") if usar_inv else None
        inv_sym = estado.get("inv_sym") if usar_inv else None
        try:
            dec: ResultadoDecodificacionMTUP9 = decodificar_esquema_p9(
                cod_raw,
                mapa_estados_inv=inv_est,  # type: ignore[arg-type]
                mapa_simbolos_inv=inv_sym,  # type: ignore[arg-type]
                nombre="M reconstruida desde ⟨M, w⟩",
            )
            estado["dec"] = dec
            w_vis = "λ" if dec.entrada == "" else dec.entrada
            txt_estado_dec.value = (
                f"Decodificación exitosa: |Q|={len(dec.maquina.estados)}, "
                f"Γ={{{', '.join(dec.maquina.alfabeto_cinta)}}}, "
                f"|δ|={dec.num_reglas}, F={{{', '.join(dec.maquina.aceptacion) or '∅'}}}, "
                f"w='{w_vis}'" + (" (usa movimiento S=111)" if dec.usa_movimiento_s else "")
            )
            txt_estado_dec.color = "#166534"
            md_tabla_dec.value = _tabla_transicion_md(dec.maquina)
            lienzo_dec_p9.cargar_mt(
                dec.maquina,
                titulo=f"M reconstruida (|Q|={len(dec.maquina.estados)}, |δ|={dec.num_reglas}, w='{w_vis}')",
                actualizar_ui=False,
            )
            _iniciar_ctrl_mtu(actualizar_ui=False)
            txt_comparacion_p9.value = (
                "Listo para simular paso a paso o ejecutar la MTU completa y comparar con M directa (Práctica 8)."
            )
            txt_comparacion_p9.color = "#1e3a8a"
            if actualizar_ui:
                page.update()
            return True
        except ErrorCodificacionMTU as ex:
            estado["dec"] = None
            txt_estado_dec.value = f"Codificación mal formada [{ex.segmento}, pos. {ex.posicion}]: {ex}"
            txt_estado_dec.color = "#b91c1c"
            md_tabla_dec.value = f"> **Error de decodificación (posición {ex.posicion}):** {ex}"
            txt_comparacion_p9.value = "Corrija la codificación ⟨M, w⟩ antes de ejecutar la comparación."
            txt_comparacion_p9.color = "#b91c1c"
            if actualizar_ui:
                page.update()
            return False

    def on_seleccionar_preset(e: ft.ControlEvent | None = None) -> None:
        clave = dd_casos_p9.value or "caso_09"
        _, cod, inv_e, inv_s = presets[clave]
        tf_codigo_p9.value = cod
        estado["inv_est"] = inv_e
        estado["inv_sym"] = inv_s
        estado["codigo_preset"] = "".join(cod.split())
        on_decodificar(actualizar_ui=(e is not None))

    def on_importar_mtu(e: ft.ControlEvent) -> None:
        ruta = _resolver_ruta_p9((tf_ruta_mtu.value or "").strip())
        try:
            mtu_nueva = MaquinaTuringJFLAP.cargar_jff(ruta)
            estado["mtu"] = mtu_nueva
            _actualizar_info_mtu()
            _iniciar_ctrl_mtu(actualizar_ui=False)
            txt_comparacion_p9.value = f"MTU '{mtu_nueva.nombre_archivo}' importada correctamente ({mtu_nueva.num_cintas} cinta(s))."
            txt_comparacion_p9.color = "#166534"
        except Exception as ex:
            txt_info_mtu.value = f"Error al importar MTU '{ruta}': {ex}"
            txt_info_mtu.color = "#b91c1c"
        page.update()

    def on_nav_mtu(accion: str) -> None:
        ctrl: ControladorSimulacionJFLAP | None = estado.get("ctrl")  # type: ignore[assignment]
        if ctrl is None or accion == "reiniciar":
            _iniciar_ctrl_mtu(actualizar_ui=True)
            return
        if accion == "atras":
            paso = ctrl.retroceder()
        elif accion == "paso":
            paso = ctrl.avanzar(1)
        elif accion == "bloque":
            paso = ctrl.avanzar_bloque()
        else:
            paso = ctrl.instantanea()
        _renderizar_paso_mtu(paso, actualizar_ui=True)

    def on_ejecutar_y_comparar(e: ft.ControlEvent | None = None, actualizar_ui: bool = True) -> None:
        if not on_decodificar(actualizar_ui=False):
            if actualizar_ui:
                page.update()
            return
        mtu: MaquinaTuringJFLAP = estado["mtu"]  # type: ignore[assignment]
        dec: ResultadoDecodificacionMTUP9 = estado["dec"]  # type: ignore[assignment]
        lim_mt = _leer_int(tf_limite_mt, LIMITE_PASOS_DEFECTO)
        lim_mtu = _leer_int(tf_limite_mtu, LIMITE_PASOS_MTU_DEFECTO)

        comp = simular_y_comparar_p9(
            dec.codigo_completo,
            mtu=mtu,
            limite_pasos_mt=lim_mt,
            limite_pasos_mtu=lim_mtu,
            mapa_estados_inv=dec.inverso_estados,
            mapa_simbolos_inv=dec.inverso_simbolos,
            guardar_traza_mtu=True,
        )
        # Sincronizar vista paso a paso con la corrida completa
        ctrl = ControladorSimulacionJFLAP(mtu, dec.codigo_completo, limite_pasos=lim_mtu)
        ctrl._paso = comp.resultado_mtu.pasos_ejecutados
        ctrl._bloques = comp.resultado_mtu.bloques_ejecutados
        ctrl._veredicto = comp.resultado_mtu.veredicto
        ctrl._veredicto_transductor = comp.resultado_mtu.veredicto_transductor
        if comp.resultado_mtu.traza:
            ctrl._historial = list(comp.resultado_mtu.traza)
        estado["ctrl"] = ctrl
        _renderizar_paso_mtu(ctrl.instantanea(), actualizar_ui=False)

        r_dir = comp.resultado_directo
        r_u = comp.resultado_mtu
        letra_u = f" (Output={r_u.veredicto_transductor})" if r_u.veredicto_transductor else ""
        cinta_dir = r_dir.contenido_final_cinta or "B (vacía)"
        cinta_u_sim = comp.cinta_simulada_extraida or "B (vacía)"
        estado_cong = "CONGRUENCIA EXACTA ✓" if comp.coincide_veredicto else "DISCREPANCIA ✗"
        txt_comparacion_p9.value = (
            f"MTU ({r_u.nombre_archivo}): {r_u.veredicto}{letra_u} en {r_u.pasos_ejecutados} pasos "
            f"({r_u.bloques_ejecutados} bloques) | "
            f"Directa M(w) [Práctica 8]: {r_dir.veredicto} en {r_dir.pasos_ejecutados} pasos "
            f"(estado {r_dir.estado_final}) | "
            f"Cinta directa='{cinta_dir}' vs. MTU='{cinta_u_sim}' | {estado_cong}"
        )
        txt_comparacion_p9.color = "#166534" if comp.coincide_veredicto else "#b91c1c"
        if actualizar_ui:
            page.update()

    dd_casos_p9.on_select = on_seleccionar_preset
    dd_casos_p9.on_change = on_seleccionar_preset

    _actualizar_info_mtu()
    on_decodificar(actualizar_ui=False)
    on_ejecutar_y_comparar(actualizar_ui=False)

    panel_tabla_p9 = ft.Container(
        width=440 if not modo_compacto else 315,
        bgcolor="#f8fafc",
        border=ft.Border.all(1.0, "#cbd5e1"),
        border_radius=ft.BorderRadius.all(10),
        padding=10,
        content=ft.Column(
            spacing=6,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Text(
                    "Tabla de transiciones δ de M reconstruida",
                    size=13,
                    weight=ft.FontWeight.BOLD,
                    color="#0f172a",
                ),
                md_tabla_dec,
            ],
        ),
    )

    zona_dec = (
        ft.Column(
            spacing=10,
            controls=[ft.Row([lienzo_dec_p9.control], scroll=ft.ScrollMode.AUTO), panel_tabla_p9],
        )
        if modo_compacto
        else ft.Row(
            spacing=12,
            vertical_alignment=ft.CrossAxisAlignment.START,
            scroll=ft.ScrollMode.AUTO,
            controls=[lienzo_dec_p9.control, panel_tabla_p9],
        )
    )

    return ft.Container(
        bgcolor="#ffffff",
        border=ft.Border.all(2.2, "#4338ca"),
        border_radius=ft.BorderRadius.all(12),
        padding=14,
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Text(
                    "Práctica 9 — Máquina de Turing Universal (Decodificación ⟨M, w⟩ y Simulación de MTU .jff)",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color="#1e1b4b",
                ),
                ft.Text(
                    "3.1 Decodificación de ⟨M, w⟩ como una sola cadena, tabla δ y diagrama en lienzo P5 (L=1, R=11, S=111)",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#4338ca",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    controls=[
                        dd_casos_p9,
                        ft.OutlinedButton("Cargar caso", on_click=on_seleccionar_preset),
                        ft.ElevatedButton(
                            "Decodificar ⟨M, w⟩ y dibujar M",
                            on_click=lambda e: on_decodificar(e, actualizar_ui=True),
                        ),
                    ],
                ),
                tf_codigo_p9,
                txt_estado_dec,
                zona_dec,
                ft.Divider(),
                ft.Text(
                    "3.2 Simulación paso a paso de la MTU importada (.jff) y comparación con M directa (Práctica 8)",
                    size=13,
                    weight=ft.FontWeight.W_600,
                    color="#4338ca",
                ),
                ft.Row(
                    wrap=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        tf_ruta_mtu,
                        ft.OutlinedButton("Importar MTU .jff", on_click=on_importar_mtu),
                        tf_limite_mtu,
                        tf_limite_mt,
                    ],
                ),
                txt_info_mtu,
                ft.Row(
                    wrap=True,
                    spacing=8,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    controls=[
                        ft.OutlinedButton("Reiniciar MTU", on_click=lambda e: on_nav_mtu("reiniciar")),
                        ft.OutlinedButton("◀ Anterior", on_click=lambda e: on_nav_mtu("atras")),
                        ft.ElevatedButton("Paso atómico ▶ (Step…)", on_click=lambda e: on_nav_mtu("paso")),
                        ft.ElevatedButton(
                            "Siguiente bloque ⏭ (BuildingBlock)",
                            on_click=lambda e: on_nav_mtu("bloque"),
                        ),
                        ft.ElevatedButton(
                            "▶▶ Ejecutar MTU y comparar con M directa",
                            on_click=lambda e: on_ejecutar_y_comparar(e, actualizar_ui=True),
                        ),
                        badge_ver_mtu,
                    ],
                ),
                txt_paso_mtu,
                txt_comparacion_p9,
                col_cintas_mtu,
                tf_traza_mtu,
            ],
        ),
    )
