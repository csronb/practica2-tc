"""Módulo `pda.py`: Núcleo puro de Autómatas de Pila (PDA) — Práctica 6.

Implementa de forma completamente independiente de la interfaz gráfica (sin Flet ni
bibliotecas externas de grafos):
- Definición formal de un Autómata de Pila M = (Q, Σ, Γ, δ, q0, Z0, F) con criterio de
  aceptación configurable: por estado final (`estado_final`) o por pila vacía (`pila_vacia`).
- Operaciones sobre la pila con convención estándar de JFLAP 7.1 / Hopcroft-Ullman:
  el símbolo más a la izquierda de `apila` queda en el tope de la pila (`pila[0]`).
- Simulación no determinista mediante búsqueda en anchura (BFS) distinguiendo cada
  configuración (descripción instantánea) por la terna `(estado, entrada_pendiente, pila)`,
  procesando transiciones λ sin consumir entrada y protegiendo contra ciclos λ infinitos.
- Controlador paso a paso (`ControladorSimulacionPila`) para avanzar y retroceder por
  transición y explorar ramas alternativas en autómatas no deterministas.
- Importación y exportación en formato nativo `.jff` de JFLAP 7.1 (`<type>pda</type>`)
  y en formato `.json`.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import json
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET


CRITERIO_ESTADO_FINAL = "estado_final"
CRITERIO_PILA_VACIA = "pila_vacia"
CRITERIOS_VALIDOS = (CRITERIO_ESTADO_FINAL, CRITERIO_PILA_VACIA)

SIMBOLO_LAMBDA = "λ"
ALIASES_LAMBDA = {"", "λ", "ε", "epsilon", "lambda", "LAMBDA", "EPSILON"}


def normalizar_simbolo_pda(simbolo: str | None) -> str:
    """Normaliza representaciones de cadena vacía (λ, ε, epsilon, vacío) a `""`."""
    if simbolo is None:
        return ""
    limpio = simbolo.strip()
    if limpio in ALIASES_LAMBDA:
        return ""
    return limpio


def mostrar_simbolo_pda(simbolo: str) -> str:
    """Devuelve `λ` cuando el símbolo es vacío o el propio símbolo en caso contrario."""
    return SIMBOLO_LAMBDA if simbolo == "" else simbolo


def formatear_pila_tope_izq(pila: tuple[str, ...]) -> str:
    """Representa la pila con el tope a la izquierda (convención JFLAP / Hopcroft)."""
    return "".join(pila) if pila else SIMBOLO_LAMBDA


def formatear_pila_tope_der(pila: tuple[str, ...]) -> str:
    """Representa la pila con el tope a la derecha (convención Anexo 1)."""
    return "".join(reversed(pila)) if pila else SIMBOLO_LAMBDA


def clasificar_operacion_pila(desapila: str, apila: str, tokens_desapila: tuple[str, ...], tokens_apila: tuple[str, ...]) -> str:
    """Describe en texto legible la operación efectuada sobre la pila."""
    if not tokens_desapila and not tokens_apila:
        return "nop (sin cambio en pila)"
    if tokens_desapila == tokens_apila:
        return f"nop (mantiene {desapila})"
    if not tokens_desapila and tokens_apila:
        return f"push({apila})"
    if tokens_desapila and not tokens_apila:
        return f"pop({desapila})"
    # Si apila termina exactamente en desapila (ej. pop Z, push AZ -> push(A) sobre Z)
    n_des = len(tokens_desapila)
    if len(tokens_apila) > n_des and tokens_apila[-n_des:] == tokens_desapila:
        agregado = "".join(tokens_apila[:-n_des])
        return f"push({agregado}) sobre {desapila}"
    return f"replace({desapila} → {apila})"


@dataclass(frozen=True)
class TransicionPila:
    """Transición δ(origen, lee, desapila) ∋ (destino, apila) de un Autómata de Pila."""

    origen: str
    lee: str
    desapila: str
    apila: str
    destino: str

    def __post_init__(self) -> None:
        object.__setattr__(self, "origen", self.origen.strip())
        object.__setattr__(self, "destino", self.destino.strip())
        object.__setattr__(self, "lee", normalizar_simbolo_pda(self.lee))
        object.__setattr__(self, "desapila", normalizar_simbolo_pda(self.desapila))
        object.__setattr__(self, "apila", normalizar_simbolo_pda(self.apila))

    @property
    def es_lambda_lectura(self) -> bool:
        """Indica si la transición no consume símbolo de la entrada (transición λ)."""
        return self.lee == ""

    def etiqueta(self) -> str:
        """Formatea la transición en notación estándar `lee, desapila / apila`."""
        return (
            f"{mostrar_simbolo_pda(self.lee)}, "
            f"{mostrar_simbolo_pda(self.desapila)} / "
            f"{mostrar_simbolo_pda(self.apila)}"
        )

    def descripcion_completa(self) -> str:
        """Formatea la transición incluyendo origen y destino."""
        return f"δ({self.origen}, {mostrar_simbolo_pda(self.lee)}, {mostrar_simbolo_pda(self.desapila)}) → ({self.destino}, {mostrar_simbolo_pda(self.apila)})"


@dataclass(frozen=True)
class ConfiguracionPila:
    """Descripción instantánea (estado, índice en la entrada, contenido de pila).

    `pila[0]` es el tope de la pila y `pila[-1]` es el fondo.
    """

    estado: str
    indice_entrada: int
    pila: tuple[str, ...]

    @property
    def tope(self) -> str:
        return self.pila[0] if self.pila else SIMBOLO_LAMBDA

    def entrada_leida(self, cadena: str) -> str:
        return cadena[: self.indice_entrada]

    def entrada_pendiente(self, cadena: str) -> str:
        return cadena[self.indice_entrada :]

    def como_terna(self, cadena: str) -> tuple[str, str, str]:
        """Devuelve `(estado, entrada_pendiente, pila_tope_izq)` con λ si están vacías."""
        pend = self.entrada_pendiente(cadena)
        return (
            self.estado,
            pend if pend else SIMBOLO_LAMBDA,
            formatear_pila_tope_izq(self.pila),
        )


@dataclass(frozen=True)
class PasoSimulacionPila:
    """Instantánea de un paso individual en un recorrido del autómata de pila."""

    indice_paso: int
    estado: str
    entrada_leida: str
    entrada_pendiente: str
    pila: tuple[str, ...]
    tope: str
    transicion_aplicada: TransicionPila | None
    operacion: str
    es_lambda: bool
    es_aceptacion_aqui: bool
    configuraciones_en_nivel: tuple[tuple[str, str, str], ...] = ()

    @property
    def pila_tope_izq(self) -> str:
        return formatear_pila_tope_izq(self.pila)

    @property
    def pila_tope_der(self) -> str:
        return formatear_pila_tope_der(self.pila)

    @property
    def entrada_pendiente_texto(self) -> str:
        return self.entrada_pendiente if self.entrada_pendiente else SIMBOLO_LAMBDA

    @property
    def entrada_leida_texto(self) -> str:
        return self.entrada_leida if self.entrada_leida else SIMBOLO_LAMBDA

    def descripcion_instantanea(self) -> str:
        """Devuelve la descripción instantánea `(q, w_pend, γ)`."""
        return f"({self.estado}, {self.entrada_pendiente_texto}, {self.pila_tope_izq})"


@dataclass
class RecorridoPila:
    """Un recorrido concreto (secuencia de pasos desde la configuración inicial)."""

    id_recorrido: int
    pasos: list[PasoSimulacionPila]
    aceptada: bool
    motivo: str
    es_parcial_por_limite: bool = False

    @property
    def longitud_transiciones(self) -> int:
        return max(0, len(self.pasos) - 1)


@dataclass
class ResultadoSimulacionPila:
    """Resultado completo de simular una cadena en un Autómata de Pila."""

    cadena: str
    aceptada: bool
    criterio_aceptacion: str
    recorrido_principal: RecorridoPila
    recorridos_alternativos: list[RecorridoPila] = field(default_factory=list)
    configuraciones_visitadas: list[tuple[str, str, str]] = field(default_factory=list)
    hubo_no_determinismo: bool = False
    pasos_explorados: int = 0
    limite_alcanzado: bool = False
    resumen: str = ""

    def todos_los_recorridos(self) -> list[RecorridoPila]:
        """Devuelve el recorrido principal seguido de los alternativos registrados."""
        return [self.recorrido_principal, *self.recorridos_alternativos]


@dataclass
class ControladorSimulacionPila:
    """Controlador puro para navegar hacia adelante y hacia atrás por transición en un PDA."""

    pda: "AutomataPila"
    resultado: ResultadoSimulacionPila
    indice_recorrido: int = 0
    indice_paso: int = 0

    def recorrido_actual(self) -> RecorridoPila:
        recorridos = self.resultado.todos_los_recorridos()
        idx = max(0, min(self.indice_recorrido, len(recorridos) - 1))
        return recorridos[idx]

    def total_pasos(self) -> int:
        return len(self.recorrido_actual().pasos)

    def paso_actual(self) -> PasoSimulacionPila:
        pasos = self.recorrido_actual().pasos
        idx = max(0, min(self.indice_paso, len(pasos) - 1))
        return pasos[idx]

    def puede_retroceder(self) -> bool:
        return self.indice_paso > 0

    def puede_avanzar(self) -> bool:
        return self.indice_paso < self.total_pasos() - 1

    def avanzar(self) -> PasoSimulacionPila:
        if self.puede_avanzar():
            self.indice_paso += 1
        return self.paso_actual()

    def retroceder(self) -> PasoSimulacionPila:
        if self.puede_retroceder():
            self.indice_paso -= 1
        return self.paso_actual()

    def ir_inicio(self) -> PasoSimulacionPila:
        self.indice_paso = 0
        return self.paso_actual()

    def ir_final(self) -> PasoSimulacionPila:
        self.indice_paso = max(0, self.total_pasos() - 1)
        return self.paso_actual()

    def ir_a(self, indice: int) -> PasoSimulacionPila:
        self.indice_paso = max(0, min(indice, self.total_pasos() - 1))
        return self.paso_actual()

    def seleccionar_recorrido(self, indice_recorrido: int) -> PasoSimulacionPila:
        total = len(self.resultado.todos_los_recorridos())
        self.indice_recorrido = max(0, min(indice_recorrido, total - 1))
        self.indice_paso = 0
        return self.paso_actual()


class AutomataPila:
    """Representa un Autómata de Pila M = (Q, Σ, Γ, δ, q0, Z0, F) con criterio configurable."""

    def __init__(
        self,
        estados: list[str],
        alfabeto_entrada: list[str],
        alfabeto_pila: list[str],
        inicial: str,
        simbolo_inicial_pila: str = "Z",
        aceptacion: list[str] | None = None,
        transiciones: list[TransicionPila] | None = None,
        criterio_aceptacion: str = CRITERIO_ESTADO_FINAL,
        coordenadas: dict[str, tuple[float, float]] | None = None,
        nombre: str = "",
        descripcion: str = "",
    ) -> None:
        if criterio_aceptacion not in CRITERIOS_VALIDOS:
            raise ValueError(
                f"Criterio de aceptación inválido: '{criterio_aceptacion}'. "
                f"Use uno de {CRITERIOS_VALIDOS}."
            )

        self.estados: list[str] = list(dict.fromkeys(e.strip() for e in estados if e.strip()))
        self.inicial: str = inicial.strip()
        if self.inicial and self.inicial not in self.estados:
            self.estados.insert(0, self.inicial)
        if not self.estados:
            raise ValueError("El autómata de pila debe tener al menos un estado.")
        if not self.inicial:
            self.inicial = self.estados[0]

        self.simbolo_inicial_pila: str = normalizar_simbolo_pda(simbolo_inicial_pila)
        self.criterio_aceptacion: str = criterio_aceptacion
        self.aceptacion: list[str] = list(
            dict.fromkeys(e.strip() for e in (aceptacion or []) if e.strip() in self.estados)
        )
        self.transiciones: list[TransicionPila] = []
        vistos_tr: set[TransicionPila] = set()
        for tr in transiciones or []:
            if tr.origen not in self.estados:
                self.estados.append(tr.origen)
            if tr.destino not in self.estados:
                self.estados.append(tr.destino)
            if tr not in vistos_tr:
                vistos_tr.add(tr)
                self.transiciones.append(tr)

        alf_ent = list(dict.fromkeys(s.strip() for s in alfabeto_entrada if normalizar_simbolo_pda(s) != ""))
        for tr in self.transiciones:
            if tr.lee and tr.lee not in alf_ent:
                alf_ent.append(tr.lee)
        self.alfabeto_entrada: list[str] = alf_ent

        alf_pila = list(dict.fromkeys(s.strip() for s in alfabeto_pila if normalizar_simbolo_pda(s) != ""))
        if self.simbolo_inicial_pila and self.simbolo_inicial_pila not in alf_pila:
            alf_pila.insert(0, self.simbolo_inicial_pila)
        self._tokens_pila_ordenados: list[str] = sorted(alf_pila, key=len, reverse=True)
        for tr in self.transiciones:
            for cad in (tr.desapila, tr.apila):
                for tok in self.tokenizar_pila(cad):
                    if tok not in alf_pila:
                        alf_pila.append(tok)
        self.alfabeto_pila: list[str] = alf_pila
        self._tokens_pila_ordenados = sorted(self.alfabeto_pila, key=len, reverse=True)

        self.coordenadas: dict[str, tuple[float, float]] = dict(coordenadas or {})
        self.nombre: str = nombre
        self.descripcion: str = descripcion

        # Índice rápido de transiciones salientes por estado
        self._por_estado: dict[str, list[TransicionPila]] = {q: [] for q in self.estados}
        for tr in self.transiciones:
            self._por_estado.setdefault(tr.origen, []).append(tr)

    @property
    def tipo(self) -> str:
        """Etiqueta legible del tipo de autómata y su criterio de aceptación."""
        sufijo = "Estado final" if self.criterio_aceptacion == CRITERIO_ESTADO_FINAL else "Pila vacía"
        return f"PDA ({sufijo})"

    @property
    def es_determinista(self) -> bool:
        """Verifica si el PDA cumple las condiciones de determinismo."""
        for q, salientes in self._por_estado.items():
            for i in range(len(salientes)):
                t1 = salientes[i]
                for j in range(i + 1, len(salientes)):
                    t2 = salientes[j]
                    # Conflicto si compiten en lectura (mismo símbolo o uno es λ)
                    conflicto_lectura = t1.lee == t2.lee or t1.lee == "" or t2.lee == ""
                    if not conflicto_lectura:
                        continue
                    # Conflicto si compiten en tope de pila (mismo desapila o uno es λ)
                    conflicto_pila = (
                        t1.desapila == t2.desapila
                        or t1.desapila == ""
                        or t2.desapila == ""
                    )
                    if conflicto_pila:
                        return False
        return True

    def tokenizar_pila(self, texto: str) -> tuple[str, ...]:
        """Divide una cadena de pila en símbolos de `Γ` (soporta símbolos de 1 o más caracteres como `α0`)."""
        limpio = normalizar_simbolo_pda(texto)
        if not limpio:
            return ()
        tokens: list[str] = []
        i = 0
        n = len(limpio)
        ordenados = self._tokens_pila_ordenados
        while i < n:
            emparejado = False
            for sym in ordenados:
                if sym and limpio.startswith(sym, i):
                    tokens.append(sym)
                    i += len(sym)
                    emparejado = True
                    break
            if not emparejado:
                tokens.append(limpio[i])
                i += 1
        return tuple(tokens)

    def es_configuracion_aceptacion(self, config: ConfiguracionPila, cadena: str) -> bool:
        """La aceptación exige consumir TODA la cadena y cumplir el criterio del autómata."""
        if config.indice_entrada != len(cadena):
            return False
        if self.criterio_aceptacion == CRITERIO_ESTADO_FINAL:
            return config.estado in self.aceptacion
        return len(config.pila) == 0

    def transiciones_aplicables(
        self, config: ConfiguracionPila, cadena: str
    ) -> list[tuple[TransicionPila, ConfiguracionPila, str]]:
        """Devuelve todas las `(transición, siguiente_configuración, operación)` aplicables."""
        resultados: list[tuple[TransicionPila, ConfiguracionPila, str]] = []
        restante = cadena[config.indice_entrada :]
        for tr in self._por_estado.get(config.estado, []):
            # 1. Comprobar lectura de entrada (λ no consume entrada)
            if tr.lee == "":
                nuevo_idx = config.indice_entrada
            else:
                if not restante.startswith(tr.lee):
                    continue
                nuevo_idx = config.indice_entrada + len(tr.lee)

            # 2. Comprobar desapilado sobre el tope de la pila
            tokens_des = self.tokenizar_pila(tr.desapila)
            if tokens_des:
                if len(config.pila) < len(tokens_des):
                    continue
                if config.pila[: len(tokens_des)] != tokens_des:
                    continue
                pila_restante = config.pila[len(tokens_des) :]
            else:
                pila_restante = config.pila

            # 3. Apilar (el primer token de `apila` queda en el nuevo tope)
            tokens_ap = self.tokenizar_pila(tr.apila)
            nueva_pila = tokens_ap + pila_restante

            nueva_cfg = ConfiguracionPila(
                estado=tr.destino,
                indice_entrada=nuevo_idx,
                pila=nueva_pila,
            )
            operacion = clasificar_operacion_pila(tr.desapila, tr.apila, tokens_des, tokens_ap)
            resultados.append((tr, nueva_cfg, operacion))
        return resultados

    def simular(
        self,
        cadena: str,
        max_configuraciones: int = 4000,
        max_profundidad: int = 160,
        max_altura_pila: int = 120,
        max_recorridos: int = 8,
    ) -> ResultadoSimulacionPila:
        """Simula `cadena` por BFS distinguiendo configuraciones por `(estado, entrada pendiente, pila)`."""
        cadena_str = str(cadena)
        pila_inicial = self.tokenizar_pila(self.simbolo_inicial_pila) if self.simbolo_inicial_pila else ()
        cfg_inicial = ConfiguracionPila(self.inicial, 0, pila_inicial)

        # Cada nodo en el árbol BFS se identifica por un índice entero para reconstruir cualquier recorrido
        # (cfg, padre_idx, transicion, operacion, profundidad)
        nodos: list[tuple[ConfiguracionPila, int | None, TransicionPila | None, str, int]] = [
            (cfg_inicial, None, None, "Configuración inicial", 0)
        ]
        # Distinguir configuraciones por (estado, indice_entrada, pila) y almacenar profundidad mínima vista
        visitadas_prof: dict[ConfiguracionPila, int] = {cfg_inicial: 0}
        # Configuraciones activas por nivel (profundidad de transición)
        niveles_cfgs: dict[int, list[tuple[str, str, str]]] = {0: [cfg_inicial.como_terna(cadena_str)]}
        niveles_vistos: dict[int, set[tuple[str, str, str]]] = {0: {cfg_inicial.como_terna(cadena_str)}}

        cola: deque[int] = deque([0])
        indices_aceptacion: list[int] = []
        hojas_rechazo: list[int] = []
        hubo_no_determinismo = False
        limite_alcanzado = False
        profundidad_primera_aceptacion: int | None = None

        if self.es_configuracion_aceptacion(cfg_inicial, cadena_str):
            indices_aceptacion.append(0)
            profundidad_primera_aceptacion = 0

        while cola:
            idx_actual = cola.popleft()
            cfg_actual, _padre, _tr_prev, _op_prev, prof = nodos[idx_actual]

            # Si ya aceptamos y exploramos 2 niveles adicionales para capturar ramas alternativas, detenemos
            if (
                profundidad_primera_aceptacion is not None
                and prof > profundidad_primera_aceptacion + 2
                and len(indices_aceptacion) >= 2
            ):
                break
            if (
                profundidad_primera_aceptacion is not None
                and prof > profundidad_primera_aceptacion + 3
            ):
                break

            if prof >= max_profundidad:
                limite_alcanzado = True
                if not self.es_configuracion_aceptacion(cfg_actual, cadena_str):
                    hojas_rechazo.append(idx_actual)
                continue

            aplicables = self.transiciones_aplicables(cfg_actual, cadena_str)
            if len(aplicables) > 1:
                hubo_no_determinismo = True

            genero_hijo = False
            for tr, sig_cfg, operacion in aplicables:
                if len(sig_cfg.pila) > max_altura_pila:
                    limite_alcanzado = True
                    continue

                nueva_prof = prof + 1
                # Distinguir configuraciones por (estado, entrada_pendiente, pila):
                # evitamos re-visitar exactamente la misma configuración en un nivel posterior
                # o en la misma cadena ancestral, permitiendo en el mismo nivel capturar rutas alternativas de aceptación.
                prof_previa = visitadas_prof.get(sig_cfg)
                es_nueva_global = prof_previa is None
                es_misma_prof_acept = (
                    prof_previa == nueva_prof
                    and self.es_configuracion_aceptacion(sig_cfg, cadena_str)
                    and len(indices_aceptacion) < max_recorridos
                )
                if not es_nueva_global and not es_misma_prof_acept:
                    continue

                if len(nodos) >= max_configuraciones:
                    limite_alcanzado = True
                    break

                if es_nueva_global:
                    visitadas_prof[sig_cfg] = nueva_prof

                nuevo_idx = len(nodos)
                nodos.append((sig_cfg, idx_actual, tr, operacion, nueva_prof))
                genero_hijo = True

                terna = sig_cfg.como_terna(cadena_str)
                vistos_n = niveles_vistos.setdefault(nueva_prof, set())
                if terna not in vistos_n:
                    vistos_n.add(terna)
                    niveles_cfgs.setdefault(nueva_prof, []).append(terna)

                if self.es_configuracion_aceptacion(sig_cfg, cadena_str):
                    indices_aceptacion.append(nuevo_idx)
                    if profundidad_primera_aceptacion is None:
                        profundidad_primera_aceptacion = nueva_prof
                else:
                    cola.append(nuevo_idx)

            if not genero_hijo and not self.es_configuracion_aceptacion(cfg_actual, cadena_str):
                hojas_rechazo.append(idx_actual)

        def _reconstruir(idx_fin: int, id_rec: int, aceptada_rec: bool) -> RecorridoPila:
            cadena_indices: list[int] = []
            cur: int | None = idx_fin
            while cur is not None:
                cadena_indices.append(cur)
                cur = nodos[cur][1]
            cadena_indices.reverse()

            pasos: list[PasoSimulacionPila] = []
            for paso_i, nodo_i in enumerate(cadena_indices):
                cfg, _p, tr_ap, op, prof_n = nodos[nodo_i]
                pasos.append(
                    PasoSimulacionPila(
                        indice_paso=paso_i,
                        estado=cfg.estado,
                        entrada_leida=cfg.entrada_leida(cadena_str),
                        entrada_pendiente=cfg.entrada_pendiente(cadena_str),
                        pila=cfg.pila,
                        tope=cfg.tope,
                        transicion_aplicada=tr_ap,
                        operacion=op,
                        es_lambda=(tr_ap.es_lambda_lectura if tr_ap is not None else False),
                        es_aceptacion_aqui=self.es_configuracion_aceptacion(cfg, cadena_str),
                        configuraciones_en_nivel=tuple(niveles_cfgs.get(prof_n, ())),
                    )
                )

            ultimo = pasos[-1]
            if aceptada_rec:
                if self.criterio_aceptacion == CRITERIO_ESTADO_FINAL:
                    motivo = (
                        f"ACEPTADA por estado final: se consumió toda la cadena y se alcanzó "
                        f"el estado de aceptación '{ultimo.estado}' con pila {ultimo.pila_tope_izq}."
                    )
                else:
                    motivo = (
                        f"ACEPTADA por pila vacía: se consumió toda la cadena y la pila quedó "
                        f"vacía (λ) en el estado '{ultimo.estado}'."
                    )
            else:
                if ultimo.entrada_pendiente:
                    motivo = (
                        f"RECHAZADA: la rama se bloqueó en estado '{ultimo.estado}' con entrada "
                        f"pendiente '{ultimo.entrada_pendiente}' y pila {ultimo.pila_tope_izq}."
                    )
                elif self.criterio_aceptacion == CRITERIO_ESTADO_FINAL:
                    motivo = (
                        f"RECHAZADA: se consumió toda la cadena pero '{ultimo.estado}' no es un "
                        f"estado de aceptación (F = {{{', '.join(self.aceptacion)}}})."
                    )
                else:
                    motivo = (
                        f"RECHAZADA: se consumió toda la cadena pero la pila no quedó vacía "
                        f"(contenido residual: {ultimo.pila_tope_izq})."
                    )

            return RecorridoPila(
                id_recorrido=id_rec,
                pasos=pasos,
                aceptada=aceptada_rec,
                motivo=motivo,
                es_parcial_por_limite=limite_alcanzado and not aceptada_rec,
            )

        # Seleccionar recorrido principal y alternativos
        recorridos_ordenados: list[RecorridoPila] = []
        usados_fin: set[int] = set()

        if indices_aceptacion:
            for idx_a in indices_aceptacion[:max_recorridos]:
                recorridos_ordenados.append(
                    _reconstruir(idx_a, len(recorridos_ordenados) + 1, True)
                )
                usados_fin.add(idx_a)

        # Ordenar hojas de rechazo priorizando las que consumieron más entrada y llegaron más lejos
        hojas_ordenadas = sorted(
            [h for h in hojas_rechazo if h not in usados_fin],
            key=lambda i: (nodos[i][0].indice_entrada, nodos[i][4], -len(nodos[i][0].pila)),
            reverse=True,
        )
        # Si no hubo hojas ni aceptación (ej. ciclo acotado), usar el nodo que más entrada consumió
        if not recorridos_ordenados and not hojas_ordenadas:
            mejor_nodo = max(
                range(len(nodos)),
                key=lambda i: (nodos[i][0].indice_entrada, nodos[i][4]),
            )
            hojas_ordenadas = [mejor_nodo]

        for idx_r in hojas_ordenadas:
            if len(recorridos_ordenados) >= max_recorridos:
                break
            recorridos_ordenados.append(
                _reconstruir(idx_r, len(recorridos_ordenados) + 1, False)
            )
            usados_fin.add(idx_r)

        recorrido_principal = recorridos_ordenados[0]
        recorridos_alternativos = recorridos_ordenados[1:]
        aceptada = len(indices_aceptacion) > 0

        todas_ternas = [cfg.como_terna(cadena_str) for cfg in visitadas_prof.keys()]
        etiqueta_crit = (
            "estado final" if self.criterio_aceptacion == CRITERIO_ESTADO_FINAL else "pila vacía"
        )
        cad_mostrar = cadena_str if cadena_str else SIMBOLO_LAMBDA
        if aceptada:
            resumen = (
                f"Cadena '{cad_mostrar}' ACEPTADA (criterio: {etiqueta_crit}) en "
                f"{recorrido_principal.longitud_transiciones} transición(es) | "
                f"Configuraciones distintas exploradas: {len(todas_ternas)}."
            )
        else:
            resumen = (
                f"Cadena '{cad_mostrar}' RECHAZADA (criterio: {etiqueta_crit}) | "
                f"Ningún recorrido consumió toda la cadena cumpliendo el criterio | "
                f"Configuraciones distintas exploradas: {len(todas_ternas)}."
            )

        return ResultadoSimulacionPila(
            cadena=cadena_str,
            aceptada=aceptada,
            criterio_aceptacion=self.criterio_aceptacion,
            recorrido_principal=recorrido_principal,
            recorridos_alternativos=recorridos_alternativos,
            configuraciones_visitadas=todas_ternas,
            hubo_no_determinismo=hubo_no_determinismo,
            pasos_explorados=len(nodos),
            limite_alcanzado=limite_alcanzado,
            resumen=resumen,
        )

    def acepta(self, cadena: str) -> bool:
        """Devuelve True si `cadena` es aceptada por el PDA en al menos un recorrido."""
        return self.simular(cadena).aceptada

    def crear_controlador(self, cadena: str) -> ControladorSimulacionPila:
        """Crea un controlador paso a paso para navegar la simulación de `cadena`."""
        return ControladorSimulacionPila(pda=self, resultado=self.simular(cadena))


# =============================================================================
# PARSEO DE TRANSICIONES EN TEXTO (INTERFAZ INTERACTIVA)
# =============================================================================

_PATRON_FLECHA = re.compile(
    r"^\s*([^,]+?)\s*,\s*([^,]*?)\s*,\s*([^/,]*?)\s*/\s*([^->]*?)\s*(?:->|→)\s*(.+?)\s*$"
)


def parsear_transiciones_pda_texto(texto: str) -> list[TransicionPila]:
    """Parsea líneas de transiciones PDA en formato `origen, lee, desapila / apila -> destino`
    o en formato CSV de 5 campos `origen, lee, desapila, apila, destino`.
    """
    transiciones: list[TransicionPila] = []
    for num_linea, linea_cruda in enumerate(texto.splitlines(), start=1):
        linea = linea_cruda.strip()
        if not linea or linea.startswith("#"):
            continue
        m = _PATRON_FLECHA.match(linea)
        if m:
            origen, lee, desapila, apila, destino = m.groups()
        else:
            partes = [p.strip() for p in linea.split(",")]
            if len(partes) != 5:
                raise ValueError(
                    f"Línea {num_linea}: formato inválido '{linea}'. "
                    "Use 'origen, lee, desapila / apila -> destino' o "
                    "'origen, lee, desapila, apila, destino'."
                )
            origen, lee, desapila, apila, destino = partes
        if not origen or not destino:
            raise ValueError(f"Línea {num_linea}: el estado origen y destino no pueden estar vacíos.")
        transiciones.append(
            TransicionPila(
                origen=origen,
                lee=lee,
                desapila=desapila,
                apila=apila,
                destino=destino,
            )
        )
    return transiciones


def formatear_transiciones_pda_texto(pda: AutomataPila) -> str:
    """Serializa las transiciones de un PDA al formato legible editable línea por línea."""
    lineas: list[str] = []
    for tr in pda.transiciones:
        lineas.append(
            f"{tr.origen}, {mostrar_simbolo_pda(tr.lee)}, "
            f"{mostrar_simbolo_pda(tr.desapila)} / {mostrar_simbolo_pda(tr.apila)} -> {tr.destino}"
        )
    return "\n".join(lineas)


# =============================================================================
# SERIALIZACIÓN JFLAP (.jff) Y JSON (.json)
# =============================================================================

_PATRON_META_COMENTARIO = re.compile(
    r"pda-meta:\s*criterio=(estado_final|pila_vacia)\s*;\s*z0=([^\s;]+)"
)


def exportar_pda_jff_texto(pda: AutomataPila) -> str:
    """Exporta un `AutomataPila` al formato XML `.jff` compatible con JFLAP 7.1 (`<type>pda</type>`)."""
    estructura = ET.Element("structure")
    ET.SubElement(estructura, "type").text = "pda"
    aut_el = ET.SubElement(estructura, "automaton")

    n = len(pda.estados)
    radio = max(100.0, 34.0 * n)
    cx, cy = radio + 90.0, radio + 90.0

    nombre_a_id: dict[str, str] = {}
    for idx, nombre in enumerate(pda.estados):
        st_id = str(idx)
        nombre_a_id[nombre] = st_id
        if nombre in pda.coordenadas:
            x, y = pda.coordenadas[nombre]
        else:
            ang = math.pi + (2.0 * math.pi * idx) / max(1, n)
            x = round(cx + radio * math.cos(ang), 1)
            y = round(cy + radio * math.sin(ang), 1)

        st_el = ET.SubElement(aut_el, "state", id=st_id, name=nombre)
        ET.SubElement(st_el, "x").text = str(x)
        ET.SubElement(st_el, "y").text = str(y)
        if nombre == pda.inicial:
            ET.SubElement(st_el, "initial")
        if nombre in pda.aceptacion:
            ET.SubElement(st_el, "final")

    for tr in pda.transiciones:
        if tr.origen not in nombre_a_id or tr.destino not in nombre_a_id:
            continue
        tr_el = ET.SubElement(aut_el, "transition")
        ET.SubElement(tr_el, "from").text = nombre_a_id[tr.origen]
        ET.SubElement(tr_el, "to").text = nombre_a_id[tr.destino]

        read_el = ET.SubElement(tr_el, "read")
        if tr.lee != "":
            read_el.text = tr.lee

        pop_el = ET.SubElement(tr_el, "pop")
        if tr.desapila != "":
            pop_el.text = tr.desapila

        push_el = ET.SubElement(tr_el, "push")
        if tr.apila != "":
            push_el.text = tr.apila

    ET.indent(estructura, space="  ")
    cuerpo = ET.tostring(estructura, encoding="unicode")
    meta = f"<!-- pda-meta: criterio={pda.criterio_aceptacion}; z0={pda.simbolo_inicial_pila or 'Z'} -->\n"
    return '<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n' + meta + cuerpo + "\n"


def importar_pda_jff_texto(
    contenido: str,
    simbolo_inicial_pila: str | None = None,
    criterio_aceptacion: str | None = None,
    nombre: str = "",
) -> AutomataPila:
    """Importa un `AutomataPila` desde un archivo `.jff` de JFLAP 7.1 (`<type>pda</type>`)."""
    meta_match = _PATRON_META_COMENTARIO.search(contenido)
    criterio_meta = meta_match.group(1) if meta_match else None
    z0_meta = meta_match.group(2) if meta_match else None

    raiz = ET.fromstring(contenido.strip())
    tipo_el = raiz.find("type")
    if tipo_el is None or (tipo_el.text or "").strip().lower() != "pda":
        raise ValueError("El archivo .jff no corresponde a un autómata de pila (<type>pda</type>).")

    aut_el = raiz.find("automaton")
    if aut_el is None:
        raise ValueError("El archivo .jff no contiene el elemento <automaton>.")

    id_a_nombre: dict[str, str] = {}
    estados: list[str] = []
    inicial = ""
    aceptacion: list[str] = []
    coordenadas: dict[str, tuple[float, float]] = {}

    for st_el in aut_el.findall("state"):
        st_id = st_el.attrib.get("id", "")
        st_nombre = st_el.attrib.get("name") or f"q{st_id}"
        id_a_nombre[st_id] = st_nombre
        estados.append(st_nombre)

        x_el = st_el.find("x")
        y_el = st_el.find("y")
        if x_el is not None and y_el is not None and x_el.text and y_el.text:
            try:
                coordenadas[st_nombre] = (float(x_el.text), float(y_el.text))
            except ValueError:
                pass

        if st_el.find("initial") is not None:
            inicial = st_nombre
        if st_el.find("final") is not None:
            aceptacion.append(st_nombre)

    if not inicial and estados:
        inicial = estados[0]

    transiciones: list[TransicionPila] = []
    alfabeto_entrada: list[str] = []
    alfabeto_pila: list[str] = []

    for tr_el in aut_el.findall("transition"):
        from_el = tr_el.find("from")
        to_el = tr_el.find("to")
        if from_el is None or to_el is None or from_el.text is None or to_el.text is None:
            continue
        u = id_a_nombre.get(from_el.text.strip(), from_el.text.strip())
        v = id_a_nombre.get(to_el.text.strip(), to_el.text.strip())

        read_el = tr_el.find("read")
        pop_el = tr_el.find("pop")
        push_el = tr_el.find("push")

        lee = normalizar_simbolo_pda(read_el.text if read_el is not None else "")
        desapila = normalizar_simbolo_pda(pop_el.text if pop_el is not None else "")
        apila = normalizar_simbolo_pda(push_el.text if push_el is not None else "")

        if lee and lee not in alfabeto_entrada:
            alfabeto_entrada.append(lee)

        transiciones.append(
            TransicionPila(origen=u, lee=lee, desapila=desapila, apila=apila, destino=v)
        )

    z0_final = simbolo_inicial_pila if simbolo_inicial_pila is not None else (z0_meta or "Z")
    if z0_final and z0_final not in alfabeto_pila:
        alfabeto_pila.append(z0_final)

    if criterio_aceptacion is not None:
        crit_final = criterio_aceptacion
    elif criterio_meta is not None:
        crit_final = criterio_meta
    else:
        crit_final = CRITERIO_ESTADO_FINAL if aceptacion else CRITERIO_PILA_VACIA

    return AutomataPila(
        estados=estados,
        alfabeto_entrada=alfabeto_entrada,
        alfabeto_pila=alfabeto_pila,
        inicial=inicial,
        simbolo_inicial_pila=z0_final,
        aceptacion=aceptacion,
        transiciones=transiciones,
        criterio_aceptacion=crit_final,
        coordenadas=coordenadas,
        nombre=nombre,
    )


def exportar_pda_json_texto(pda: AutomataPila) -> str:
    """Serializa un `AutomataPila` a JSON con los 7 componentes formales y el criterio."""
    datos = {
        "tipo": "PDA",
        "nombre": pda.nombre,
        "descripcion": pda.descripcion,
        "criterio_aceptacion": pda.criterio_aceptacion,
        "estados": list(pda.estados),
        "alfabeto_entrada": list(pda.alfabeto_entrada),
        "alfabeto_pila": list(pda.alfabeto_pila),
        "inicial": pda.inicial,
        "simbolo_inicial_pila": pda.simbolo_inicial_pila,
        "aceptacion": list(pda.aceptacion),
        "transiciones": [
            {
                "origen": tr.origen,
                "lee": tr.lee,
                "desapila": tr.desapila,
                "apila": tr.apila,
                "destino": tr.destino,
            }
            for tr in pda.transiciones
        ],
    }
    return json.dumps(datos, indent=2, ensure_ascii=False) + "\n"


def importar_pda_json_texto(contenido: str) -> AutomataPila:
    """Importa un `AutomataPila` desde texto JSON."""
    datos = json.loads(contenido)
    transiciones = [
        TransicionPila(
            origen=str(t["origen"]),
            lee=str(t.get("lee", "")),
            desapila=str(t.get("desapila", "")),
            apila=str(t.get("apila", "")),
            destino=str(t["destino"]),
        )
        for t in datos.get("transiciones", [])
    ]
    return AutomataPila(
        estados=[str(e) for e in datos.get("estados", [])],
        alfabeto_entrada=[str(s) for s in datos.get("alfabeto_entrada", [])],
        alfabeto_pila=[str(s) for s in datos.get("alfabeto_pila", [])],
        inicial=str(datos.get("inicial", "")),
        simbolo_inicial_pila=str(datos.get("simbolo_inicial_pila", "Z")),
        aceptacion=[str(e) for e in datos.get("aceptacion", [])],
        transiciones=transiciones,
        criterio_aceptacion=str(datos.get("criterio_aceptacion", CRITERIO_ESTADO_FINAL)),
        nombre=str(datos.get("nombre", "")),
        descripcion=str(datos.get("descripcion", "")),
    )


def cargar_pda(
    ruta: str | Path,
    simbolo_inicial_pila: str | None = None,
    criterio_aceptacion: str | None = None,
) -> AutomataPila:
    """Carga un `AutomataPila` desde un archivo `.jff` o `.json`."""
    p = Path(ruta)
    contenido = p.read_text(encoding="utf-8")
    ext = p.suffix.lower()
    if ext == ".jff":
        return importar_pda_jff_texto(
            contenido,
            simbolo_inicial_pila=simbolo_inicial_pila,
            criterio_aceptacion=criterio_aceptacion,
            nombre=p.stem,
        )
    if ext == ".json":
        pda = importar_pda_json_texto(contenido)
        if simbolo_inicial_pila is not None or criterio_aceptacion is not None:
            return AutomataPila(
                estados=pda.estados,
                alfabeto_entrada=pda.alfabeto_entrada,
                alfabeto_pila=pda.alfabeto_pila,
                inicial=pda.inicial,
                simbolo_inicial_pila=simbolo_inicial_pila or pda.simbolo_inicial_pila,
                aceptacion=pda.aceptacion,
                transiciones=pda.transiciones,
                criterio_aceptacion=criterio_aceptacion or pda.criterio_aceptacion,
                coordenadas=pda.coordenadas,
                nombre=pda.nombre or p.stem,
                descripcion=pda.descripcion,
            )
        return pda
    raise ValueError(f"Formato de autómata de pila no soportado: '{ext}'. Use .jff o .json.")


def guardar_pda(pda: AutomataPila, ruta: str | Path) -> Path:
    """Guarda un `AutomataPila` en `.jff` o `.json` creando carpetas padre si es necesario."""
    p = Path(ruta)
    p.parent.mkdir(parents=True, exist_ok=True)
    ext = p.suffix.lower()
    if ext == ".jff":
        p.write_text(exportar_pda_jff_texto(pda), encoding="utf-8")
    elif ext == ".json":
        p.write_text(exportar_pda_json_texto(pda), encoding="utf-8")
    else:
        raise ValueError(f"Formato no soportado para guardar PDA: '{ext}'. Use .jff o .json.")
    return p
