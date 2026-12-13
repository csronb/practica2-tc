"""Módulo `turing.py`: Núcleo puro de Máquinas de Turing (1 cinta, multicinta y MTU).

Práctica 8 — Teoría de la Computación (ESCOM · IPN).
Mantiene toda la lógica formal, validación, importación/exportación `.jff`, simulación paso a
paso, reporte por lotes y Máquina de Turing Universal (puntaje adicional) completamente
separada de la interfaz gráfica Flet.

Notación seguida: Hopcroft, Motwani y Ullman (2007, caps. 8 y 9):
- Una Máquina de Turing de una cinta es M = (Q, Σ, Γ, δ, q0, B, F) con B ∈ Γ y B ∉ Σ.
- La cabeza comienza sobre el primer símbolo de la entrada (posición 0); la cinta crece
  dinámicamente hacia ambos lados (índices negativos y positivos) conforme la cabeza alcanza
  celdas en blanco.
- Cada paso se representa con su descripción instantánea (ID) X1···X_{i-1} q X_i···Xn.
- Una máquina acepta si se detiene en un estado de aceptación (q ∈ F), rechaza si se detiene
  en un estado q ∉ F y reporta `INCONCLUSO` si alcanza el límite configurable de pasos sin
  detenerse.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import math
from pathlib import Path
import xml.etree.ElementTree as ET


SIMBOLO_BLANCO_DEFECTO = "B"
SIMBOLO_BLANCO_JFLAP = "□"
MOVIMIENTOS_ESTANDAR = ("L", "R")
MOVIMIENTOS_JFLAP = ("L", "R", "S")

VEREDICTO_ACEPTADA = "ACEPTADA"
VEREDICTO_RECHAZADA = "RECHAZADA"
VEREDICTO_INCONCLUSO = "INCONCLUSO"
VEREDICTO_EN_PROGRESO = "EN PROGRESO"

LIMITE_PASOS_DEFECTO = 1000


class ErrorValidacionMT(ValueError):
    """Error de validación formal en la definición o codificación de una Máquina de Turing."""


def mostrar_simbolo_mt(simbolo: str, simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO) -> str:
    """Devuelve representación legible de un símbolo de cinta."""
    if simbolo == "" or simbolo == simbolo_blanco:
        return simbolo_blanco
    return simbolo


@dataclass(frozen=True)
class ReglaCinta:
    """Operación sobre una cinta: símbolo leído, símbolo escrito y dirección de movimiento."""

    lee: str
    escribe: str
    movimiento: str

    def __post_init__(self) -> None:
        mov = self.movimiento.strip().upper()
        if mov not in MOVIMIENTOS_JFLAP:
            raise ErrorValidacionMT(
                f"Dirección de movimiento inválida: {self.movimiento!r}. "
                "Solo se permiten 'L' o 'R' (y 'S' en máquinas importadas de JFLAP)."
            )
        object.__setattr__(self, "lee", self.lee.strip())
        object.__setattr__(self, "escribe", self.escribe.strip())
        object.__setattr__(self, "movimiento", mov)

    def desplazamiento(self) -> int:
        if self.movimiento == "L":
            return -1
        if self.movimiento == "R":
            return 1
        return 0

    def etiqueta(self, simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO) -> str:
        r = mostrar_simbolo_mt(self.lee, simbolo_blanco)
        w = mostrar_simbolo_mt(self.escribe, simbolo_blanco)
        return f"{r} ; {w}, {self.movimiento}"


@dataclass(frozen=True)
class TransicionMT:
    """Transición determinista de una Máquina de Turing de 1 o k cintas."""

    origen: str
    destino: str
    cintas: tuple[ReglaCinta, ...]

    def __post_init__(self) -> None:
        orig = self.origen.strip()
        dest = self.destino.strip()
        if not orig or not dest:
            raise ErrorValidacionMT("Los estados de origen y destino de una transición no pueden ser vacíos.")
        if not self.cintas:
            raise ErrorValidacionMT("Una transición de MT debe especificar al menos una cinta.")
        object.__setattr__(self, "origen", orig)
        object.__setattr__(self, "destino", dest)
        object.__setattr__(self, "cintas", tuple(self.cintas))

    @property
    def num_cintas(self) -> int:
        return len(self.cintas)

    @property
    def lee(self) -> str:
        return self.cintas[0].lee

    @property
    def escribe(self) -> str:
        return self.cintas[0].escribe

    @property
    def movimiento(self) -> str:
        return self.cintas[0].movimiento

    def etiqueta(self, simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO) -> str:
        if len(self.cintas) == 1:
            return self.cintas[0].etiqueta(simbolo_blanco)
        return " | ".join(r.etiqueta(simbolo_blanco) for r in self.cintas)

    def formato_texto(self, simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO) -> str:
        """Formatea la transición en la sintaxis de Práctica 8: `q0, a > q1, X, R`."""
        if len(self.cintas) == 1:
            r = self.cintas[0]
            return (
                f"{self.origen}, {mostrar_simbolo_mt(r.lee, simbolo_blanco)} > "
                f"{self.destino}, {mostrar_simbolo_mt(r.escribe, simbolo_blanco)}, {r.movimiento}"
            )
        leidos = " | ".join(mostrar_simbolo_mt(r.lee, simbolo_blanco) for r in self.cintas)
        escritos = " | ".join(mostrar_simbolo_mt(r.escribe, simbolo_blanco) for r in self.cintas)
        movs = " | ".join(r.movimiento for r in self.cintas)
        return f"{self.origen}, ({leidos}) > {self.destino}, ({escritos}), ({movs})"

    def descripcion_completa(self, simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO) -> str:
        return f"{self.origen} --[{self.etiqueta(simbolo_blanco)}]--> {self.destino}"


@dataclass(frozen=True)
class VistaCinta:
    """Instantánea legible de una cinta infinita bilateral y la posición de su cabeza."""

    indice_cinta: int
    celdas: tuple[tuple[int, str], ...]
    cabeza: int
    min_indice: int
    max_indice: int
    contenido_limpio: str
    ventana_texto: str


@dataclass(frozen=True)
class PasoSimulacionMT:
    """Instantánea completa de un paso de simulación de la Máquina de Turing."""

    numero_paso: int
    estado: str
    cintas: tuple[VistaCinta, ...]
    transicion_aplicada: TransicionMT | None
    descripcion_instantanea: str
    operacion_texto: str
    simbolo_leido: str = ""
    simbolo_escrito: str = ""
    movimiento: str = ""
    veredicto_paso: str = VEREDICTO_EN_PROGRESO


@dataclass
class ResultadoSimulacionMT:
    """Resultado completo de simular una Máquina de Turing sobre una entrada."""

    entradas: tuple[str, ...]
    veredicto: str
    aceptada: bool | None
    detenida: bool
    estado_final: str
    pasos_ejecutados: int
    limite_pasos: int
    cintas_finales: tuple[VistaCinta, ...]
    min_cabeza: int
    max_cabeza: int
    traza: list[PasoSimulacionMT] = field(default_factory=list)
    traza_truncada: bool = False

    @property
    def contenido_final_cinta(self) -> str:
        if not self.cintas_finales:
            return ""
        return self.cintas_finales[0].contenido_limpio

    @property
    def expandio_izquierda(self) -> bool:
        return self.min_cabeza < 0

    @property
    def expandio_derecha(self) -> bool:
        largo_ini = len(self.entradas[0]) if self.entradas else 0
        return self.max_cabeza >= largo_ini

    @property
    def descripciones_instantaneas(self) -> list[str]:
        return [p.descripcion_instantanea for p in self.traza]


@dataclass(frozen=True)
class FilaReporteLoteMT:
    """Resultado de una cadena dentro de la verificación por lotes (Ejercicio 2.3)."""

    cadena: str
    veredicto: str
    pasos: int
    estado_final: str
    contenido_final_cinta: str
    descripcion_final: str


@dataclass(frozen=True)
class ReporteLoteMT:
    """Reporte consolidado de múltiples cadenas evaluadas por una Máquina de Turing."""

    nombre_maquina: str
    limite_pasos: int
    filas: tuple[FilaReporteLoteMT, ...]

    @property
    def total(self) -> int:
        return len(self.filas)

    @property
    def aceptadas(self) -> int:
        return sum(1 for f in self.filas if f.veredicto == VEREDICTO_ACEPTADA)

    @property
    def rechazadas(self) -> int:
        return sum(1 for f in self.filas if f.veredicto == VEREDICTO_RECHAZADA)

    @property
    def inconclusas(self) -> int:
        return sum(1 for f in self.filas if f.veredicto == VEREDICTO_INCONCLUSO)


def _construir_vista_cinta(
    indice_cinta: int,
    cinta: dict[int, str],
    cabeza: int,
    simbolo_blanco: str,
    min_visitado: int,
    max_visitado: int,
    radio_ventana: int = 24,
) -> VistaCinta:
    no_blancos = [pos for pos, val in cinta.items() if val != simbolo_blanco and val != ""]
    if no_blancos:
        min_nb = min(no_blancos)
        max_nb = max(no_blancos)
        contenido = "".join(cinta.get(p, simbolo_blanco) for p in range(min_nb, max_nb + 1))
        min_real = min(min_nb, cabeza, min_visitado)
        max_real = max(max_nb, cabeza, max_visitado)
    else:
        contenido = ""
        min_real = min(cabeza, min_visitado)
        max_real = max(cabeza, max_visitado)

    # Ventana centrada/recortada solo si la cinta es muy extensa, mostrando al menos 1 blanco a cada lado
    ini = max(min_real - 1, cabeza - radio_ventana)
    fin = min(max_real + 1, cabeza + radio_ventana)
    if fin < cabeza + 1:
        fin = cabeza + 1
    if ini > cabeza - 1:
        ini = cabeza - 1

    celdas = tuple((p, cinta.get(p, simbolo_blanco)) for p in range(ini, fin + 1))
    piezas: list[str] = []
    if no_blancos and ini > min(no_blancos):
        piezas.append("…")
    for p, sym in celdas:
        if p == cabeza:
            piezas.append(f"[{sym}]")
        else:
            piezas.append(sym)
    if no_blancos and fin < max(no_blancos):
        piezas.append("…")

    return VistaCinta(
        indice_cinta=indice_cinta,
        celdas=celdas,
        cabeza=cabeza,
        min_indice=min_real,
        max_indice=max_real,
        contenido_limpio=contenido,
        ventana_texto="".join(piezas),
    )


def formatear_descripcion_instantanea(
    estado: str,
    cintas: list[dict[int, str]],
    cabezas: list[int],
    simbolo_blanco: str,
) -> str:
    """Formatea la descripción instantánea en notación de Hopcroft–Motwani–Ullman:
    X1···X_{i-1} q X_i···Xn (y por cinta para máquinas multicinta).
    """

    def _id_una_cinta(cinta: dict[int, str], cab: int) -> str:
        no_blancos = [pos for pos, val in cinta.items() if val != simbolo_blanco and val != ""]
        if no_blancos:
            izq = min(min(no_blancos), cab)
            der = max(max(no_blancos), cab)
        else:
            izq = cab
            der = cab
        parte_izq = "".join(cinta.get(p, simbolo_blanco) for p in range(izq, cab))
        parte_der = "".join(cinta.get(p, simbolo_blanco) for p in range(cab, der + 1))
        if parte_izq:
            return f"{parte_izq} {estado} {parte_der}"
        return f"{estado} {parte_der}"

    if len(cintas) == 1:
        return _id_una_cinta(cintas[0], cabezas[0])
    partes = [f"C{i + 1}: {_id_una_cinta(cintas[i], cabezas[i])}" for i in range(len(cintas))]
    return " | ".join(partes)


class MaquinaTuring:
    """Modelo formal M = (Q, Σ, Γ, δ, q0, B, F) y simulador determinista (1 o k cintas)."""

    def __init__(
        self,
        estados: list[str],
        alfabeto_entrada: list[str],
        alfabeto_cinta: list[str],
        inicial: str,
        aceptacion: list[str],
        transiciones: list[TransicionMT],
        simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO,
        num_cintas: int = 1,
        nombre: str = "",
        permitir_movimiento_s: bool = False,
        posiciones_jff: dict[str, tuple[float, float]] | None = None,
    ) -> None:
        self.simbolo_blanco: str = simbolo_blanco.strip()
        if not self.simbolo_blanco:
            raise ErrorValidacionMT("El símbolo blanco B no puede estar vacío.")

        self.estados: list[str] = list(dict.fromkeys(e.strip() for e in estados if e.strip()))
        self.inicial: str = inicial.strip()
        self.aceptacion: list[str] = list(dict.fromkeys(e.strip() for e in aceptacion if e.strip()))
        self.alfabeto_entrada: list[str] = list(
            dict.fromkeys(s.strip() for s in alfabeto_entrada if s.strip())
        )
        self.alfabeto_cinta: list[str] = list(
            dict.fromkeys(s.strip() for s in alfabeto_cinta if s.strip())
        )
        self.num_cintas: int = max(1, int(num_cintas))
        self.nombre: str = nombre.strip()
        self.permitir_movimiento_s: bool = bool(permitir_movimiento_s)
        self.posiciones_jff: dict[str, tuple[float, float]] = dict(posiciones_jff or {})

        # Normalizar símbolo blanco en transiciones ('' o '□' cuando blanco != '□' en importación)
        trans_norm: list[TransicionMT] = []
        for tr in transiciones:
            reglas_n: list[ReglaCinta] = []
            for r in tr.cintas:
                lee_n = self.simbolo_blanco if r.lee == "" else r.lee
                esc_n = self.simbolo_blanco if r.escribe == "" else r.escribe
                reglas_n.append(ReglaCinta(lee_n, esc_n, r.movimiento))
            trans_norm.append(TransicionMT(tr.origen, tr.destino, tuple(reglas_n)))
        self.transiciones: list[TransicionMT] = trans_norm

        self.validar(permitir_movimiento_s=self.permitir_movimiento_s)
        self.aceptacion_set: set[str] = set(self.aceptacion)
        self._compilar_indice()

    def validar(self, permitir_movimiento_s: bool = False) -> None:
        """Verifica todas las restricciones formales de la tupla M = (Q, Σ, Γ, δ, q0, B, F)."""
        if not self.estados:
            raise ErrorValidacionMT("El conjunto de estados Q no puede estar vacío.")
        estados_set = set(self.estados)

        if not self.inicial or self.inicial not in estados_set:
            raise ErrorValidacionMT(
                f"El estado inicial '{self.inicial}' debe pertenecer al conjunto de estados Q."
            )

        for f in self.aceptacion:
            if f not in estados_set:
                raise ErrorValidacionMT(
                    f"El estado de aceptación '{f}' no pertenece al conjunto de estados Q."
                )

        if self.simbolo_blanco in self.alfabeto_entrada:
            raise ErrorValidacionMT(
                f"El símbolo blanco '{self.simbolo_blanco}' no puede pertenecer al alfabeto de entrada Σ."
            )

        if self.simbolo_blanco not in self.alfabeto_cinta:
            raise ErrorValidacionMT(
                f"El símbolo blanco '{self.simbolo_blanco}' debe pertenecer al alfabeto de cinta Γ."
            )

        cinta_set = set(self.alfabeto_cinta)
        for s in self.alfabeto_entrada:
            if s not in cinta_set:
                raise ErrorValidacionMT(
                    f"El símbolo de entrada '{s}' debe pertenecer también al alfabeto de cinta Γ."
                )

        movs_ok = MOVIMIENTOS_JFLAP if permitir_movimiento_s else MOVIMIENTOS_ESTANDAR
        vistas: set[tuple[str, tuple[str, ...]]] = set()

        for tr in self.transiciones:
            if tr.num_cintas != self.num_cintas:
                raise ErrorValidacionMT(
                    f"La transición {tr.descripcion_completa(self.simbolo_blanco)} tiene "
                    f"{tr.num_cintas} cintas; la máquina espera {self.num_cintas}."
                )
            if tr.origen not in estados_set:
                raise ErrorValidacionMT(
                    f"Estado origen '{tr.origen}' en la transición '{tr.formato_texto(self.simbolo_blanco)}' "
                    "no pertenece a Q."
                )
            if tr.destino not in estados_set:
                raise ErrorValidacionMT(
                    f"Estado destino '{tr.destino}' en la transición '{tr.formato_texto(self.simbolo_blanco)}' "
                    "no pertenece a Q."
                )
            for idx_c, r in enumerate(tr.cintas, 1):
                if r.lee not in cinta_set:
                    raise ErrorValidacionMT(
                        f"Símbolo leído '{r.lee}' (cinta {idx_c}) en '{tr.formato_texto(self.simbolo_blanco)}' "
                        f"no pertenece al alfabeto de cinta Γ = {{{', '.join(self.alfabeto_cinta)}}}."
                    )
                if r.escribe not in cinta_set:
                    raise ErrorValidacionMT(
                        f"Símbolo a escribir '{r.escribe}' (cinta {idx_c}) en "
                        f"'{tr.formato_texto(self.simbolo_blanco)}' no pertenece al alfabeto de cinta Γ."
                    )
                if r.movimiento not in movs_ok:
                    raise ErrorValidacionMT(
                        f"Movimiento '{r.movimiento}' inválido en '{tr.formato_texto(self.simbolo_blanco)}'. "
                        f"Solo se permiten {', '.join(movs_ok)}."
                    )

            clave_det = (tr.origen, tuple(r.lee for r in tr.cintas))
            if clave_det in vistas:
                leidos_txt = ", ".join(clave_det[1])
                raise ErrorValidacionMT(
                    f"Transición duplicada (no determinismo): ya existe una transición para el estado "
                    f"'{tr.origen}' con símbolo de cinta '{leidos_txt}'."
                )
            vistas.add(clave_det)

    def _compilar_indice(self) -> None:
        self._tabla: dict[tuple[str, tuple[str, ...]], TransicionMT] = {
            (tr.origen, tuple(r.lee for r in tr.cintas)): tr for tr in self.transiciones
        }

    @property
    def tipo(self) -> str:
        return "MT" if self.num_cintas == 1 else f"MT-{self.num_cintas}C"

    @property
    def usa_movimiento_s(self) -> bool:
        return any(r.movimiento == "S" for tr in self.transiciones for r in tr.cintas)

    def buscar_transicion(self, estado: str, simbolos: tuple[str, ...]) -> TransicionMT | None:
        return self._tabla.get((estado, simbolos))

    def normalizar_entradas(self, entradas: str | list[str] | tuple[str, ...]) -> tuple[str, ...]:
        if isinstance(entradas, str):
            lista = [entradas] + [""] * (self.num_cintas - 1)
            return tuple(lista[: self.num_cintas])
        lista = list(entradas)
        if len(lista) < self.num_cintas:
            lista.extend([""] * (self.num_cintas - len(lista)))
        return tuple(str(x) for x in lista[: self.num_cintas])

    def validar_cadena_entrada(self, cadena: str) -> None:
        """Verifica que todos los símbolos de una cadena de entrada pertenezcan a Σ."""
        sigma = set(self.alfabeto_entrada)
        for ch in cadena:
            if ch not in sigma:
                sigma_txt = "{" + ", ".join(self.alfabeto_entrada) + "}" if self.alfabeto_entrada else "∅"
                raise ErrorValidacionMT(
                    f"El símbolo '{ch}' de la entrada {cadena!r} no pertenece al alfabeto de entrada Σ = {sigma_txt}."
                )

    def eliminar_movimientos_s(self) -> MaquinaTuring:
        """Convierte una MT de una cinta que usa 'S' en una MT equivalente solo con 'L' y 'R'.

        Para cada transición (p, a) -> (q, b, S):
        - Si q no tiene transiciones salientes (estado de parada), se reemplaza S por R directamente
          sin alterar ni el contenido de la cinta ni la aceptación.
        - En caso contrario, se introduce un estado auxiliar `q_aux` con (p, a) -> (q_aux, b, R)
          y para todo X ∈ Γ: (q_aux, X) -> (q, X, L).
        """
        if self.num_cintas != 1:
            raise ErrorValidacionMT("La eliminación automática de movimiento S aplica a máquinas de una cinta.")
        if not self.usa_movimiento_s:
            return MaquinaTuring(
                estados=list(self.estados),
                alfabeto_entrada=list(self.alfabeto_entrada),
                alfabeto_cinta=list(self.alfabeto_cinta),
                inicial=self.inicial,
                aceptacion=list(self.aceptacion),
                transiciones=list(self.transiciones),
                simbolo_blanco=self.simbolo_blanco,
                num_cintas=1,
                nombre=self.nombre,
                permitir_movimiento_s=False,
            )

        con_salientes = {tr.origen for tr in self.transiciones}
        nuevos_estados = list(self.estados)
        nuevas_trans: list[TransicionMT] = []
        contador_aux = 1

        for tr in self.transiciones:
            r = tr.cintas[0]
            if r.movimiento != "S":
                nuevas_trans.append(tr)
                continue
            if tr.destino not in con_salientes:
                nuevas_trans.append(
                    TransicionMT(tr.origen, tr.destino, (ReglaCinta(r.lee, r.escribe, "R"),))
                )
            else:
                aux = f"q_aux{contador_aux}"
                while aux in nuevos_estados:
                    contador_aux += 1
                    aux = f"q_aux{contador_aux}"
                contador_aux += 1
                nuevos_estados.append(aux)
                nuevas_trans.append(
                    TransicionMT(tr.origen, aux, (ReglaCinta(r.lee, r.escribe, "R"),))
                )
                for sym in self.alfabeto_cinta:
                    nuevas_trans.append(
                        TransicionMT(aux, tr.destino, (ReglaCinta(sym, sym, "L"),))
                    )

        return MaquinaTuring(
            estados=nuevos_estados,
            alfabeto_entrada=list(self.alfabeto_entrada),
            alfabeto_cinta=list(self.alfabeto_cinta),
            inicial=self.inicial,
            aceptacion=list(self.aceptacion),
            transiciones=nuevas_trans,
            simbolo_blanco=self.simbolo_blanco,
            num_cintas=1,
            nombre=f"{self.nombre} (sin S)" if self.nombre else "",
            permitir_movimiento_s=False,
        )

    def simular(
        self,
        entradas: str | list[str] | tuple[str, ...],
        limite_pasos: int = LIMITE_PASOS_DEFECTO,
        guardar_traza: bool = True,
        max_pasos_traza: int = 2000,
    ) -> ResultadoSimulacionMT:
        """Simula la Máquina de Turing respetando estrictamente `limite_pasos`.

        Regla de verificación (Ejercicio 2.3):
        - Se detiene cuando no existe transición para (estado, símbolos leídos).
        - Si se detiene en un estado de aceptación (estado ∈ F) -> `ACEPTADA`.
        - Si se detiene en un estado que no es de aceptación (estado ∉ F) -> `RECHAZADA`.
        - Si alcanza `limite_pasos` sin detenerse -> `INCONCLUSO` (nunca rechazo).
        """
        limite = max(1, int(limite_pasos))
        ents = self.normalizar_entradas(entradas)
        b = self.simbolo_blanco
        cintas: list[dict[int, str]] = [
            {i: ch for i, ch in enumerate(txt) if ch != b} for txt in ents
        ]
        cabezas: list[int] = [0] * self.num_cintas
        min_vis: list[int] = [0] * self.num_cintas
        max_vis: list[int] = [max(0, len(txt) - 1) for txt in ents]
        min_cab_0 = 0
        max_cab_0 = 0

        estado = self.inicial
        pasos = 0
        traza: list[PasoSimulacionMT] = []
        traza_truncada = False

        if guardar_traza:
            vistas_ini = tuple(
                _construir_vista_cinta(i + 1, cintas[i], cabezas[i], b, min_vis[i], max_vis[i])
                for i in range(self.num_cintas)
            )
            id_ini = formatear_descripcion_instantanea(estado, cintas, cabezas, b)
            traza.append(
                PasoSimulacionMT(
                    numero_paso=0,
                    estado=estado,
                    cintas=vistas_ini,
                    transicion_aplicada=None,
                    descripcion_instantanea=id_ini,
                    operacion_texto="Inicio (cabeza en posición 0)",
                    veredicto_paso=VEREDICTO_EN_PROGRESO,
                )
            )

        veredicto = VEREDICTO_INCONCLUSO
        aceptada: bool | None = None
        detenida = False

        while True:
            simbolos = tuple(cintas[i].get(cabezas[i], b) for i in range(self.num_cintas))
            tr = self.buscar_transicion(estado, simbolos)
            if tr is None:
                detenida = True
                if estado in self.aceptacion_set:
                    veredicto = VEREDICTO_ACEPTADA
                    aceptada = True
                else:
                    veredicto = VEREDICTO_RECHAZADA
                    aceptada = False
                if guardar_traza and traza:
                    ult = traza[-1]
                    traza[-1] = PasoSimulacionMT(
                        numero_paso=ult.numero_paso,
                        estado=ult.estado,
                        cintas=ult.cintas,
                        transicion_aplicada=ult.transicion_aplicada,
                        descripcion_instantanea=ult.descripcion_instantanea,
                        operacion_texto=ult.operacion_texto,
                        simbolo_leido=ult.simbolo_leido,
                        simbolo_escrito=ult.simbolo_escrito,
                        movimiento=ult.movimiento,
                        veredicto_paso=veredicto,
                    )
                break

            if pasos >= limite:
                veredicto = VEREDICTO_INCONCLUSO
                aceptada = None
                detenida = False
                if guardar_traza and traza:
                    ult = traza[-1]
                    traza[-1] = PasoSimulacionMT(
                        numero_paso=ult.numero_paso,
                        estado=ult.estado,
                        cintas=ult.cintas,
                        transicion_aplicada=ult.transicion_aplicada,
                        descripcion_instantanea=ult.descripcion_instantanea,
                        operacion_texto=ult.operacion_texto,
                        simbolo_leido=ult.simbolo_leido,
                        simbolo_escrito=ult.simbolo_escrito,
                        movimiento=ult.movimiento,
                        veredicto_paso=VEREDICTO_INCONCLUSO,
                    )
                break

            for i, regla in enumerate(tr.cintas):
                if regla.escribe == b:
                    cintas[i].pop(cabezas[i], None)
                else:
                    cintas[i][cabezas[i]] = regla.escribe
                cabezas[i] += regla.desplazamiento()
                if cabezas[i] < min_vis[i]:
                    min_vis[i] = cabezas[i]
                if cabezas[i] > max_vis[i]:
                    max_vis[i] = cabezas[i]

            if cabezas[0] < min_cab_0:
                min_cab_0 = cabezas[0]
            if cabezas[0] > max_cab_0:
                max_cab_0 = cabezas[0]

            estado = tr.destino
            pasos += 1

            if guardar_traza:
                if len(traza) <= max_pasos_traza:
                    vistas = tuple(
                        _construir_vista_cinta(i + 1, cintas[i], cabezas[i], b, min_vis[i], max_vis[i])
                        for i in range(self.num_cintas)
                    )
                    id_actual = formatear_descripcion_instantanea(estado, cintas, cabezas, b)
                    if self.num_cintas == 1:
                        r0 = tr.cintas[0]
                        op_txt = (
                            f"Leyó '{r0.lee}' → escribió '{r0.escribe}', movió {r0.movimiento} "
                            f"(hacia {tr.destino})"
                        )
                        s_lee, s_esc, s_mov = r0.lee, r0.escribe, r0.movimiento
                    else:
                        s_lee = " | ".join(r.lee for r in tr.cintas)
                        s_esc = " | ".join(r.escribe for r in tr.cintas)
                        s_mov = " | ".join(r.movimiento for r in tr.cintas)
                        op_txt = f"Leyó ({s_lee}) → escribió ({s_esc}), movió ({s_mov})"
                    traza.append(
                        PasoSimulacionMT(
                            numero_paso=pasos,
                            estado=estado,
                            cintas=vistas,
                            transicion_aplicada=tr,
                            descripcion_instantanea=id_actual,
                            operacion_texto=op_txt,
                            simbolo_leido=s_lee,
                            simbolo_escrito=s_esc,
                            movimiento=s_mov,
                            veredicto_paso=VEREDICTO_EN_PROGRESO,
                        )
                    )
                else:
                    traza_truncada = True

        vistas_fin = tuple(
            _construir_vista_cinta(i + 1, cintas[i], cabezas[i], b, min_vis[i], max_vis[i])
            for i in range(self.num_cintas)
        )
        return ResultadoSimulacionMT(
            entradas=ents,
            veredicto=veredicto,
            aceptada=aceptada,
            detenida=detenida,
            estado_final=estado,
            pasos_ejecutados=pasos,
            limite_pasos=limite,
            cintas_finales=vistas_fin,
            min_cabeza=min_cab_0,
            max_cabeza=max_cab_0,
            traza=traza,
            traza_truncada=traza_truncada,
        )

    def evaluar_lote(
        self,
        cadenas: list[str] | tuple[str, ...],
        limite_pasos: int = LIMITE_PASOS_DEFECTO,
    ) -> ReporteLoteMT:
        """Evalúa múltiples cadenas y construye el reporte del Ejercicio 2.3."""
        filas: list[FilaReporteLoteMT] = []
        for cad in cadenas:
            res = self.simular(cad, limite_pasos=limite_pasos, guardar_traza=False)
            id_fin = formatear_descripcion_instantanea(
                res.estado_final,
                [{pos: sym for pos, sym in vc.celdas if sym != self.simbolo_blanco} for vc in res.cintas_finales],
                [vc.cabeza for vc in res.cintas_finales],
                self.simbolo_blanco,
            )
            filas.append(
                FilaReporteLoteMT(
                    cadena=cad,
                    veredicto=res.veredicto,
                    pasos=res.pasos_ejecutados,
                    estado_final=res.estado_final,
                    contenido_final_cinta=res.contenido_final_cinta,
                    descripcion_final=id_fin,
                )
            )
        return ReporteLoteMT(
            nombre_maquina=self.nombre or self.tipo,
            limite_pasos=max(1, int(limite_pasos)),
            filas=tuple(filas),
        )

    def tabla_transicion_matriz(self) -> tuple[list[str], list[tuple[str, list[str]]]]:
        """Devuelve encabezados (símbolos de Γ) y filas (estado, celdas) de δ para 1 cinta."""
        columnas = list(self.alfabeto_cinta)
        filas: list[tuple[str, list[str]]] = []
        for q in self.estados:
            celdas: list[str] = []
            for sym in columnas:
                tr = self.buscar_transicion(q, (sym,))
                if tr is None:
                    celdas.append("—")
                else:
                    r = tr.cintas[0]
                    celdas.append(f"({tr.destino}, {r.escribe}, {r.movimiento})")
            filas.append((q, celdas))
        return columnas, filas


class ControladorSimulacionMT:
    """Controlador interactivo paso a paso (avanzar, retroceder y ejecutar de corrido)."""

    def __init__(
        self,
        maquina: MaquinaTuring,
        entradas: str | list[str] | tuple[str, ...],
        limite_pasos: int = LIMITE_PASOS_DEFECTO,
    ) -> None:
        self.maquina = maquina
        self.entradas = maquina.normalizar_entradas(entradas)
        self.limite_pasos = max(1, int(limite_pasos))
        self.reiniciar()

    def reiniciar(self) -> PasoSimulacionMT:
        b = self.maquina.simbolo_blanco
        self._cintas: list[dict[int, str]] = [
            {i: ch for i, ch in enumerate(txt) if ch != b} for txt in self.entradas
        ]
        self._cabezas: list[int] = [0] * self.maquina.num_cintas
        self._min_vis: list[int] = [0] * self.maquina.num_cintas
        self._max_vis: list[int] = [max(0, len(txt) - 1) for txt in self.entradas]
        self._estado: str = self.maquina.inicial
        self._paso: int = 0
        self._ultima_transicion: TransicionMT | None = None
        self._veredicto: str | None = None
        # Undo guarda (estado_ant, trans_ant, cambios_celdas, min_vis_ant, max_vis_ant)
        self._undo: list[
            tuple[
                str,
                TransicionMT | None,
                tuple[tuple[int, str], ...],
                list[int],
                list[int],
            ]
        ] = []
        paso0 = self._construir_paso("Inicio (cabeza en posición 0)", "", "", "")
        self._historial: list[PasoSimulacionMT] = [paso0]
        return paso0

    @property
    def paso_actual(self) -> int:
        return self._paso

    @property
    def estado_actual(self) -> str:
        return self._estado

    @property
    def veredicto(self) -> str | None:
        return self._veredicto

    @property
    def terminado(self) -> bool:
        return self._veredicto is not None

    @property
    def historial(self) -> list[PasoSimulacionMT]:
        return list(self._historial)

    @property
    def descripciones_instantaneas(self) -> list[str]:
        return [p.descripcion_instantanea for p in self._historial]

    def puede_retroceder(self) -> bool:
        return len(self._undo) > 0

    def _construir_paso(
        self,
        operacion_texto: str,
        simbolo_leido: str,
        simbolo_escrito: str,
        movimiento: str,
    ) -> PasoSimulacionMT:
        b = self.maquina.simbolo_blanco
        vistas = tuple(
            _construir_vista_cinta(
                i + 1, self._cintas[i], self._cabezas[i], b, self._min_vis[i], self._max_vis[i]
            )
            for i in range(self.maquina.num_cintas)
        )
        id_txt = formatear_descripcion_instantanea(self._estado, self._cintas, self._cabezas, b)
        ver = self._veredicto if self._veredicto is not None else VEREDICTO_EN_PROGRESO
        return PasoSimulacionMT(
            numero_paso=self._paso,
            estado=self._estado,
            cintas=vistas,
            transicion_aplicada=self._ultima_transicion,
            descripcion_instantanea=id_txt,
            operacion_texto=operacion_texto,
            simbolo_leido=simbolo_leido,
            simbolo_escrito=simbolo_escrito,
            movimiento=movimiento,
            veredicto_paso=ver,
        )

    def instantanea(self) -> PasoSimulacionMT:
        return self._historial[-1]

    def _ejecutar_un_paso(self) -> bool:
        if self._veredicto is not None:
            return False

        b = self.maquina.simbolo_blanco
        simbolos = tuple(self._cintas[i].get(self._cabezas[i], b) for i in range(self.maquina.num_cintas))
        tr = self.maquina.buscar_transicion(self._estado, simbolos)
        if tr is None:
            self._veredicto = (
                VEREDICTO_ACEPTADA if self._estado in self.maquina.aceptacion_set else VEREDICTO_RECHAZADA
            )
            ult = self._historial[-1]
            self._historial[-1] = PasoSimulacionMT(
                numero_paso=ult.numero_paso,
                estado=ult.estado,
                cintas=ult.cintas,
                transicion_aplicada=ult.transicion_aplicada,
                descripcion_instantanea=ult.descripcion_instantanea,
                operacion_texto=ult.operacion_texto,
                simbolo_leido=ult.simbolo_leido,
                simbolo_escrito=ult.simbolo_escrito,
                movimiento=ult.movimiento,
                veredicto_paso=self._veredicto,
            )
            return False

        if self._paso >= self.limite_pasos:
            self._veredicto = VEREDICTO_INCONCLUSO
            ult = self._historial[-1]
            self._historial[-1] = PasoSimulacionMT(
                numero_paso=ult.numero_paso,
                estado=ult.estado,
                cintas=ult.cintas,
                transicion_aplicada=ult.transicion_aplicada,
                descripcion_instantanea=ult.descripcion_instantanea,
                operacion_texto=ult.operacion_texto,
                simbolo_leido=ult.simbolo_leido,
                simbolo_escrito=ult.simbolo_escrito,
                movimiento=ult.movimiento,
                veredicto_paso=VEREDICTO_INCONCLUSO,
            )
            return False

        cambios = tuple((self._cabezas[i], simbolos[i]) for i in range(self.maquina.num_cintas))
        self._undo.append(
            (self._estado, self._ultima_transicion, cambios, list(self._min_vis), list(self._max_vis))
        )

        for i, regla in enumerate(tr.cintas):
            if regla.escribe == b:
                self._cintas[i].pop(self._cabezas[i], None)
            else:
                self._cintas[i][self._cabezas[i]] = regla.escribe
            self._cabezas[i] += regla.desplazamiento()
            if self._cabezas[i] < self._min_vis[i]:
                self._min_vis[i] = self._cabezas[i]
            if self._cabezas[i] > self._max_vis[i]:
                self._max_vis[i] = self._cabezas[i]

        self._estado = tr.destino
        self._ultima_transicion = tr
        self._paso += 1

        # Verificar si en la nueva configuración ya se detuvo o alcanzó el límite
        siguientes = tuple(self._cintas[i].get(self._cabezas[i], b) for i in range(self.maquina.num_cintas))
        tr_sig = self.maquina.buscar_transicion(self._estado, siguientes)
        if tr_sig is None:
            self._veredicto = (
                VEREDICTO_ACEPTADA if self._estado in self.maquina.aceptacion_set else VEREDICTO_RECHAZADA
            )
        elif self._paso >= self.limite_pasos:
            self._veredicto = VEREDICTO_INCONCLUSO

        if self.maquina.num_cintas == 1:
            r0 = tr.cintas[0]
            op_txt = f"Leyó '{r0.lee}' → escribió '{r0.escribe}', movió {r0.movimiento} (hacia {tr.destino})"
            s_lee, s_esc, s_mov = r0.lee, r0.escribe, r0.movimiento
        else:
            s_lee = " | ".join(r.lee for r in tr.cintas)
            s_esc = " | ".join(r.escribe for r in tr.cintas)
            s_mov = " | ".join(r.movimiento for r in tr.cintas)
            op_txt = f"Leyó ({s_lee}) → escribió ({s_esc}), movió ({s_mov})"

        self._historial.append(self._construir_paso(op_txt, s_lee, s_esc, s_mov))
        return True

    def avanzar(self, pasos: int = 1) -> PasoSimulacionMT:
        n = max(1, int(pasos))
        for _ in range(n):
            if not self._ejecutar_un_paso():
                break
        return self.instantanea()

    def retroceder(self) -> PasoSimulacionMT:
        if not self._undo:
            return self.instantanea()
        b = self.maquina.simbolo_blanco
        estado_ant, tr_ant, cambios, min_ant, max_ant = self._undo.pop()
        for i, (pos_ant, sym_ant) in enumerate(cambios):
            if sym_ant == b:
                self._cintas[i].pop(pos_ant, None)
            else:
                self._cintas[i][pos_ant] = sym_ant
            self._cabezas[i] = pos_ant
        self._min_vis = min_ant
        self._max_vis = max_ant
        self._estado = estado_ant
        self._ultima_transicion = tr_ant
        self._paso = max(0, self._paso - 1)
        self._veredicto = None
        if len(self._historial) > 1:
            self._historial.pop()
        # Asegurar que el paso restaurado vuelva a EN PROGRESO si aún tiene transición
        ult = self._historial[-1]
        if ult.veredicto_paso != VEREDICTO_EN_PROGRESO:
            self._historial[-1] = PasoSimulacionMT(
                numero_paso=ult.numero_paso,
                estado=ult.estado,
                cintas=ult.cintas,
                transicion_aplicada=ult.transicion_aplicada,
                descripcion_instantanea=ult.descripcion_instantanea,
                operacion_texto=ult.operacion_texto,
                simbolo_leido=ult.simbolo_leido,
                simbolo_escrito=ult.simbolo_escrito,
                movimiento=ult.movimiento,
                veredicto_paso=VEREDICTO_EN_PROGRESO,
            )
        return self.instantanea()

    def ejecutar_de_corrido(self) -> PasoSimulacionMT:
        while self._veredicto is None:
            if not self._ejecutar_un_paso():
                break
        return self.instantanea()


# ---------------------------------------------------------------------------
# Parseo y formateo en la sintaxis de Práctica 8 (Ejercicio 2.1)
# ---------------------------------------------------------------------------

def parsear_transiciones_mt_texto(
    texto: str,
    simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO,
    permitir_movimiento_s: bool = False,
) -> list[TransicionMT]:
    """Parsea líneas con el formato `estado_actual, símbolo_cinta > estado_siguiente, símbolo_escribir, dirección`.

    Ejemplo: `q0, a > q1, X, R`
    """
    movs_ok = MOVIMIENTOS_JFLAP if permitir_movimiento_s else MOVIMIENTOS_ESTANDAR
    transiciones: list[TransicionMT] = []
    for num_linea, linea_raw in enumerate(texto.splitlines(), 1):
        linea = linea_raw.strip()
        if not linea or linea.startswith("//"):
            continue
        if ">" not in linea or "->" in linea:
            raise ErrorValidacionMT(
                f"Línea {num_linea}: separador inválido en {linea!r}. "
                "Use '>' con el formato: estado_actual, simbolo_cinta > estado_siguiente, simbolo_escribir, L|R"
            )
        izq, der = linea.split(">", 1)
        partes_izq = [p.strip() for p in izq.split(",")]
        partes_der = [p.strip() for p in der.split(",")]
        if len(partes_izq) != 2 or not partes_izq[0] or not partes_izq[1] or " " in partes_izq[1]:
            raise ErrorValidacionMT(
                f"Línea {num_linea}: lado izquierdo inválido en {linea!r}. "
                "Se esperaba 'estado_actual, símbolo_cinta'."
            )
        if (
            len(partes_der) != 3
            or not partes_der[0]
            or not partes_der[1]
            or not partes_der[2]
            or " " in partes_der[1]
        ):
            raise ErrorValidacionMT(
                f"Línea {num_linea}: lado derecho inválido en {linea!r}. "
                "Se esperaba 'estado_siguiente, símbolo_escribir, dirección'."
            )
        origen, lee = partes_izq
        destino, escribe, mov = partes_der
        mov_u = mov.upper()
        if mov_u not in movs_ok:
            raise ErrorValidacionMT(
                f"Línea {num_linea}: dirección '{mov}' inválida. Use únicamente {' o '.join(movs_ok)}."
            )
        if lee == SIMBOLO_BLANCO_JFLAP and simbolo_blanco != SIMBOLO_BLANCO_JFLAP:
            lee = simbolo_blanco
        if escribe == SIMBOLO_BLANCO_JFLAP and simbolo_blanco != SIMBOLO_BLANCO_JFLAP:
            escribe = simbolo_blanco
        transiciones.append(TransicionMT(origen, destino, (ReglaCinta(lee, escribe, mov_u),)))
    return transiciones


def formatear_transiciones_mt_texto(mt: MaquinaTuring) -> str:
    """Convierte las transiciones de una MT a texto editable en formato Práctica 8."""
    return "\n".join(tr.formato_texto(mt.simbolo_blanco) for tr in mt.transiciones)


def generar_reporte_lote_texto(reporte: ReporteLoteMT) -> str:
    """Genera un reporte tabular en texto plano/Markdown del lote evaluado (Ejercicio 2.3)."""
    lineas = [
        f"Reporte de verificación — {reporte.nombre_maquina}",
        f"Límite de pasos: {reporte.limite_pasos} | Total: {reporte.total} | "
        f"Aceptadas: {reporte.aceptadas} | Rechazadas: {reporte.rechazadas} | "
        f"Inconclusas: {reporte.inconclusas}",
        "-" * 92,
        f"{'Cadena':<18} | {'Resultado':<11} | {'Pasos':>6} | {'Estado':<8} | {'Cinta final'}",
        "-" * 92,
    ]
    for f in reporte.filas:
        cad_m = "λ" if f.cadena == "" else f.cadena
        cinta_m = "B (vacía)" if f.contenido_final_cinta == "" else f.contenido_final_cinta
        lineas.append(
            f"{cad_m:<18} | {f.veredicto:<11} | {f.pasos:>6} | {f.estado_final:<8} | {cinta_m}"
        )
    return "\n".join(lineas)


# ---------------------------------------------------------------------------
# Importación y exportación en formato nativo .jff de JFLAP 7.1
# ---------------------------------------------------------------------------

def _leer_reglas_jff(tr_el: ET.Element, num_cintas: int, simbolo_blanco: str) -> tuple[ReglaCinta, ...]:
    if num_cintas == 1:
        r_el = tr_el.find("read")
        w_el = tr_el.find("write")
        m_el = tr_el.find("move")
        r_txt = simbolo_blanco if (r_el is None or not (r_el.text or "").strip()) else r_el.text.strip()
        w_txt = simbolo_blanco if (w_el is None or not (w_el.text or "").strip()) else w_el.text.strip()
        m_txt = "S" if (m_el is None or not (m_el.text or "").strip()) else m_el.text.strip()
        return (ReglaCinta(r_txt, w_txt, m_txt),)

    reglas: list[ReglaCinta] = []
    for k in range(1, num_cintas + 1):
        ks = str(k)
        r_el = tr_el.find(f"read[@tape='{ks}']")
        w_el = tr_el.find(f"write[@tape='{ks}']")
        m_el = tr_el.find(f"move[@tape='{ks}']")
        r_txt = simbolo_blanco if (r_el is None or not (r_el.text or "").strip()) else r_el.text.strip()
        w_txt = simbolo_blanco if (w_el is None or not (w_el.text or "").strip()) else w_el.text.strip()
        m_txt = "S" if (m_el is None or not (m_el.text or "").strip()) else m_el.text.strip()
        reglas.append(ReglaCinta(r_txt, w_txt, m_txt))
    return tuple(reglas)


def cargar_mt_jff(
    ruta: str | Path,
    simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO,
    alfabeto_entrada: list[str] | None = None,
    alfabeto_cinta: list[str] | None = None,
) -> MaquinaTuring:
    """Importa una Máquina de Turing (1 cinta o multicinta) desde un archivo `.jff` de JFLAP 7.1."""
    path = Path(ruta)
    if not path.exists():
        raise FileNotFoundError(f"No existe el archivo JFLAP: {path}")

    tree = ET.parse(path)
    root = tree.getroot()
    tipo = (root.findtext("type") or "").strip().lower()
    if tipo not in ("turing", "turingbb"):
        raise ErrorValidacionMT(
            f"El archivo '{path.name}' es de tipo '{tipo}', no una Máquina de Turing ('turing')."
        )

    tapes_txt = root.findtext("tapes")
    num_cintas = int(tapes_txt.strip()) if (tapes_txt and tapes_txt.strip().isdigit()) else 1

    aut = root.find("automaton")
    if aut is None:
        raise ErrorValidacionMT(f"El archivo '{path.name}' no contiene el elemento <automaton>.")

    nodos = aut.findall("state") + aut.findall("block")
    if not nodos:
        raise ErrorValidacionMT(f"El archivo '{path.name}' no define ningún estado.")

    id_a_nombre: dict[str, str] = {}
    estados: list[str] = []
    inicial = ""
    aceptacion: list[str] = []
    posiciones: dict[str, tuple[float, float]] = {}

    for nodo in nodos:
        sid = nodo.attrib["id"]
        nombre = (nodo.attrib.get("name") or f"q{sid}").strip()
        id_a_nombre[sid] = nombre
        if nombre not in estados:
            estados.append(nombre)
        if nodo.find("initial") is not None:
            inicial = nombre
        if nodo.find("final") is not None and nombre not in aceptacion:
            aceptacion.append(nombre)
        x_txt = nodo.findtext("x")
        y_txt = nodo.findtext("y")
        if x_txt is not None and y_txt is not None:
            try:
                posiciones[nombre] = (float(x_txt), float(y_txt))
            except ValueError:
                pass

    if not inicial:
        inicial = estados[0]

    transiciones: list[TransicionMT] = []
    simbolos_vistos: list[str] = []
    for tr_el in aut.findall("transition"):
        frm = tr_el.findtext("from")
        to = tr_el.findtext("to")
        if frm is None or to is None:
            continue
        origen = id_a_nombre[frm.strip()]
        destino = id_a_nombre[to.strip()]
        reglas = _leer_reglas_jff(tr_el, num_cintas, simbolo_blanco)
        transiciones.append(TransicionMT(origen, destino, reglas))
        for r in reglas:
            for s in (r.lee, r.escribe):
                if s not in simbolos_vistos:
                    simbolos_vistos.append(s)

    gamma = list(alfabeto_cinta) if alfabeto_cinta is not None else list(simbolos_vistos)
    if simbolo_blanco not in gamma:
        gamma.append(simbolo_blanco)

    if alfabeto_entrada is not None:
        sigma = list(alfabeto_entrada)
    else:
        sigma = [s for s in gamma if s != simbolo_blanco]

    return MaquinaTuring(
        estados=estados,
        alfabeto_entrada=sigma,
        alfabeto_cinta=gamma,
        inicial=inicial,
        aceptacion=aceptacion,
        transiciones=transiciones,
        simbolo_blanco=simbolo_blanco,
        num_cintas=num_cintas,
        nombre=path.stem,
        permitir_movimiento_s=True,
        posiciones_jff=posiciones,
    )


def guardar_mt_jff(mt: MaquinaTuring, ruta: str | Path) -> Path:
    """Exporta una Máquina de Turing (1 cinta o multicinta) en formato `.jff` de JFLAP 7.1."""
    path = Path(ruta)
    path.parent.mkdir(parents=True, exist_ok=True)

    root = ET.Element("structure")
    ET.SubElement(root, "type").text = "turing"
    if mt.num_cintas > 1:
        ET.SubElement(root, "tapes").text = str(mt.num_cintas)
    aut = ET.SubElement(root, "automaton")

    n = max(1, len(mt.estados))
    cx, cy = 320.0, 220.0
    radio_circ = max(130.0, min(260.0, 38.0 * n))
    nombre_a_id: dict[str, str] = {}

    for idx, q in enumerate(mt.estados):
        sid = str(idx)
        nombre_a_id[q] = sid
        st = ET.SubElement(aut, "state", {"id": sid, "name": q})
        if q in mt.posiciones_jff:
            px, py = mt.posiciones_jff[q]
        else:
            ang = 2.0 * math.pi * idx / n - math.pi * 0.75
            px = round(cx + radio_circ * math.cos(ang), 1)
            py = round(cy + radio_circ * math.sin(ang), 1)
        ET.SubElement(st, "x").text = f"{px:.1f}"
        ET.SubElement(st, "y").text = f"{py:.1f}"
        if q == mt.inicial:
            ET.SubElement(st, "initial")
        if q in mt.aceptacion_set:
            ET.SubElement(st, "final")

    b = mt.simbolo_blanco
    for tr in mt.transiciones:
        tr_el = ET.SubElement(aut, "transition")
        ET.SubElement(tr_el, "from").text = nombre_a_id[tr.origen]
        ET.SubElement(tr_el, "to").text = nombre_a_id[tr.destino]
        if mt.num_cintas == 1:
            r = tr.cintas[0]
            r_el = ET.SubElement(tr_el, "read")
            if r.lee != b:
                r_el.text = r.lee
            w_el = ET.SubElement(tr_el, "write")
            if r.escribe != b:
                w_el.text = r.escribe
            ET.SubElement(tr_el, "move").text = r.movimiento
        else:
            for k, r in enumerate(tr.cintas, 1):
                ks = str(k)
                r_el = ET.SubElement(tr_el, "read", {"tape": ks})
                if r.lee != b:
                    r_el.text = r.lee
                w_el = ET.SubElement(tr_el, "write", {"tape": ks})
                if r.escribe != b:
                    w_el.text = r.escribe
                ET.SubElement(tr_el, "move", {"tape": ks}).text = r.movimiento

    ET.indent(root, space="\t")
    xml_str = '<?xml version="1.0" encoding="UTF-8" standalone="no"?><!--Created with JFLAP 7.1.-->\n'
    xml_str += ET.tostring(root, encoding="unicode")
    path.write_text(xml_str + "\n", encoding="utf-8")
    return path


# ---------------------------------------------------------------------------
# Puntaje adicional: Codificación binaria ⟨M, w⟩ y Máquina de Turing Universal
# (Arquitectura de 3 cintas de Hopcroft, Motwani y Ullman, 2007, §9.2)
# ---------------------------------------------------------------------------

_DIR_A_CODIGO = {"L": 1, "R": 2, "S": 3}
_CODIGO_A_DIR = {1: "L", 2: "R", 3: "S"}


@dataclass(frozen=True)
class ResultadoCodificacionMT:
    """Codificación binaria ⟨M⟩ y ⟨M, w⟩ de una Máquina de Turing de una cinta."""

    codigo_maquina: str
    codigo_entrada: str
    codigo_completo: str
    mapa_estados: dict[str, int]
    mapa_simbolos: dict[str, int]
    inverso_estados: dict[int, str]
    inverso_simbolos: dict[int, str]
    codigos_transiciones: tuple[str, ...]
    leyenda_texto: str


@dataclass(frozen=True)
class PasoSimulacionUTM:
    """Instantánea de las 3 cintas de la Máquina de Turing Universal en un paso simulado."""

    paso_simulado: int
    pasos_utm_acumulados: int
    estado_simulado: str
    cinta3_estado_binario: str
    cinta1_simbolos: str
    cinta1_binario: str
    cinta2_transicion_activa: str
    descripcion_instantanea: str
    operacion: str


@dataclass
class ResultadoSimulacionUTM:
    """Resultado completo de la Máquina de Turing Universal sobre ⟨M, w⟩."""

    codigo_completo: str
    veredicto: str
    aceptada: bool | None
    detenida: bool
    estado_final: str
    pasos_simulados: int
    pasos_utm_totales: int
    limite_pasos: int
    cinta_final: str
    maquina_decodificada: MaquinaTuring
    entrada_decodificada: str
    traza_utm: list[PasoSimulacionUTM] = field(default_factory=list)


def _ordenar_estados_codificacion(mt: MaquinaTuring) -> dict[str, int]:
    """Asigna código unario 1 (`0`) a q0 y enteros consecutivos al resto de Q."""
    orden = [mt.inicial] + [q for q in mt.estados if q != mt.inicial]
    return {q: idx for idx, q in enumerate(orden, 1)}


def _ordenar_simbolos_codificacion(mt: MaquinaTuring) -> dict[str, int]:
    """Asigna código unario 1 (`0`) al blanco B, luego Σ y luego símbolos auxiliares de Γ."""
    orden: list[str] = [mt.simbolo_blanco]
    for s in mt.alfabeto_entrada:
        if s not in orden:
            orden.append(s)
    for s in mt.alfabeto_cinta:
        if s not in orden:
            orden.append(s)
    return {s: idx for idx, s in enumerate(orden, 1)}


def codificar_mt(mt: MaquinaTuring, cadena: str = "") -> ResultadoCodificacionMT:
    """Codifica una MT de una cinta y una cadena de entrada en binario ⟨M, w⟩ ∈ {0, 1}*.

    Esquema binario estilo Hopcroft, Motwani y Ullman (2007, §9.2):
    - Estado q_i -> 0^i (q0 = 0).
    - Símbolo de cinta X_j -> 0^j (blanco B = 0).
    - Dirección D -> L = 0, R = 00 (y S = 000 si procede de JFLAP).
    - Transición δ(p, a) = (q, b, d) -> 0^p 1 0^a 1 0^q 1 0^b 1 0^d.
    - Transiciones separadas por `11`, sección de estados finales tras `111`,
      y entrada `w` codificada tras `1111` (símbolos separados por `1`).
    """
    if mt.num_cintas != 1:
        raise ErrorValidacionMT("La codificación binaria ⟨M, w⟩ de la MTU aplica a máquinas de una cinta.")

    mapa_est = _ordenar_estados_codificacion(mt)
    mapa_sym = _ordenar_simbolos_codificacion(mt)
    inv_est = {v: k for k, v in mapa_est.items()}
    inv_sym = {v: k for k, v in mapa_sym.items()}

    for ch in cadena:
        if ch not in mapa_sym:
            raise ErrorValidacionMT(
                f"El símbolo '{ch}' de la entrada {cadena!r} no pertenece al alfabeto de cinta Γ de M."
            )

    cods_tr: list[str] = []
    for tr in mt.transiciones:
        r = tr.cintas[0]
        p = "0" * mapa_est[tr.origen]
        a = "0" * mapa_sym[r.lee]
        q = "0" * mapa_est[tr.destino]
        b = "0" * mapa_sym[r.escribe]
        d = "0" * _DIR_A_CODIGO[r.movimiento]
        cods_tr.append(f"{p}1{a}1{q}1{b}1{d}")

    sec_trans = "11".join(cods_tr)
    sec_finales = "11".join("0" * mapa_est[f] for f in mt.aceptacion)
    codigo_m = f"{sec_trans}111{sec_finales}"

    cod_w = "1".join("0" * mapa_sym[ch] for ch in cadena) if cadena else ""
    codigo_completo = f"{codigo_m}1111{cod_w}"

    est_leg = ", ".join(f"{q}→{'0' * idx}" for q, idx in mapa_est.items())
    sym_leg = ", ".join(f"{s}→{'0' * idx}" for s, idx in mapa_sym.items())
    leyenda = (
        f"Estados: {est_leg}\n"
        f"Símbolos Γ: {sym_leg} (B = 0)\n"
        f"Direcciones: L→0, R→00" + (", S→000" if mt.usa_movimiento_s else "") + "\n"
        f"Transiciones ({len(cods_tr)}): separador '11' | Finales tras '111' | Entrada w tras '1111'"
    )
    return ResultadoCodificacionMT(
        codigo_maquina=codigo_m,
        codigo_entrada=cod_w,
        codigo_completo=codigo_completo,
        mapa_estados=mapa_est,
        mapa_simbolos=mapa_sym,
        inverso_estados=inv_est,
        inverso_simbolos=inv_sym,
        codigos_transiciones=tuple(cods_tr),
        leyenda_texto=leyenda,
    )


def decodificar_mt(
    codigo: str,
    mapa_estados_inv: dict[int, str] | None = None,
    mapa_simbolos_inv: dict[int, str] | None = None,
    simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO,
    nombre: str = "MT_decodificada",
) -> tuple[MaquinaTuring, str]:
    """Decodifica una cadena binaria ⟨M, w⟩ (o ⟨M⟩) a `(MaquinaTuring, cadena_entrada)`."""
    limpio = "".join(codigo.split())
    if not limpio:
        raise ErrorValidacionMT("La codificación binaria ⟨M, w⟩ está vacía.")
    invalidos = set(limpio) - {"0", "1"}
    if invalidos:
        raise ErrorValidacionMT(
            f"La codificación ⟨M, w⟩ debe contener únicamente bits 0 y 1; se encontraron: {sorted(invalidos)}."
        )

    if "1111" in limpio:
        parte_m, parte_w = limpio.split("1111", 1)
    else:
        parte_m, parte_w = limpio, ""

    if "111" not in parte_m:
        raise ErrorValidacionMT(
            "Codificación inválida: falta el separador '111' entre las transiciones y los estados de aceptación."
        )
    sec_trans, sec_finales = parte_m.split("111", 1)

    def _nombre_estado(idx: int) -> str:
        if mapa_estados_inv and idx in mapa_estados_inv:
            return mapa_estados_inv[idx]
        return f"q{idx - 1}"

    def _nombre_simbolo(idx: int) -> str:
        if mapa_simbolos_inv and idx in mapa_simbolos_inv:
            return mapa_simbolos_inv[idx]
        if idx == 1:
            return simbolo_blanco
        return f"s{idx - 1}"

    def _parse_unario(tok: str, contexto: str) -> int:
        if not tok or set(tok) != {"0"}:
            raise ErrorValidacionMT(f"Código unario inválido ({tok!r}) en {contexto}.")
        return len(tok)

    max_est = 1
    max_sym = 1
    trans_cruda: list[tuple[int, int, int, int, str]] = []
    usa_s = False

    if sec_trans:
        bloques_tr = sec_trans.split("11")
        for idx_b, bloque in enumerate(bloques_tr, 1):
            campos = bloque.split("1")
            if len(campos) != 5:
                raise ErrorValidacionMT(
                    f"Transición #{idx_b} mal formada ({bloque!r}): se esperaban 5 campos separados por '1'."
                )
            p = _parse_unario(campos[0], f"estado origen de transición #{idx_b}")
            a = _parse_unario(campos[1], f"símbolo leído de transición #{idx_b}")
            q = _parse_unario(campos[2], f"estado destino de transición #{idx_b}")
            b = _parse_unario(campos[3], f"símbolo escrito de transición #{idx_b}")
            d_num = _parse_unario(campos[4], f"dirección de transición #{idx_b}")
            if d_num not in _CODIGO_A_DIR:
                raise ErrorValidacionMT(
                    f"Código de dirección inválido ({campos[4]!r}) en transición #{idx_b}; "
                    "use 0 (L), 00 (R) o 000 (S)."
                )
            mov = _CODIGO_A_DIR[d_num]
            if mov == "S":
                usa_s = True
            max_est = max(max_est, p, q)
            max_sym = max(max_sym, a, b)
            trans_cruda.append((p, a, q, b, mov))

    finales_idx: list[int] = []
    if sec_finales:
        for idx_f, tok_f in enumerate(sec_finales.split("11"), 1):
            f_i = _parse_unario(tok_f, f"estado de aceptación #{idx_f}")
            max_est = max(max_est, f_i)
            if f_i not in finales_idx:
                finales_idx.append(f_i)

    entrada_syms: list[str] = []
    if parte_w:
        for idx_w, tok_w in enumerate(parte_w.split("1"), 1):
            w_i = _parse_unario(tok_w, f"símbolo #{idx_w} de la entrada w")
            max_sym = max(max_sym, w_i)
            entrada_syms.append(_nombre_simbolo(w_i))

    estados = [_nombre_estado(i) for i in range(1, max_est + 1)]
    gamma = [_nombre_simbolo(i) for i in range(1, max_sym + 1)]
    blanco_real = _nombre_simbolo(1)
    sigma = [s for s in gamma if s != blanco_real]
    finales = [_nombre_estado(i) for i in finales_idx]
    transiciones = [
        TransicionMT(
            _nombre_estado(p),
            _nombre_estado(q),
            (ReglaCinta(_nombre_simbolo(a), _nombre_simbolo(b), mov),),
        )
        for p, a, q, b, mov in trans_cruda
    ]

    mt = MaquinaTuring(
        estados=estados,
        alfabeto_entrada=sigma,
        alfabeto_cinta=gamma,
        inicial=estados[0],
        aceptacion=finales,
        transiciones=transiciones,
        simbolo_blanco=blanco_real,
        num_cintas=1,
        nombre=nombre,
        permitir_movimiento_s=usa_s,
    )
    return mt, "".join(entrada_syms)


class MaquinaTuringUniversal:
    """Máquina de Turing Universal (3 cintas) capaz de simular cualquier MT codificada ⟨M, w⟩.

    Arquitectura clásica de 3 cintas (Hopcroft, Motwani y Ullman, 2007, §9.2.3):
    - Cinta 1: Cinta simulada de M (celdas codificadas en unario con cabeza lectora-escritora).
    - Cinta 2: Descripción binaria ⟨M⟩ (transiciones `11` ... `111` finales).
    - Cinta 3: Estado actual de M en unario (`0^i`).
    """

    def simular_codificada(
        self,
        codigo_completo: str,
        limite_pasos: int = LIMITE_PASOS_DEFECTO,
        mapa_estados_inv: dict[int, str] | None = None,
        mapa_simbolos_inv: dict[int, str] | None = None,
        max_traza: int = 500,
    ) -> ResultadoSimulacionUTM:
        mt, entrada = decodificar_mt(
            codigo_completo,
            mapa_estados_inv=mapa_estados_inv,
            mapa_simbolos_inv=mapa_simbolos_inv,
        )
        cod_info = codificar_mt(mt, entrada)
        b = mt.simbolo_blanco
        limite = max(1, int(limite_pasos))

        # Índice de códigos de transición en Cinta 2 para calcular micro-pasos reales de escaneo
        tr_a_codigo: dict[tuple[str, str], str] = {}
        for tr, cod_tr in zip(mt.transiciones, cod_info.codigos_transiciones):
            tr_a_codigo[(tr.origen, tr.lee)] = cod_tr
        longitud_cinta2 = max(1, len(cod_info.codigo_maquina))

        cinta1: dict[int, str] = {i: ch for i, ch in enumerate(entrada) if ch != b}
        cabeza1 = 0
        estado = mt.inicial
        pasos_sim = 0
        pasos_utm = 0
        traza_utm: list[PasoSimulacionUTM] = []

        def _cinta1_texto() -> tuple[str, str]:
            no_b = [p for p, v in cinta1.items() if v != b]
            izq = min(min(no_b), cabeza1) if no_b else cabeza1
            der = max(max(no_b), cabeza1) if no_b else cabeza1
            syms = "".join(
                f"[{cinta1.get(p, b)}]" if p == cabeza1 else cinta1.get(p, b)
                for p in range(izq, der + 1)
            )
            bins = "1".join(
                f"[{'0' * cod_info.mapa_simbolos[cinta1.get(p, b)]}]"
                if p == cabeza1
                else ("0" * cod_info.mapa_simbolos[cinta1.get(p, b)])
                for p in range(izq, der + 1)
            )
            return syms, bins

        c1_s, c1_b = _cinta1_texto()
        traza_utm.append(
            PasoSimulacionUTM(
                paso_simulado=0,
                pasos_utm_acumulados=0,
                estado_simulado=estado,
                cinta3_estado_binario="0" * cod_info.mapa_estados[estado],
                cinta1_simbolos=c1_s,
                cinta1_binario=c1_b,
                cinta2_transicion_activa="(inicio: carga de ⟨M⟩ en C2 y q0='0' en C3)",
                descripcion_instantanea=formatear_descripcion_instantanea(estado, [cinta1], [cabeza1], b),
                operacion="Inicialización de la MTU (3 cintas)",
            )
        )

        veredicto = VEREDICTO_INCONCLUSO
        aceptada: bool | None = None
        detenida = False

        while True:
            sym_actual = cinta1.get(cabeza1, b)
            tr = mt.buscar_transicion(estado, (sym_actual,))
            # Micro-paso de la MTU: escaneo de Cinta 2 buscando (C3, C1[cabeza1])
            pasos_utm += longitud_cinta2

            if tr is None:
                detenida = True
                if estado in mt.aceptacion_set:
                    veredicto = VEREDICTO_ACEPTADA
                    aceptada = True
                else:
                    veredicto = VEREDICTO_RECHAZADA
                    aceptada = False
                break

            if pasos_sim >= limite:
                veredicto = VEREDICTO_INCONCLUSO
                aceptada = None
                detenida = False
                break

            cod_tr_activo = tr_a_codigo.get((estado, sym_actual), "")
            r = tr.cintas[0]
            if r.escribe == b:
                cinta1.pop(cabeza1, None)
            else:
                cinta1[cabeza1] = r.escribe
            cabeza1 += r.desplazamiento()
            estado = tr.destino
            pasos_sim += 1
            pasos_utm += cod_info.mapa_estados[estado] + cod_info.mapa_simbolos[r.escribe] + 2

            if len(traza_utm) <= max_traza:
                c1_s, c1_b = _cinta1_texto()
                traza_utm.append(
                    PasoSimulacionUTM(
                        paso_simulado=pasos_sim,
                        pasos_utm_acumulados=pasos_utm,
                        estado_simulado=estado,
                        cinta3_estado_binario="0" * cod_info.mapa_estados[estado],
                        cinta1_simbolos=c1_s,
                        cinta1_binario=c1_b,
                        cinta2_transicion_activa=cod_tr_activo,
                        descripcion_instantanea=formatear_descripcion_instantanea(estado, [cinta1], [cabeza1], b),
                        operacion=f"δ({tr.origen}, {r.lee}) = ({tr.destino}, {r.escribe}, {r.movimiento})",
                    )
                )

        no_b = [p for p, v in cinta1.items() if v != b]
        cinta_final = (
            "".join(cinta1.get(p, b) for p in range(min(no_b), max(no_b) + 1)) if no_b else ""
        )
        return ResultadoSimulacionUTM(
            codigo_completo=cod_info.codigo_completo,
            veredicto=veredicto,
            aceptada=aceptada,
            detenida=detenida,
            estado_final=estado,
            pasos_simulados=pasos_sim,
            pasos_utm_totales=pasos_utm,
            limite_pasos=limite,
            cinta_final=cinta_final,
            maquina_decodificada=mt,
            entrada_decodificada=entrada,
            traza_utm=traza_utm,
        )

    def simular_maquina(
        self,
        mt: MaquinaTuring,
        cadena: str,
        limite_pasos: int = LIMITE_PASOS_DEFECTO,
    ) -> tuple[ResultadoCodificacionMT, ResultadoSimulacionUTM]:
        """Codifica `mt` y `cadena` a ⟨M, w⟩ y ejecuta la MTU sobre dicha codificación."""
        cod = codificar_mt(mt, cadena)
        res = self.simular_codificada(
            cod.codigo_completo,
            limite_pasos=limite_pasos,
            mapa_estados_inv=cod.inverso_estados,
            mapa_simbolos_inv=cod.inverso_simbolos,
        )
        return cod, res
