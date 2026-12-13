"""Módulo `lienzo_flet.py`: Dibujo interactivo de autómatas directamente sobre `flet.canvas.Canvas`.

No utiliza ninguna biblioteca externa de diagramación ni dibujo de grafos: traduce directamente
la escena calculada por `src/visualizacion.py` a primitivas de `flet.canvas` (`Rect`, `Line`,
`Circle`, `Path`, `Text`) dentro de un `GestureDetector` que permite arrastrar y reubicar cada
estado en tiempo real (Práctica 5, Ejercicio 3.1 y 3.2).
"""

from __future__ import annotations

import flet as ft
import flet.canvas as cv

try:
    from automata import AutomataFinito
    from pda import AutomataPila
    from turing import MaquinaTuring
    from visualizacion import (
        ALTO_LIENZO_DEFECTO,
        ANCHO_LIENZO_DEFECTO,
        RADIO_ESTADO_DEFECTO,
        EscenaAutomata,
        EstadoVisualSimulacion,
        calcular_posiciones_iniciales,
        calcular_posiciones_iniciales_mt,
        calcular_posiciones_iniciales_pda,
        construir_escena_automata,
        construir_escena_mt,
        construir_escena_pda,
        encontrar_estado_en_punto,
        mapa_etiquetas_cortas,
        reubicar_estado,
    )
except ImportError:  # pragma: no cover
    from src.automata import AutomataFinito
    from src.pda import AutomataPila
    from src.turing import MaquinaTuring
    from src.visualizacion import (
        ALTO_LIENZO_DEFECTO,
        ANCHO_LIENZO_DEFECTO,
        RADIO_ESTADO_DEFECTO,
        EscenaAutomata,
        EstadoVisualSimulacion,
        calcular_posiciones_iniciales,
        calcular_posiciones_iniciales_mt,
        calcular_posiciones_iniciales_pda,
        construir_escena_automata,
        construir_escena_mt,
        construir_escena_pda,
        encontrar_estado_en_punto,
        mapa_etiquetas_cortas,
        reubicar_estado,
    )


def _extraer_coordenada_evento(evento: object) -> tuple[float, float] | None:
    """Extrae (x, y) locales de un evento de arrastre de Flet 0.86+."""
    pos_local = getattr(evento, "local_position", None)
    if pos_local is not None:
        return (float(pos_local.x), float(pos_local.y))
    lx = getattr(evento, "local_x", None)
    ly = getattr(evento, "local_y", None)
    if lx is not None and ly is not None:
        return (float(lx), float(ly))
    return None


def construir_shapes_flet(
    escena: EscenaAutomata,
    paso_visual: EstadoVisualSimulacion | None = None,
    estado_arrastrado: str | None = None,
) -> list[cv.Shape]:
    """Convierte una `EscenaAutomata` en primitivas nativas de `flet.canvas`."""
    shapes: list[cv.Shape] = []
    w, h = escena.ancho, escena.alto

    # 1. Fondo y rejilla ligera de referencia
    shapes.append(
        cv.Rect(
            x=0,
            y=0,
            width=w,
            height=h,
            paint=ft.Paint(color="#f8fafc", style=ft.PaintingStyle.FILL),
        )
    )
    pintura_rejilla = ft.Paint(color="#e2e8f0", stroke_width=0.7, style=ft.PaintingStyle.STROKE)
    paso_rej = 40
    for gx in range(paso_rej, int(w), paso_rej):
        shapes.append(cv.Line(x1=gx, y1=0, x2=gx, y2=h, paint=pintura_rejilla))
    for gy in range(paso_rej, int(h), paso_rej):
        shapes.append(cv.Line(x1=0, y1=gy, x2=w, y2=gy, paint=pintura_rejilla))

    activos = set(paso_visual.estados_activos) if paso_visual else set()
    aristas_dir = set(paso_visual.aristas_activas) if paso_visual else set()
    aristas_lam = set(paso_visual.aristas_lambda_activas) if paso_visual else set()

    # 2. Flecha del estado inicial q0
    if escena.flecha_inicial is not None:
        fi = escena.flecha_inicial
        paint_ini_linea = ft.Paint(
            color="#0f172a",
            stroke_width=2.4,
            stroke_cap=ft.StrokeCap.ROUND,
            style=ft.PaintingStyle.STROKE,
        )
        paint_ini_punta = ft.Paint(color="#0f172a", style=ft.PaintingStyle.FILL)
        shapes.append(
            cv.Line(
                x1=fi.inicio[0],
                y1=fi.inicio[1],
                x2=fi.fin[0],
                y2=fi.fin[1],
                paint=paint_ini_linea,
            )
        )
        p1, p2, p3 = fi.punta
        shapes.append(
            cv.Path(
                elements=[
                    cv.Path.MoveTo(p1[0], p1[1]),
                    cv.Path.LineTo(p2[0], p2[1]),
                    cv.Path.LineTo(p3[0], p3[1]),
                    cv.Path.Close(),
                ],
                paint=paint_ini_punta,
            )
        )

    # 3. Transiciones (trazos y puntas de flecha primero; pastillas al final)
    etiquetas_aristas: list[tuple[tuple[float, float], str, str, str, str]] = []
    for ar in escena.aristas:
        es_dir = (ar.origen, ar.destino) in aristas_dir
        es_lam = (ar.origen, ar.destino) in aristas_lam
        if es_dir:
            color_ar = "#d97706"  # Ámbar intenso: transición tomada con el símbolo leído
            grosor = 3.2
            fondo_et = "#fef3c7"
            borde_et = "#d97706"
        elif es_lam:
            color_ar = "#7c3aed"  # Violeta: transición λ tomada en la clausura
            grosor = 2.8
            fondo_et = "#ede9fe"
            borde_et = "#7c3aed"
        else:
            color_ar = "#475569"
            grosor = 1.9
            fondo_et = "#ffffff"
            borde_et = "#cbd5e1"

        paint_linea = ft.Paint(
            color=color_ar,
            stroke_width=grosor,
            stroke_cap=ft.StrokeCap.ROUND,
            style=ft.PaintingStyle.STROKE,
        )
        paint_punta = ft.Paint(color=color_ar, style=ft.PaintingStyle.FILL)

        if ar.tipo == "recta":
            shapes.append(
                cv.Line(
                    x1=ar.inicio[0],
                    y1=ar.inicio[1],
                    x2=ar.fin[0],
                    y2=ar.fin[1],
                    paint=paint_linea,
                )
            )
        elif ar.tipo == "curva":
            shapes.append(
                cv.Path(
                    elements=[
                        cv.Path.MoveTo(ar.inicio[0], ar.inicio[1]),
                        cv.Path.QuadraticTo(
                            ar.control1[0],
                            ar.control1[1],
                            ar.fin[0],
                            ar.fin[1],
                        ),
                    ],
                    paint=paint_linea,
                )
            )
        else:
            c2 = ar.control2 or ar.control1
            shapes.append(
                cv.Path(
                    elements=[
                        cv.Path.MoveTo(ar.inicio[0], ar.inicio[1]),
                        cv.Path.CubicTo(
                            ar.control1[0],
                            ar.control1[1],
                            c2[0],
                            c2[1],
                            ar.fin[0],
                            ar.fin[1],
                        ),
                    ],
                    paint=paint_linea,
                )
            )

        p1, p2, p3 = ar.punta_flecha
        shapes.append(
            cv.Path(
                elements=[
                    cv.Path.MoveTo(p1[0], p1[1]),
                    cv.Path.LineTo(p2[0], p2[1]),
                    cv.Path.LineTo(p3[0], p3[1]),
                    cv.Path.Close(),
                ],
                paint=paint_punta,
            )
        )
        etiquetas_aristas.append((ar.pos_etiqueta, ar.etiqueta, color_ar, fondo_et, borde_et))

    # 4. Nodos (estados), doble círculo de aceptación y resaltado de simulación/arrastre
    es_pda_pila_vacia = escena.tipo_automata.endswith("(Pila vacía)")
    for q, nodo in escena.nodos.items():
        esta_activo = q in activos
        esta_arrastrado = q == estado_arrastrado

        if esta_arrastrado:
            shapes.append(
                cv.Circle(
                    x=nodo.x,
                    y=nodo.y,
                    radius=nodo.radio + 8.0,
                    paint=ft.Paint(color="#38bdf8", stroke_width=3.5, style=ft.PaintingStyle.STROKE),
                )
            )

        if esta_activo:
            if (
                paso_visual
                and paso_visual.es_ultimo_paso
                and paso_visual.aceptada
                and (nodo.es_aceptacion or es_pda_pila_vacia)
            ):
                relleno = "#bbf7d0"
                borde = "#15803d"
                halo = "#4ade80"
            elif paso_visual and paso_visual.es_ultimo_paso and not paso_visual.aceptada:
                relleno = "#fecaca"
                borde = "#b91c1c"
                halo = "#f87171"
            else:
                relleno = "#fde68a"
                borde = "#b45309"
                halo = "#fbbf24"
            shapes.append(
                cv.Circle(
                    x=nodo.x,
                    y=nodo.y,
                    radius=nodo.radio + 5.5,
                    paint=ft.Paint(color=halo, stroke_width=4.0, style=ft.PaintingStyle.STROKE),
                )
            )
        else:
            relleno = "#eff6ff" if nodo.es_inicial else "#ffffff"
            borde = "#1d4ed8" if nodo.es_inicial else "#1e293b"

        shapes.append(
            cv.Circle(
                x=nodo.x,
                y=nodo.y,
                radius=nodo.radio,
                paint=ft.Paint(color=relleno, style=ft.PaintingStyle.FILL),
            )
        )
        shapes.append(
            cv.Circle(
                x=nodo.x,
                y=nodo.y,
                radius=nodo.radio,
                paint=ft.Paint(color=borde, stroke_width=2.4, style=ft.PaintingStyle.STROKE),
            )
        )
        if nodo.es_aceptacion:
            shapes.append(
                cv.Circle(
                    x=nodo.x,
                    y=nodo.y,
                    radius=max(4.0, nodo.radio - 5.0),
                    paint=ft.Paint(color=borde, stroke_width=1.8, style=ft.PaintingStyle.STROKE),
                )
            )

        texto_nodo = nodo.etiqueta_corta or q
        base_tam = 12 if nodo.radio >= 22 else (10 if nodo.radio >= 17 else 9)
        tam_txt = base_tam if len(texto_nodo) <= 3 else max(8, base_tam - 2)
        shapes.append(
            cv.Text(
                x=nodo.x,
                y=nodo.y,
                value=texto_nodo,
                alignment=ft.Alignment.CENTER,
                style=ft.TextStyle(
                    size=tam_txt,
                    weight=ft.FontWeight.BOLD,
                    color="#0f172a",
                ),
            )
        )

    # 5. Pastillas de etiquetas al frente para evitar cualquier oclusión (soporta multilínea PDA)
    for (lx, ly), etiqueta, color_ar, fondo_et, borde_et in etiquetas_aristas:
        lineas_et = etiqueta.splitlines() or [etiqueta]
        max_len = max(len(ln) for ln in lineas_et)
        tam_et = 10.5 if len(lineas_et) > 1 else (11 if max_len > 8 else 12)
        ancho_box = max(22.0, min(176.0, max_len * (6.4 if tam_et <= 11 else 7.4) + 12.0))
        alto_linea = 14.0
        alto_box = 19.0 if len(lineas_et) == 1 else len(lineas_et) * alto_linea + 7.0
        shapes.append(
            cv.Rect(
                x=lx - ancho_box / 2.0,
                y=ly - alto_box / 2.0,
                width=ancho_box,
                height=alto_box,
                border_radius=5,
                paint=ft.Paint(color=fondo_et, style=ft.PaintingStyle.FILL),
            )
        )
        shapes.append(
            cv.Rect(
                x=lx - ancho_box / 2.0,
                y=ly - alto_box / 2.0,
                width=ancho_box,
                height=alto_box,
                border_radius=5,
                paint=ft.Paint(color=borde_et, stroke_width=1.0, style=ft.PaintingStyle.STROKE),
            )
        )
        if len(lineas_et) == 1:
            shapes.append(
                cv.Text(
                    x=lx,
                    y=ly,
                    value=lineas_et[0],
                    alignment=ft.Alignment.CENTER,
                    style=ft.TextStyle(
                        size=tam_et,
                        weight=ft.FontWeight.BOLD,
                        color=color_ar,
                    ),
                )
            )
        else:
            y_ini = ly - (len(lineas_et) - 1) * alto_linea / 2.0
            for idx_ln, ln in enumerate(lineas_et):
                shapes.append(
                    cv.Text(
                        x=lx,
                        y=y_ini + idx_ln * alto_linea,
                        value=ln,
                        alignment=ft.Alignment.CENTER,
                        style=ft.TextStyle(
                            size=tam_et,
                            weight=ft.FontWeight.BOLD,
                            color=color_ar,
                        ),
                    )
                )

    return shapes


class LienzoAutomataFlet:
    """Componente visual reutilizable con lienzo Flet interactivo y arrastre de estados."""

    def __init__(
        self,
        titulo: str = "Diagrama de transiciones del autómata",
        ancho: float = ANCHO_LIENZO_DEFECTO,
        alto: float = ALTO_LIENZO_DEFECTO,
        radio: float = RADIO_ESTADO_DEFECTO,
    ) -> None:
        self.titulo_base = titulo
        self.ancho = ancho
        self.alto = alto
        self.radio = radio

        self.automata: AutomataFinito | None = None
        self.pda: AutomataPila | None = None
        self.mt: MaquinaTuring | None = None
        self.posiciones: dict[str, tuple[float, float]] = {}
        self.paso_visual: EstadoVisualSimulacion | None = None
        self.estado_arrastrado: str | None = None
        self.escena_actual: EscenaAutomata | None = None

        ancho_texto = max(220.0, ancho - 190.0)
        self.txt_titulo = ft.Text(
            titulo,
            weight=ft.FontWeight.BOLD,
            size=14,
            color="#0f172a",
            max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
            width=ancho_texto,
        )
        self.txt_meta = ft.Text(
            "Arrastra cualquier estado con el ratón para reubicarlo.",
            size=11,
            color="#475569",
            max_lines=2,
            overflow=ft.TextOverflow.ELLIPSIS,
            width=ancho_texto,
        )
        self.txt_aliases = ft.Text(
            "",
            size=11,
            color="#334155",
            selectable=True,
        )
        self.box_aliases = ft.Container(
            visible=False,
            width=ancho,
            height=68,
            bgcolor="#f8fafc",
            border=ft.Border.all(1.0, "#e2e8f0"),
            border_radius=ft.BorderRadius.all(6),
            padding=6,
            content=ft.Column(
                scroll=ft.ScrollMode.AUTO,
                controls=[self.txt_aliases],
            ),
        )
        self.canvas = cv.Canvas(shapes=[], width=ancho, height=alto)
        self.detector = ft.GestureDetector(
            content=self.canvas,
            mouse_cursor=ft.MouseCursor.GRAB,
            drag_interval=16,
            on_pan_start=self._on_pan_start,
            on_pan_update=self._on_pan_update,
            on_pan_end=self._on_pan_end,
            width=ancho,
            height=alto,
        )
        self.btn_restablecer = ft.OutlinedButton(
            "Restablecer posiciones",
            on_click=self._on_restablecer_click,
        )
        self.control = ft.Container(
            width=ancho + 24,
            border=ft.Border.all(1.5, "#cbd5e1"),
            border_radius=ft.BorderRadius.all(10),
            padding=10,
            bgcolor="#ffffff",
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(spacing=2, controls=[self.txt_titulo, self.txt_meta]),
                            self.btn_restablecer,
                        ],
                    ),
                    ft.Container(
                        border=ft.Border.all(1.0, "#cbd5e1"),
                        border_radius=ft.BorderRadius.all(8),
                        clip_behavior=ft.ClipBehavior.HARD_EDGE,
                        width=ancho,
                        height=alto,
                        content=self.detector,
                    ),
                    self.box_aliases,
                ],
            ),
        )

    def cargar_automata(
        self,
        automata: AutomataFinito,
        titulo: str | None = None,
        paso_visual: EstadoVisualSimulacion | None = None,
        conservar_posiciones: bool = False,
        actualizar_ui: bool = False,
    ) -> EscenaAutomata:
        """Carga un autómata, calcula su posicionamiento inicial propio y dibuja el lienzo."""
        if titulo is not None:
            self.titulo_base = titulo
        mismo_conjunto = (
            conservar_posiciones
            and self.automata is not None
            and set(self.posiciones.keys()) == set(automata.estados)
        )
        self.automata = automata
        self.pda = None
        self.mt = None
        self.paso_visual = paso_visual
        self.estado_arrastrado = None
        if not mismo_conjunto:
            self.posiciones = calcular_posiciones_iniciales(
                automata,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
        self.txt_titulo.value = self.titulo_base
        escena = self.redibujar(actualizar_ui=False)
        q0_lbl = escena.nodos[automata.inicial].etiqueta_corta if automata.inicial in escena.nodos else automata.inicial
        f_lbls = [escena.nodos[q].etiqueta_corta if q in escena.nodos else q for q in automata.aceptacion]
        self.txt_meta.value = (
            f"Tipo: {automata.tipo} | |Q|={len(automata.estados)} | "
            f"q0={q0_lbl} | F={{{', '.join(f_lbls)}}} — Arrastra para reubicar."
        )
        aliases = mapa_etiquetas_cortas(escena)
        if aliases:
            self.txt_aliases.value = "Referencias de estados: " + "  |  ".join(
                f"{corto} = {completo}" for corto, completo in aliases
            )
            self.box_aliases.height = 42 if len(aliases) <= 3 else 72
            self.box_aliases.visible = True
        else:
            self.txt_aliases.value = ""
            self.box_aliases.visible = False

        if actualizar_ui:
            try:
                self.canvas.update()
                self.txt_titulo.update()
                self.txt_meta.update()
                self.box_aliases.update()
            except RuntimeError:
                pass
        return escena

    def cargar_pda(
        self,
        pda: AutomataPila,
        titulo: str | None = None,
        paso_visual: EstadoVisualSimulacion | None = None,
        conservar_posiciones: bool = False,
        actualizar_ui: bool = False,
    ) -> EscenaAutomata:
        """Carga un Autómata de Pila en el mismo lienzo de la Práctica 5 y dibuja sus transiciones."""
        if titulo is not None:
            self.titulo_base = titulo
        mismo_conjunto = (
            conservar_posiciones
            and self.pda is not None
            and set(self.posiciones.keys()) == set(pda.estados)
        )
        self.pda = pda
        self.automata = None
        self.mt = None
        self.paso_visual = paso_visual
        self.estado_arrastrado = None
        if not mismo_conjunto:
            self.posiciones = calcular_posiciones_iniciales_pda(
                pda,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
        self.txt_titulo.value = self.titulo_base
        escena = self.redibujar(actualizar_ui=False)
        f_txt = "{" + ", ".join(pda.aceptacion) + "}" if pda.aceptacion else "∅"
        self.txt_meta.value = (
            f"Tipo: {pda.tipo} | |Q|={len(pda.estados)} | q0={pda.inicial} | "
            f"Z0={pda.simbolo_inicial_pila or 'λ'} | F={f_txt} — Arrastra para reubicar."
        )
        self.txt_aliases.value = ""
        self.box_aliases.visible = False
        if actualizar_ui:
            try:
                self.canvas.update()
                self.txt_titulo.update()
                self.txt_meta.update()
                self.box_aliases.update()
            except RuntimeError:
                pass
        return escena

    def cargar_mt(
        self,
        mt: MaquinaTuring,
        titulo: str | None = None,
        paso_visual: EstadoVisualSimulacion | None = None,
        conservar_posiciones: bool = False,
        actualizar_ui: bool = False,
    ) -> EscenaAutomata:
        """Carga una Máquina de Turing en el lienzo de la Práctica 5 y dibuja sus transiciones."""
        if titulo is not None:
            self.titulo_base = titulo
        mismo_conjunto = (
            conservar_posiciones
            and self.mt is not None
            and set(self.posiciones.keys()) == set(mt.estados)
        )
        self.mt = mt
        self.automata = None
        self.pda = None
        self.paso_visual = paso_visual
        self.estado_arrastrado = None
        if not mismo_conjunto:
            self.posiciones = calcular_posiciones_iniciales_mt(
                mt,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
        self.txt_titulo.value = self.titulo_base
        escena = self.redibujar(actualizar_ui=False)
        f_txt = "{" + ", ".join(mt.aceptacion) + "}" if mt.aceptacion else "∅"
        self.txt_meta.value = (
            f"Tipo: {mt.tipo} | |Q|={len(mt.estados)} | q0={mt.inicial} | "
            f"B={mt.simbolo_blanco} | F={f_txt} — Arrastra para reubicar."
        )
        self.txt_aliases.value = ""
        self.box_aliases.visible = False
        if actualizar_ui:
            try:
                self.canvas.update()
                self.txt_titulo.update()
                self.txt_meta.update()
                self.box_aliases.update()
            except RuntimeError:
                pass
        return escena

    def actualizar_paso_visual(
        self,
        paso_visual: EstadoVisualSimulacion | None,
        actualizar_ui: bool = True,
    ) -> EscenaAutomata | None:
        """Actualiza el resaltado del paso de simulación sin perder las posiciones arrastradas."""
        self.paso_visual = paso_visual
        if self.automata is None and self.pda is None and self.mt is None:
            return None
        return self.redibujar(actualizar_ui=actualizar_ui)

    def restablecer_posiciones(self, actualizar_ui: bool = True) -> EscenaAutomata | None:
        """Recalcula las posiciones iniciales con el algoritmo propio y redibuja."""
        if self.mt is not None:
            self.posiciones = calcular_posiciones_iniciales_mt(
                self.mt,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
            self.estado_arrastrado = None
            return self.redibujar(actualizar_ui=actualizar_ui)
        if self.pda is not None:
            self.posiciones = calcular_posiciones_iniciales_pda(
                self.pda,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
            self.estado_arrastrado = None
            return self.redibujar(actualizar_ui=actualizar_ui)
        if self.automata is None:
            return None
        self.posiciones = calcular_posiciones_iniciales(
            self.automata,
            ancho=self.ancho,
            alto=self.alto,
            radio=self.radio,
        )
        self.estado_arrastrado = None
        return self.redibujar(actualizar_ui=actualizar_ui)

    def redibujar(self, actualizar_ui: bool = True) -> EscenaAutomata:
        """Reconstruye las figuras de `flet.canvas.Canvas` desde la escena geométrica."""
        if self.mt is not None:
            escena = construir_escena_mt(
                self.mt,
                posiciones=self.posiciones,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
        elif self.pda is not None:
            escena = construir_escena_pda(
                self.pda,
                posiciones=self.posiciones,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
        else:
            assert self.automata is not None
            escena = construir_escena_automata(
                self.automata,
                posiciones=self.posiciones,
                ancho=self.ancho,
                alto=self.alto,
                radio=self.radio,
            )
        self.escena_actual = escena
        self.canvas.shapes = construir_shapes_flet(
            escena,
            paso_visual=self.paso_visual,
            estado_arrastrado=self.estado_arrastrado,
        )
        if actualizar_ui:
            try:
                self.canvas.update()
                self.txt_meta.update()
            except RuntimeError:
                pass
        return escena

    def _on_restablecer_click(self, e: ft.ControlEvent) -> None:
        self.restablecer_posiciones(actualizar_ui=True)

    def _on_pan_start(self, e: ft.DragStartEvent) -> None:
        if (self.automata is None and self.pda is None and self.mt is None) or self.escena_actual is None:
            return
        coords = _extraer_coordenada_evento(e)
        if coords is None:
            return
        px, py = coords
        encontrado = encontrar_estado_en_punto(
            self.posiciones,
            px,
            py,
            radio=self.escena_actual.radio_estado,
            tolerancia=10.0,
        )
        self.estado_arrastrado = encontrado
        if encontrado is not None:
            self.txt_meta.value = f"Reubicando estado '{encontrado}' en ({px:.0f}, {py:.0f})..."
            self.redibujar(actualizar_ui=True)

    def _on_pan_update(self, e: ft.DragUpdateEvent) -> None:
        if (
            (self.automata is None and self.pda is None and self.mt is None)
            or self.estado_arrastrado is None
            or self.escena_actual is None
        ):
            return
        coords = _extraer_coordenada_evento(e)
        if coords is None:
            return
        px, py = coords
        self.posiciones = reubicar_estado(
            self.posiciones,
            self.estado_arrastrado,
            px,
            py,
            ancho=self.ancho,
            alto=self.alto,
            radio=self.escena_actual.radio_estado,
        )
        nx, ny = self.posiciones[self.estado_arrastrado]
        self.txt_meta.value = f"Reubicando estado '{self.estado_arrastrado}' → ({nx:.0f}, {ny:.0f})"
        self.redibujar(actualizar_ui=True)

    def _on_pan_end(self, e: ft.DragEndEvent) -> None:
        if (self.automata is None and self.pda is None and self.mt is None) or self.estado_arrastrado is None:
            return
        movido = self.estado_arrastrado
        nx, ny = self.posiciones.get(movido, (0.0, 0.0))
        self.estado_arrastrado = None
        if self.mt is not None:
            self.txt_meta.value = (
                f"Estado '{movido}' reubicado en ({nx:.0f}, {ny:.0f}) | "
                f"Tipo: {self.mt.tipo} | |Q|={len(self.mt.estados)}"
            )
        elif self.pda is not None:
            self.txt_meta.value = (
                f"Estado '{movido}' reubicado en ({nx:.0f}, {ny:.0f}) | "
                f"Tipo: {self.pda.tipo} | |Q|={len(self.pda.estados)}"
            )
        elif self.automata is not None:
            self.txt_meta.value = (
                f"Estado '{movido}' reubicado en ({nx:.0f}, {ny:.0f}) | "
                f"Tipo: {self.automata.tipo} | |Q|={len(self.automata.estados)}"
            )
        self.redibujar(actualizar_ui=True)
