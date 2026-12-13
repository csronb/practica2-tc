"""Módulo `utm.py`: Núcleo puro de la Práctica 9 — Máquina de Turing Universal (MTU).

Implementa de forma completamente separada de la interfaz gráfica:
1. Codificación y decodificación estricta ⟨M, w⟩ en el esquema de la Práctica 9
   (base CS 154 / lyhng/universal-tm extendida con soporte nativo para movimiento `S = 111`):
   - Formato de una sola cadena: ``[w] D<regla1> D<regla2> ... F[<finales>]``
   - Estados en unario de unos: ``q0 = 1``, ``q1 = 11``, ``q2 = 111``, ...
   - Símbolos de cinta en unario de unos: blanco ``B = 1``, luego Σ y auxiliares de Γ (``11``, ``111``, ...).
   - Movimientos en unario de unos: ``L = 1``, ``R = 11``, ``S = 111``.
   - Regla: ``D <origen> 0 <lee> 0 <destino> 0 <escribe> 0 <movimiento>`` (cinco campos separados por ``0``).
   - Estados de aceptación tras ``F``, separados por ``0`` (vacío si ``F = ∅``).
   - Entrada ``w`` antes de la primera ``D`` con símbolos separados por ``0`` (vacía si ``w = λ``).
   - Validación sintáctica y semántica detallada con ubicación exacta del error (`ErrorCodificacionMTU`).
2. Cargador y simulador nativo de archivos `.jff` de JFLAP 7.1 (`MaquinaTuringJFLAP` y
   `ControladorSimulacionJFLAP`), con soporte completo para:
   - Máquinas de Turing por bloques (*Building Blocks* de JFLAP: `<block>`, submáquinas embebidas,
     transiciones `block="true"`, lecturas negadas `!x` y comodines `~`), como `mtu_universal_jflap71.jff`.
   - Máquinas de Turing multicinta con comodines `~` (como la MTU de 4 cintas de Copstein–Melo).
   - Máquinas de Turing estándar de una cinta.
   - Avance por transición atómica (`Step…`) o por bloque (`Step by BuildingBlock`), retroceso,
     límite configurable de pasos y resultado `INCONCLUSO`.
3. Comparación directa entre la ejecución de la MTU importada sobre ⟨M, w⟩ y la simulación directa
   de M sobre w con el simulador de la Práctica 8 (`MaquinaTuring`).
4. Codificador auxiliar en formato Copstein–Melo (4 cintas) para reproducir y verificar
   programáticamente los casos comparativos de la diapositiva 225.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import xml.etree.ElementTree as ET

try:
    from turing import (
        LIMITE_PASOS_DEFECTO,
        SIMBOLO_BLANCO_DEFECTO,
        VEREDICTO_ACEPTADA,
        VEREDICTO_EN_PROGRESO,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        ErrorValidacionMT,
        MaquinaTuring,
        ReglaCinta,
        ResultadoSimulacionMT,
        TransicionMT,
        VistaCinta,
        _construir_vista_cinta,
    )
except ImportError:  # pragma: no cover
    from src.turing import (
        LIMITE_PASOS_DEFECTO,
        SIMBOLO_BLANCO_DEFECTO,
        VEREDICTO_ACEPTADA,
        VEREDICTO_EN_PROGRESO,
        VEREDICTO_INCONCLUSO,
        VEREDICTO_RECHAZADA,
        ErrorValidacionMT,
        MaquinaTuring,
        ReglaCinta,
        ResultadoSimulacionMT,
        TransicionMT,
        VistaCinta,
        _construir_vista_cinta,
    )


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
RUTA_MTU_P9_DEFECTO = RAIZ_PROYECTO / "automatas" / "practica9" / "mtu_universal_jflap71.jff"
RUTA_COPSTEIN_JFLAP71 = RAIZ_PROYECTO / "automatas" / "practica9" / "copstein_melo_jflap71.jff"

LIMITE_PASOS_MTU_DEFECTO = 500_000

_MOV_A_UNARIO_P9 = {"L": "1", "R": "11", "S": "111"}
_UNARIO_A_MOV_P9 = {1: "L", 2: "R", 3: "S"}
_CARACTERES_VALIDOS_P9 = frozenset({"0", "1", "D", "F"})


class ErrorCodificacionMTU(ErrorValidacionMT):
    """Error detallado al decodificar o validar una cadena ⟨M, w⟩ de la MTU."""

    def __init__(self, mensaje: str, posicion: int = 0, segmento: str = "") -> None:
        self.posicion = posicion
        self.segmento = segmento
        super().__init__(mensaje)


# ---------------------------------------------------------------------------
# 1. Codificación y decodificación ⟨M, w⟩ (Esquema de Práctica 9)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class CodificacionMTUP9:
    """Resultado de codificar una MT de una cinta y su entrada en el esquema de Práctica 9."""

    codigo_entrada: str
    codigo_maquina: str
    codigo_completo: str
    mapa_estados: dict[str, int]
    mapa_simbolos: dict[str, int]
    inverso_estados: dict[int, str]
    inverso_simbolos: dict[int, str]
    codigos_reglas: tuple[str, ...]
    codigo_finales: str
    leyenda_texto: str


@dataclass(frozen=True)
class ResultadoDecodificacionMTUP9:
    """Resultado completo de decodificar ⟨M, w⟩ a su Máquina de Turing M y entrada w."""

    codigo_completo: str
    maquina: MaquinaTuring
    entrada: str
    codigo_entrada: str
    codigo_maquina: str
    mapa_estados: dict[str, int]
    mapa_simbolos: dict[str, int]
    inverso_estados: dict[int, str]
    inverso_simbolos: dict[int, str]
    num_reglas: int
    usa_movimiento_s: bool


def _orden_estados_p9(mt: MaquinaTuring) -> dict[str, int]:
    """Asigna 1 (`1`) al estado inicial q0 y enteros consecutivos al resto de Q."""
    orden = [mt.inicial] + [q for q in mt.estados if q != mt.inicial]
    return {q: idx for idx, q in enumerate(orden, 1)}


def _orden_simbolos_p9(mt: MaquinaTuring) -> dict[str, int]:
    """Asigna 1 (`1`) al símbolo blanco B, luego Σ y luego símbolos auxiliares de Γ."""
    orden: list[str] = [mt.simbolo_blanco]
    for s in mt.alfabeto_entrada:
        if s not in orden:
            orden.append(s)
    for s in mt.alfabeto_cinta:
        if s not in orden:
            orden.append(s)
    return {s: idx for idx, s in enumerate(orden, 1)}


def codificar_esquema_p9(
    mt: MaquinaTuring,
    entrada: str = "",
    permitir_movimiento_s: bool = True,
) -> CodificacionMTUP9:
    """Codifica una Máquina de Turing de una cinta y su cadena w en el formato de la MTU.

    Esquema (CS 154 / lyhng extendido con S = 111):
    - ``w`` antes de la primera ``D`` (símbolos en unario de unos separados por ``0``; vacío si ``λ``).
    - Cada transición ``δ(p, a) = (q, b, d)`` como ``D 1^p 0 1^a 0 1^q 0 1^b 0 1^d``.
    - Movimientos: ``L = 1``, ``R = 11``, ``S = 111`` (si ``permitir_movimiento_s`` es True).
    - Estados de aceptación tras ``F`` separados por ``0``.
    """
    if mt.num_cintas != 1:
        raise ErrorCodificacionMTU(
            "La codificación ⟨M, w⟩ del esquema de Práctica 9 aplica únicamente a máquinas de una cinta.",
            posicion=0,
            segmento="maquina",
        )
    if not mt.transiciones:
        raise ErrorCodificacionMTU(
            "La máquina M debe tener al menos una transición para codificarse con marca 'D'.",
            posicion=0,
            segmento="transiciones",
        )

    mapa_est = _orden_estados_p9(mt)
    mapa_sym = _orden_simbolos_p9(mt)
    inv_est = {v: k for k, v in mapa_est.items()}
    inv_sym = {v: k for k, v in mapa_sym.items()}

    for idx_ch, ch in enumerate(entrada):
        if ch not in mapa_sym:
            raise ErrorCodificacionMTU(
                f"Símbolo '{ch}' en la posición {idx_ch} de la entrada w no pertenece a Γ = "
                f"{{{', '.join(mt.alfabeto_cinta)}}}.",
                posicion=idx_ch,
                segmento="entrada",
            )

    reglas_cod: list[str] = []
    for tr in mt.transiciones:
        r = tr.cintas[0]
        if r.movimiento == "S" and not permitir_movimiento_s:
            raise ErrorCodificacionMTU(
                f"La transición {tr.formato_texto(mt.simbolo_blanco)} usa movimiento 'S', "
                "pero la codificación solicitó únicamente L y R. Elimine S primero o habilite S = 111.",
                posicion=0,
                segmento="movimiento",
            )
        p = "1" * mapa_est[tr.origen]
        a = "1" * mapa_sym[r.lee]
        q = "1" * mapa_est[tr.destino]
        b = "1" * mapa_sym[r.escribe]
        d = _MOV_A_UNARIO_P9[r.movimiento]
        reglas_cod.append(f"D{p}0{a}0{q}0{b}0{d}")

    cod_finales = "F" + "0".join("1" * mapa_est[f] for f in mt.aceptacion)
    cod_m = "".join(reglas_cod) + cod_finales
    cod_w = "0".join("1" * mapa_sym[ch] for ch in entrada) if entrada else ""
    cod_completo = cod_w + cod_m

    est_leg = ", ".join(f"{q}→{'1' * idx}" for q, idx in mapa_est.items())
    sym_leg = ", ".join(f"{s}→{'1' * idx}" for s, idx in mapa_sym.items())
    leyenda = (
        f"Estados Q: {est_leg} (inicial = 1)\n"
        f"Símbolos Γ: {sym_leg} (blanco = 1)\n"
        "Movimientos: L→1, R→11, S→111\n"
        f"Formato: w + {len(reglas_cod)} regla(s) 'D orig 0 lee 0 dest 0 esc 0 mov' + '{cod_finales}'"
    )
    return CodificacionMTUP9(
        codigo_entrada=cod_w,
        codigo_maquina=cod_m,
        codigo_completo=cod_completo,
        mapa_estados=mapa_est,
        mapa_simbolos=mapa_sym,
        inverso_estados=inv_est,
        inverso_simbolos=inv_sym,
        codigos_reglas=tuple(reglas_cod),
        codigo_finales=cod_finales,
        leyenda_texto=leyenda,
    )


def _validar_unario_unos(token: str, pos_abs: int, contexto: str) -> int:
    if not token:
        raise ErrorCodificacionMTU(
            f"Error en la posición {pos_abs}: campo vacío en {contexto} (se esperaba una cadena no vacía de '1').",
            posicion=pos_abs,
            segmento=contexto,
        )
    for off, ch in enumerate(token):
        if ch != "1":
            raise ErrorCodificacionMTU(
                f"Error en la posición {pos_abs + off}: símbolo inesperado '{ch}' en {contexto} "
                "(los códigos unarios solo admiten dígitos '1').",
                posicion=pos_abs + off,
                segmento=contexto,
            )
    return len(token)


def decodificar_esquema_p9(
    codigo: str,
    mapa_estados_inv: dict[int, str] | None = None,
    mapa_simbolos_inv: dict[int, str] | None = None,
    simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO,
    nombre: str = "MT_decodificada",
) -> ResultadoDecodificacionMTUP9:
    """Decodifica y valida estrictamente una cadena ⟨M, w⟩ en el esquema de Práctica 9.

    Rechaza cualquier codificación mal formada lanzando `ErrorCodificacionMTU` con la
    posición exacta (índice 0-based en la cadena limpia) y el segmento donde ocurrió el error.
    """
    limpio = "".join(codigo.split())
    if not limpio:
        raise ErrorCodificacionMTU(
            "Error en la posición 0: la codificación ⟨M, w⟩ está vacía.",
            posicion=0,
            segmento="cadena",
        )

    for idx, ch in enumerate(limpio):
        if ch not in _CARACTERES_VALIDOS_P9:
            raise ErrorCodificacionMTU(
                f"Error en la posición {idx}: carácter inválido '{ch}'. "
                "El alfabeto de codificación de la MTU admite únicamente {'0', '1', 'D', 'F'}.",
                posicion=idx,
                segmento="alfabeto",
            )

    pos_d = limpio.find("D")
    pos_f = limpio.find("F")
    if pos_d == -1:
        raise ErrorCodificacionMTU(
            "Error en la posición 0: falta la marca 'D' que inicia la sección de transiciones δ.",
            posicion=0,
            segmento="transiciones",
        )
    if pos_f == -1:
        raise ErrorCodificacionMTU(
            f"Error en la posición {len(limpio)}: falta la marca 'F' que inicia los estados de aceptación.",
            posicion=len(limpio),
            segmento="finales",
        )

    segundo_f = limpio.find("F", pos_f + 1)
    if segundo_f != -1:
        raise ErrorCodificacionMTU(
            f"Error en la posición {segundo_f}: marca 'F' duplicada (ya existe una 'F' en la posición {pos_f}).",
            posicion=segundo_f,
            segmento="finales",
        )

    if pos_f < pos_d:
        raise ErrorCodificacionMTU(
            f"Error en la posición {pos_f}: la marca 'F' aparece antes de la primera regla 'D' (posición {pos_d}).",
            posicion=pos_f,
            segmento="orden",
        )

    d_despues_f = limpio.find("D", pos_f + 1)
    if d_despues_f != -1:
        raise ErrorCodificacionMTU(
            f"Error en la posición {d_despues_f}: apareció una marca 'D' después de la sección de finales 'F' (posición {pos_f}).",
            posicion=d_despues_f,
            segmento="finales",
        )

    parte_w = limpio[:pos_d]
    parte_reglas = limpio[pos_d:pos_f]
    parte_f = limpio[pos_f + 1 :]

    def _nom_estado(i: int) -> str:
        if mapa_estados_inv and i in mapa_estados_inv:
            return mapa_estados_inv[i]
        return f"q{i - 1}"

    _ALFABETO_CANONICO = "abcdefghijklmnopqrstuvwxyz0123456789#$%&@+=*"

    def _nom_simbolo(i: int) -> str:
        if mapa_simbolos_inv and i in mapa_simbolos_inv:
            return mapa_simbolos_inv[i]
        if i == 1:
            return simbolo_blanco
        idx_c = i - 2
        if idx_c < len(_ALFABETO_CANONICO):
            return _ALFABETO_CANONICO[idx_c]
        return chr(0x03B1 + (idx_c - len(_ALFABETO_CANONICO)))

    max_est = 1
    max_sym = 1

    # 1) Validar y decodificar la entrada w (antes de la primera D)
    entrada_indices: list[int] = []
    if parte_w:
        cursor = 0
        for idx_s, tok in enumerate(parte_w.split("0"), 1):
            val = _validar_unario_unos(tok, cursor, f"símbolo #{idx_s} de la entrada w")
            if val == 1:
                # Blanco explícito en w no es ilegal en cinta, pero normalmente Σ no contiene blanco;
                # permitimos solo si se respeta el índice, y avisamos si hay símbolos vacíos.
                pass
            entrada_indices.append(val)
            max_sym = max(max_sym, val)
            cursor += len(tok) + 1

    # 2) Validar y decodificar cada regla D<orig>0<lee>0<dest>0<esc>0<mov>
    # Encontrar posiciones exactas de cada 'D' en parte_reglas
    posiciones_d: list[int] = [pos_d + i for i, ch in enumerate(parte_reglas) if ch == "D"]
    trans_crudas: list[tuple[int, int, int, int, str]] = []
    claves_vistas: dict[tuple[int, int], int] = {}
    usa_s = False
    nombres_campos = (
        "estado origen",
        "símbolo leído",
        "estado destino",
        "símbolo escrito",
        "movimiento",
    )

    for num_r, ini_d in enumerate(posiciones_d, 1):
        fin_r = posiciones_d[num_r] if num_r < len(posiciones_d) else pos_f
        cuerpo = limpio[ini_d + 1 : fin_r]
        if not cuerpo:
            raise ErrorCodificacionMTU(
                f"Error en la posición {ini_d}: la regla #{num_r} tras 'D' está vacía.",
                posicion=ini_d,
                segmento=f"regla #{num_r}",
            )
        campos = cuerpo.split("0")
        if len(campos) != 5:
            raise ErrorCodificacionMTU(
                f"Error en la posición {ini_d}: la regla #{num_r} ('D{cuerpo}') tiene {len(campos)} campo(s) "
                "separados por '0'; se requieren exactamente 5 campos (origen, lee, destino, escribe, movimiento).",
                posicion=ini_d,
                segmento=f"regla #{num_r}",
            )

        vals: list[int] = []
        cur_c = ini_d + 1
        for campo_txt, campo_nom in zip(campos, nombres_campos):
            v = _validar_unario_unos(campo_txt, cur_c, f"{campo_nom} de la regla #{num_r}")
            vals.append(v)
            cur_c += len(campo_txt) + 1

        orig_i, lee_i, dest_i, esc_i, mov_i = vals
        if mov_i not in _UNARIO_A_MOV_P9:
            pos_mov = cur_c - len(campos[4]) - 1
            raise ErrorCodificacionMTU(
                f"Error en la posición {pos_mov}: código de movimiento inválido '{campos[4]}' (longitud {mov_i}) "
                f"en la regla #{num_r}. Use '1' (L), '11' (R) o '111' (S).",
                posicion=pos_mov,
                segmento=f"regla #{num_r}",
            )
        mov = _UNARIO_A_MOV_P9[mov_i]
        if mov == "S":
            usa_s = True

        if (orig_i, lee_i) in claves_vistas:
            prev_r = claves_vistas[(orig_i, lee_i)]
            raise ErrorCodificacionMTU(
                f"Error en la posición {ini_d}: transición no determinista duplicada en la regla #{num_r} "
                f"para ({_nom_estado(orig_i)}, {_nom_simbolo(lee_i)}), ya definida en la regla #{prev_r}.",
                posicion=ini_d,
                segmento=f"regla #{num_r}",
            )
        claves_vistas[(orig_i, lee_i)] = num_r

        max_est = max(max_est, orig_i, dest_i)
        max_sym = max(max_sym, lee_i, esc_i)
        trans_crudas.append((orig_i, lee_i, dest_i, esc_i, mov))

    # 3) Validar y decodificar los estados de aceptación tras F
    finales_indices: list[int] = []
    if parte_f:
        cur_f = pos_f + 1
        for idx_f, tok_f in enumerate(parte_f.split("0"), 1):
            f_val = _validar_unario_unos(tok_f, cur_f, f"estado de aceptación #{idx_f} tras 'F'")
            max_est = max(max_est, f_val)
            if f_val not in finales_indices:
                finales_indices.append(f_val)
            cur_f += len(tok_f) + 1

    # 4) Reconstruir la MaquinaTuring de Práctica 8
    estados = [_nom_estado(i) for i in range(1, max_est + 1)]
    gamma = [_nom_simbolo(i) for i in range(1, max_sym + 1)]
    blanco_real = _nom_simbolo(1)
    sigma = [s for s in gamma if s != blanco_real]
    finales = [_nom_estado(i) for i in finales_indices]
    transiciones = [
        TransicionMT(
            _nom_estado(p),
            _nom_estado(q),
            (ReglaCinta(_nom_simbolo(a), _nom_simbolo(b), m),),
        )
        for p, a, q, b, m in trans_crudas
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
        permitir_movimiento_s=True,
    )

    entrada_str = "".join(_nom_simbolo(i) for i in entrada_indices)
    mapa_est = {estados[i - 1]: i for i in range(1, max_est + 1)}
    mapa_sym = {gamma[i - 1]: i for i in range(1, max_sym + 1)}
    inv_est = {i: estados[i - 1] for i in range(1, max_est + 1)}
    inv_sym = {i: gamma[i - 1] for i in range(1, max_sym + 1)}

    return ResultadoDecodificacionMTUP9(
        codigo_completo=limpio,
        maquina=mt,
        entrada=entrada_str,
        codigo_entrada=parte_w,
        codigo_maquina=limpio[pos_d:],
        mapa_estados=mapa_est,
        mapa_simbolos=mapa_sym,
        inverso_estados=inv_est,
        inverso_simbolos=inv_sym,
        num_reglas=len(transiciones),
        usa_movimiento_s=usa_s,
    )


def extraer_cinta_simulada_desde_mtu(
    cinta_final_mtu: str,
    inverso_simbolos: dict[int, str],
    simbolo_blanco: str = SIMBOLO_BLANCO_DEFECTO,
) -> str:
    """Extrae y decodifica la cinta simulada de M que dejó la MTU antes de la primera D/N.

    Durante el bloque final de `lyhng/universal-tm`, el símbolo leído en el último intento
    puede quedar marcado con ``y`` en lugar de ``1``, y ``h`` marca la posición de la cabeza de M.
    Restaurando ``y -> 1`` y quitando ``h``, cada bloque de unos separado por ``0`` corresponde
    al código unario de una celda de M.
    """
    corte = len(cinta_final_mtu)
    for marca in ("D", "N", "F", "f"):
        idx = cinta_final_mtu.find(marca)
        if idx != -1 and idx < corte:
            corte = idx
    prefijo = cinta_final_mtu[:corte]
    if not prefijo:
        return ""
    normalizado = prefijo.replace("y", "1").replace("h", "0")
    celdas: list[str] = []
    for tok in normalizado.split("0"):
        if not tok:
            continue
        if set(tok) != {"1"}:
            continue
        sym = inverso_simbolos.get(len(tok), simbolo_blanco if len(tok) == 1 else f"s{len(tok) - 1}")
        celdas.append(sym)
    # Recortar blancos extremos como en MaquinaTuring.contenido_final_cinta
    ini = 0
    fin = len(celdas)
    while ini < fin and celdas[ini] == simbolo_blanco:
        ini += 1
    while fin > ini and celdas[fin - 1] == simbolo_blanco:
        fin -= 1
    return "".join(celdas[ini:fin])


# ---------------------------------------------------------------------------
# 2. Codificador auxiliar en formato Copstein–Melo (4 cintas, Diapositiva 225)
# ---------------------------------------------------------------------------

def codificar_esquema_copstein(mt: MaquinaTuring, entrada: str) -> str:
    """Codifica una MT y su entrada en el formato binario de Copstein–Melo (4 cintas).

    - Estados: ``q1 -> 0``, ``q2 -> 00``, ...
    - Símbolos de Σ (sin blanco): ``Σ1 -> 0``, ``Σ2 -> 00``, ...
    - Movimientos: ``L -> 0``, ``R -> 00`` (no admite ``S`` ni blanco ni estados finales ``F``).
    - Orden de campos por regla: ``(origen, lee, escribe, destino, mov)`` separados por ``1``,
      reglas separadas por ``11``, y entrada ``w`` tras ``111``.
    """
    est_ord = [mt.inicial] + [q for q in mt.estados if q != mt.inicial]
    est_map = {q: "0" * i for i, q in enumerate(est_ord, 1)}
    sym_map = {s: "0" * i for i, s in enumerate(mt.alfabeto_entrada, 1)}
    mov_map = {"L": "0", "R": "00"}
    reglas: list[str] = []
    for tr in mt.transiciones:
        r = tr.cintas[0]
        if r.lee not in sym_map or r.escribe not in sym_map:
            raise ErrorCodificacionMTU(
                "El esquema de Copstein–Melo no puede codificar el símbolo blanco ni símbolos fuera de Σ.",
                posicion=0,
                segmento="copstein",
            )
        if r.movimiento not in mov_map:
            raise ErrorCodificacionMTU(
                "El esquema de Copstein–Melo solo admite movimientos L y R (no S).",
                posicion=0,
                segmento="copstein",
            )
        reglas.append(
            f"{est_map[tr.origen]}1{sym_map[r.lee]}1{sym_map[r.escribe]}1{est_map[tr.destino]}1{mov_map[r.movimiento]}"
        )
    cod_w = "1".join(sym_map[ch] for ch in entrada)
    return "11".join(reglas) + "111" + cod_w


# ---------------------------------------------------------------------------
# 3. Cargador y ejecutor nativo de archivos `.jff` de JFLAP 7.1
#    (1 cinta, multicinta y Building Blocks con `!x` y `~`)
# ---------------------------------------------------------------------------

def _coincide_lectura_jflap(patron: str, simbolo: str) -> bool:
    """Evalúa un patrón de lectura JFLAP: exacto, blanco ``''``, comodín ``'~'`` o negado ``'!x'``."""
    if patron == "~":
        return True
    if len(patron) >= 2 and patron[0] == "!":
        excluido = patron[1:]
        if excluido == "□":
            return simbolo != ""
        return simbolo != excluido
    return simbolo == patron


def _desplazamiento_mov(mov: str) -> int:
    if mov == "L":
        return -1
    if mov == "R":
        return 1
    return 0


@dataclass(frozen=True)
class _TransicionInternaJFLAP:
    destino: str
    leidos: tuple[str, ...]
    escritos: tuple[str, ...]
    desps: tuple[int, ...]
    movs: tuple[str, ...]


@dataclass
class _SubMaquinaJFLAP:
    nombre_tag: str
    estados: dict[str, str]  # id -> name
    inicial: str
    finales: frozenset[str]
    transiciones: dict[str, tuple[_TransicionInternaJFLAP, ...]]
    # Índice rápido para 1 cinta: estado -> (exactos: dict[sym, tr], comodines: tuple[tr, ...])
    indice_1c: dict[str, tuple[dict[str, _TransicionInternaJFLAP], tuple[_TransicionInternaJFLAP, ...]]] = field(
        default_factory=dict
    )


@dataclass(frozen=True)
class PasoSimulacionJFLAP:
    """Instantánea de ejecución de la MTU importada desde JFLAP `.jff`."""

    numero_paso: int
    numero_bloque: int
    bloque_actual: str
    estado_actual: str
    cintas: tuple[VistaCinta, ...]
    operacion_texto: str
    veredicto_paso: str = VEREDICTO_EN_PROGRESO


@dataclass
class ResultadoSimulacionJFLAP:
    """Resultado completo de ejecutar una MT/MTU importada directamente desde `.jff`."""

    nombre_archivo: str
    num_cintas: int
    es_bloques: bool
    entradas: tuple[str, ...]
    veredicto: str
    aceptada: bool | None
    detenida: bool
    veredicto_transductor: str | None  # 'A', 'R' o None
    bloque_final: str
    estado_final: str
    pasos_ejecutados: int
    bloques_ejecutados: int
    limite_pasos: int
    cintas_finales: tuple[VistaCinta, ...]
    traza: list[PasoSimulacionJFLAP] = field(default_factory=list)
    traza_truncada: bool = False


class MaquinaTuringJFLAP:
    """Ejecutor fiel a JFLAP 7.1 para archivos `.jff` (estándar, multicinta y Building Blocks)."""

    def __init__(
        self,
        nombre_archivo: str,
        num_cintas: int,
        es_bloques: bool,
        bloques: dict[str, str],  # id -> name
        bloque_a_tag: dict[str, str],  # id -> tag
        bloque_inicial: str,
        bloques_finales: frozenset[str],
        transiciones_bloque: dict[str, tuple[tuple[str, str], ...]],  # from_id -> ((read_pat, to_id), ...)
        submaquinas: dict[str, _SubMaquinaJFLAP],  # tag -> submachine
        maquina_plana: _SubMaquinaJFLAP | None = None,
        modo_transductor_ar: bool = False,
    ) -> None:
        self.nombre_archivo = nombre_archivo
        self.num_cintas = num_cintas
        self.es_bloques = es_bloques
        self.bloques = bloques
        self.bloque_a_tag = bloque_a_tag
        self.bloque_inicial = bloque_inicial
        self.bloques_finales = bloques_finales
        self.transiciones_bloque = transiciones_bloque
        self.submaquinas = submaquinas
        self.maquina_plana = maquina_plana
        self.modo_transductor_ar = modo_transductor_ar

    @property
    def num_bloques(self) -> int:
        return len(self.bloques) if self.es_bloques else 0

    @property
    def total_estados_internos(self) -> int:
        if not self.es_bloques:
            return len(self.maquina_plana.estados) if self.maquina_plana else 0
        vistos: set[str] = set()
        total = 0
        for tag in self.bloque_a_tag.values():
            if tag not in vistos and tag in self.submaquinas:
                vistos.add(tag)
                total += len(self.submaquinas[tag].estados)
        return total

    @property
    def total_transiciones_internas(self) -> int:
        if not self.es_bloques:
            if not self.maquina_plana:
                return 0
            return sum(len(v) for v in self.maquina_plana.transiciones.values())
        vistos: set[str] = set()
        total = 0
        for tag in self.bloque_a_tag.values():
            if tag not in vistos and tag in self.submaquinas:
                vistos.add(tag)
                total += sum(len(v) for v in self.submaquinas[tag].transiciones.values())
        return total

    @classmethod
    def cargar_jff(cls, ruta: str | Path) -> MaquinaTuringJFLAP:
        """Importa una MT o MTU desde un archivo `.jff` de JFLAP 7.1 (1 cinta, multicinta o bloques)."""
        path = Path(ruta)
        if not path.exists():
            raise FileNotFoundError(f"No se encontró el archivo JFLAP: {path}")

        tree = ET.parse(path)
        root = tree.getroot()
        tipo = (root.findtext("type") or "").strip().lower()
        if tipo not in ("turing", "turingbb"):
            raise ErrorValidacionMT(
                f"El archivo '{path.name}' tiene tipo '{tipo}'; se esperaba una Máquina de Turing ('turing')."
            )

        tapes_txt = root.findtext("tapes")
        num_cintas = int(tapes_txt.strip()) if (tapes_txt and tapes_txt.strip().isdigit()) else 1

        aut = root.find("automaton")
        if aut is None:
            raise ErrorValidacionMT(f"El archivo '{path.name}' no contiene el elemento <automaton>.")

        def _parse_submaquina(cont: ET.Element, tag_nom: str, k_cintas: int) -> _SubMaquinaJFLAP:
            nodos = cont.findall("state") + cont.findall("block")
            estados: dict[str, str] = {}
            inicial = ""
            finales: set[str] = set()
            for nd in nodos:
                sid = nd.attrib["id"]
                estados[sid] = (nd.attrib.get("name") or f"q{sid}").strip()
                if nd.find("initial") is not None:
                    inicial = sid
                if nd.find("final") is not None:
                    finales.add(sid)
            if not inicial and nodos:
                inicial = nodos[0].attrib["id"]

            tr_por_est: dict[str, list[_TransicionInternaJFLAP]] = {}
            for tr_el in cont.findall("transition"):
                frm = tr_el.findtext("from")
                to = tr_el.findtext("to")
                if frm is None or to is None:
                    continue
                leidos: list[str] = []
                escritos: list[str] = []
                movs: list[str] = []
                if k_cintas == 1:
                    r_el = tr_el.find("read")
                    w_el = tr_el.find("write")
                    m_el = tr_el.find("move")
                    leidos.append("" if (r_el is None or r_el.text is None) else r_el.text.strip())
                    escritos.append("" if (w_el is None or w_el.text is None) else w_el.text.strip())
                    movs.append("S" if (m_el is None or not (m_el.text or "").strip()) else m_el.text.strip().upper())
                else:
                    for k in range(1, k_cintas + 1):
                        ks = str(k)
                        r_el = tr_el.find(f"read[@tape='{ks}']")
                        w_el = tr_el.find(f"write[@tape='{ks}']")
                        m_el = tr_el.find(f"move[@tape='{ks}']")
                        leidos.append("" if (r_el is None or r_el.text is None) else r_el.text.strip())
                        escritos.append("" if (w_el is None or w_el.text is None) else w_el.text.strip())
                        movs.append("S" if (m_el is None or not (m_el.text or "").strip()) else m_el.text.strip().upper())
                tr_obj = _TransicionInternaJFLAP(
                    destino=to.strip(),
                    leidos=tuple(leidos),
                    escritos=tuple(escritos),
                    desps=tuple(_desplazamiento_mov(m) for m in movs),
                    movs=tuple(movs),
                )
                tr_por_est.setdefault(frm.strip(), []).append(tr_obj)

            tr_fijo = {k: tuple(v) for k, v in tr_por_est.items()}
            indice_1c: dict[str, tuple[dict[str, _TransicionInternaJFLAP], tuple[_TransicionInternaJFLAP, ...]]] = {}
            if k_cintas == 1:
                for est_id, lista in tr_fijo.items():
                    exactos: dict[str, _TransicionInternaJFLAP] = {}
                    comodines: list[_TransicionInternaJFLAP] = []
                    for tr_o in lista:
                        pat = tr_o.leidos[0]
                        if pat == "~" or (len(pat) >= 2 and pat[0] == "!"):
                            comodines.append(tr_o)
                        else:
                            exactos[pat] = tr_o
                    indice_1c[est_id] = (exactos, tuple(comodines))
            return _SubMaquinaJFLAP(
                nombre_tag=tag_nom,
                estados=estados,
                inicial=inicial,
                finales=frozenset(finales),
                transiciones=tr_fijo,
                indice_1c=indice_1c,
            )

        # Detectar si tiene Building Blocks reales (transiciones block="true" o submáquinas con contenido)
        trs_top = aut.findall("transition")
        tiene_block_trs = any(tr_el.attrib.get("block") == "true" for tr_el in trs_top)
        blks_top = aut.findall("block")
        sub_con_contenido: dict[str, ET.Element] = {}
        for child in aut:
            if child.tag not in ("block", "state", "transition", "note"):
                if child.findall("block") or child.findall("state") or child.findall("transition"):
                    sub_con_contenido[child.tag] = child

        es_bloques = bool(blks_top and (tiene_block_trs or sub_con_contenido))
        if not es_bloques:
            plana = _parse_submaquina(aut, path.stem, num_cintas)
            return cls(
                nombre_archivo=path.name,
                num_cintas=num_cintas,
                es_bloques=False,
                bloques={},
                bloque_a_tag={},
                bloque_inicial="",
                bloques_finales=frozenset(),
                transiciones_bloque={},
                submaquinas={},
                maquina_plana=plana,
                modo_transductor_ar=False,
            )

        bloques: dict[str, str] = {}
        bloque_a_tag: dict[str, str] = {}
        bloque_inicial = ""
        bloques_finales: set[str] = set()
        for blk in blks_top:
            bid = blk.attrib["id"]
            bnom = (blk.attrib.get("name") or f"B{bid}").strip()
            btag = (blk.findtext("tag") or f"Machine{bid}").strip()
            bloques[bid] = bnom
            bloque_a_tag[bid] = btag
            if blk.find("initial") is not None:
                bloque_inicial = bid
            if blk.find("final") is not None:
                bloques_finales.add(bid)

        trs_blk: dict[str, list[tuple[str, str]]] = {}
        for tr_el in trs_top:
            frm = tr_el.findtext("from")
            to = tr_el.findtext("to")
            if frm is None or to is None:
                continue
            r_el = tr_el.find("read")
            pat = "" if (r_el is None or r_el.text is None) else r_el.text.strip()
            trs_blk.setdefault(frm.strip(), []).append((pat, to.strip()))

        submaquinas: dict[str, _SubMaquinaJFLAP] = {}
        for tag_nom, el_sub in sub_con_contenido.items():
            submaquinas[tag_nom] = _parse_submaquina(el_sub, tag_nom, num_cintas)

        nombres_finales = {bloques[b].lower() for b in bloques_finales}
        modo_ar = ("accept" in nombres_finales and "reject" in nombres_finales)

        return cls(
            nombre_archivo=path.name,
            num_cintas=num_cintas,
            es_bloques=True,
            bloques=bloques,
            bloque_a_tag=bloque_a_tag,
            bloque_inicial=bloque_inicial,
            bloques_finales=frozenset(bloques_finales),
            transiciones_bloque={k: tuple(v) for k, v in trs_blk.items()},
            submaquinas=submaquinas,
            maquina_plana=None,
            modo_transductor_ar=modo_ar,
        )

    def normalizar_entradas(self, entradas: str | list[str] | tuple[str, ...]) -> tuple[str, ...]:
        if isinstance(entradas, str):
            return tuple([entradas] + [""] * (self.num_cintas - 1))
        lista = list(entradas)
        if len(lista) < self.num_cintas:
            lista.extend([""] * (self.num_cintas - len(lista)))
        return tuple(str(x) for x in lista[: self.num_cintas])

    def _buscar_transicion_1c(
        self,
        sub: _SubMaquinaJFLAP,
        est_id: str,
        sym: str,
    ) -> _TransicionInternaJFLAP | None:
        par = sub.indice_1c.get(est_id)
        if par is None:
            return None
        exactos, comodines = par
        tr = exactos.get(sym)
        if tr is not None:
            return tr
        for cand in comodines:
            if _coincide_lectura_jflap(cand.leidos[0], sym):
                return cand
        return None

    def _buscar_transicion_kc(
        self,
        sub: _SubMaquinaJFLAP,
        est_id: str,
        syms: tuple[str, ...],
    ) -> _TransicionInternaJFLAP | None:
        lista = sub.transiciones.get(est_id)
        if not lista:
            return None
        for cand in lista:
            ok = True
            for pat, s in zip(cand.leidos, syms):
                if not _coincide_lectura_jflap(pat, s):
                    ok = False
                    break
            if ok:
                return cand
        return None

    def _buscar_transicion_bloque(self, blk_id: str, sym: str) -> str | None:
        lista = self.transiciones_bloque.get(blk_id)
        if not lista:
            return None
        for pat, dest in lista:
            if _coincide_lectura_jflap(pat, sym):
                return dest
        return None

    def _evaluar_veredicto_parada(
        self,
        bloque_id: str,
        estado_id: str,
        cintas: list[dict[int, str]],
        cabezas: list[int],
    ) -> tuple[str, bool, str | None]:
        if self.es_bloques:
            nom_blk = self.bloques.get(bloque_id, "")
            bajo_cab = cintas[0].get(cabezas[0], "")
            if self.modo_transductor_ar:
                if nom_blk.lower() == "accept" or bajo_cab == "A":
                    return VEREDICTO_ACEPTADA, True, "A"
                if nom_blk.lower() == "reject" or bajo_cab == "R":
                    return VEREDICTO_RECHAZADA, False, "R"
                return VEREDICTO_RECHAZADA, False, (bajo_cab or None)
            es_fin = bloque_id in self.bloques_finales
            return (VEREDICTO_ACEPTADA if es_fin else VEREDICTO_RECHAZADA), es_fin, None

        assert self.maquina_plana is not None
        es_fin = estado_id in self.maquina_plana.finales
        return (VEREDICTO_ACEPTADA if es_fin else VEREDICTO_RECHAZADA), es_fin, None

    def simular(
        self,
        entradas: str | list[str] | tuple[str, ...],
        limite_pasos: int = LIMITE_PASOS_MTU_DEFECTO,
        guardar_traza: bool = False,
        modo_traza: str = "bloque",  # "bloque" | "paso"
        max_traza: int = 300,
    ) -> ResultadoSimulacionJFLAP:
        """Simula la MT/MTU `.jff` respetando `limite_pasos` (devuelve `INCONCLUSO` si lo alcanza)."""
        limite = max(1, int(limite_pasos))
        ents = self.normalizar_entradas(entradas)
        k = self.num_cintas
        cintas: list[dict[int, str]] = [
            {i: ch for i, ch in enumerate(txt)} for txt in ents
        ]
        cabezas: list[int] = [0] * k
        min_vis: list[int] = [0] * k
        max_vis: list[int] = [max(0, len(txt) - 1) for txt in ents]

        traza: list[PasoSimulacionJFLAP] = []
        traza_truncada = False
        pasos = 0
        bloques_ej = 0

        def _vistas_actuales() -> tuple[VistaCinta, ...]:
            return tuple(
                _construir_vista_cinta(i + 1, cintas[i], cabezas[i], "□", min_vis[i], max_vis[i], radio_ventana=36)
                for i in range(k)
            )

        if self.es_bloques:
            blk_id = self.bloque_inicial
            tag = self.bloque_a_tag[blk_id]
            sub = self.submaquinas.get(tag)
            est_id = sub.inicial if sub else ""
            if guardar_traza:
                traza.append(
                    PasoSimulacionJFLAP(
                        numero_paso=0,
                        numero_bloque=0,
                        bloque_actual=self.bloques[blk_id],
                        estado_actual=sub.estados[est_id] if (sub and est_id) else self.bloques[blk_id],
                        cintas=_vistas_actuales(),
                        operacion_texto=f"Inicio en bloque '{self.bloques[blk_id]}'",
                        veredicto_paso=VEREDICTO_EN_PROGRESO,
                    )
                )

            c0 = cintas[0]
            cab0 = 0
            min0 = min_vis[0]
            max0 = max_vis[0]
            detenida = False
            submaquinas = self.submaquinas
            bloque_a_tag = self.bloque_a_tag
            trans_blk = self.transiciones_bloque
            bloques_nom = self.bloques

            while True:
                sym = c0.get(cab0, "")
                # 1) Si el bloque actual tiene submáquina, intentar transición interna
                if sub is not None and est_id:
                    par = sub.indice_1c.get(est_id)
                    tr = None
                    if par is not None:
                        exactos, comodines = par
                        tr = exactos.get(sym)
                        if tr is None and comodines:
                            for cand in comodines:
                                pat = cand.leidos[0]
                                if pat == "~":
                                    tr = cand
                                    break
                                exc = pat[1:]
                                if (exc == "□" and sym != "") or (exc != "□" and sym != exc):
                                    tr = cand
                                    break
                    if tr is not None:
                        if pasos >= limite:
                            break
                        w_sym = tr.escritos[0]
                        if w_sym != "~":
                            if w_sym == "":
                                c0.pop(cab0, None)
                            else:
                                c0[cab0] = w_sym
                        cab0 += tr.desps[0]
                        if cab0 < min0:
                            min0 = cab0
                        elif cab0 > max0:
                            max0 = cab0
                        est_id = tr.destino
                        pasos += 1

                        if guardar_traza and modo_traza == "paso":
                            if len(traza) < max_traza:
                                cabezas[0], min_vis[0], max_vis[0] = cab0, min0, max0
                                traza.append(
                                    PasoSimulacionJFLAP(
                                        numero_paso=pasos,
                                        numero_bloque=bloques_ej,
                                        bloque_actual=bloques_nom[blk_id],
                                        estado_actual=sub.estados[est_id],
                                        cintas=_vistas_actuales(),
                                        operacion_texto=(
                                            f"[{bloques_nom[blk_id]}] leyó '{sym or '□'}' → "
                                            f"escribió '{w_sym or '□'}', movió {tr.movs[0]} → {sub.estados[est_id]}"
                                        ),
                                    )
                                )
                            else:
                                traza_truncada = True
                        continue

                    # Sin transición interna: solo puede salir del bloque si está en estado final interno
                    if est_id not in sub.finales:
                        detenida = True
                        break

                # 2) Transición a nivel de bloque (cuando sub es None o terminó en estado final interno)
                dest_blk = None
                lista_b = trans_blk.get(blk_id)
                if lista_b:
                    for pat, cand_b in lista_b:
                        if _coincide_lectura_jflap(pat, sym):
                            dest_blk = cand_b
                            break

                if dest_blk is None:
                    detenida = True
                    break

                if pasos >= limite:
                    break

                blk_ant_nom = bloques_nom[blk_id]
                blk_id = dest_blk
                tag = bloque_a_tag[blk_id]
                sub = submaquinas.get(tag)
                est_id = sub.inicial if sub else ""
                pasos += 1
                bloques_ej += 1

                if guardar_traza:
                    if len(traza) < max_traza:
                        cabezas[0], min_vis[0], max_vis[0] = cab0, min0, max0
                        traza.append(
                            PasoSimulacionJFLAP(
                                numero_paso=pasos,
                                numero_bloque=bloques_ej,
                                bloque_actual=bloques_nom[blk_id],
                                estado_actual=sub.estados[est_id] if (sub and est_id) else bloques_nom[blk_id],
                                cintas=_vistas_actuales(),
                                operacion_texto=(
                                    f"Cambio de bloque: {blk_ant_nom} --['{sym or '□'}']--> {bloques_nom[blk_id]}"
                                ),
                            )
                        )
                    else:
                        traza_truncada = True

            cabezas[0], min_vis[0], max_vis[0] = cab0, min0, max0
            vistas_fin = _vistas_actuales()
            if detenida:
                veredicto, aceptada, trans_ar = self._evaluar_veredicto_parada(blk_id, est_id, cintas, cabezas)
            else:
                veredicto, aceptada, trans_ar = VEREDICTO_INCONCLUSO, None, None

            if guardar_traza and traza:
                ult = traza[-1]
                traza[-1] = PasoSimulacionJFLAP(
                    numero_paso=pasos,
                    numero_bloque=bloques_ej,
                    bloque_actual=bloques_nom[blk_id],
                    estado_actual=sub.estados[est_id] if (sub and est_id) else bloques_nom[blk_id],
                    cintas=vistas_fin,
                    operacion_texto=ult.operacion_texto,
                    veredicto_paso=veredicto,
                )

            return ResultadoSimulacionJFLAP(
                nombre_archivo=self.nombre_archivo,
                num_cintas=k,
                es_bloques=True,
                entradas=ents,
                veredicto=veredicto,
                aceptada=aceptada,
                detenida=detenida,
                veredicto_transductor=trans_ar,
                bloque_final=bloques_nom[blk_id],
                estado_final=sub.estados[est_id] if (sub and est_id) else bloques_nom[blk_id],
                pasos_ejecutados=pasos,
                bloques_ejecutados=bloques_ej,
                limite_pasos=limite,
                cintas_finales=vistas_fin,
                traza=traza,
                traza_truncada=traza_truncada,
            )

        # Máquina plana (1 cinta o multicinta, ej. Copstein–Melo 4 cintas)
        assert self.maquina_plana is not None
        plana = self.maquina_plana
        est_id = plana.inicial
        detenida = False

        if guardar_traza:
            traza.append(
                PasoSimulacionJFLAP(
                    numero_paso=0,
                    numero_bloque=0,
                    bloque_actual=self.nombre_archivo,
                    estado_actual=plana.estados[est_id],
                    cintas=_vistas_actuales(),
                    operacion_texto="Inicio (cabezas en posición 0)",
                    veredicto_paso=VEREDICTO_EN_PROGRESO,
                )
            )

        while True:
            syms = tuple(cintas[i].get(cabezas[i], "") for i in range(k))
            tr = (
                self._buscar_transicion_1c(plana, est_id, syms[0])
                if k == 1
                else self._buscar_transicion_kc(plana, est_id, syms)
            )
            if tr is None:
                detenida = True
                break
            if pasos >= limite:
                break

            for i in range(k):
                w_s = tr.escritos[i]
                if w_s != "~":
                    if w_s == "":
                        cintas[i].pop(cabezas[i], None)
                    else:
                        cintas[i][cabezas[i]] = w_s
                cabezas[i] += tr.desps[i]
                if cabezas[i] < min_vis[i]:
                    min_vis[i] = cabezas[i]
                elif cabezas[i] > max_vis[i]:
                    max_vis[i] = cabezas[i]
            est_id = tr.destino
            pasos += 1

            if guardar_traza:
                if len(traza) < max_traza:
                    traza.append(
                        PasoSimulacionJFLAP(
                            numero_paso=pasos,
                            numero_bloque=0,
                            bloque_actual=self.nombre_archivo,
                            estado_actual=plana.estados[est_id],
                            cintas=_vistas_actuales(),
                            operacion_texto=(
                                f"Estado {plana.estados[est_id]} | movs=({', '.join(tr.movs)})"
                            ),
                        )
                    )
                else:
                    traza_truncada = True

        vistas_fin = _vistas_actuales()
        if detenida:
            veredicto, aceptada, trans_ar = self._evaluar_veredicto_parada("", est_id, cintas, cabezas)
        else:
            veredicto, aceptada, trans_ar = VEREDICTO_INCONCLUSO, None, None

        if guardar_traza and traza:
            ult = traza[-1]
            traza[-1] = PasoSimulacionJFLAP(
                numero_paso=pasos,
                numero_bloque=0,
                bloque_actual=self.nombre_archivo,
                estado_actual=plana.estados[est_id],
                cintas=vistas_fin,
                operacion_texto=ult.operacion_texto,
                veredicto_paso=veredicto,
            )

        return ResultadoSimulacionJFLAP(
            nombre_archivo=self.nombre_archivo,
            num_cintas=k,
            es_bloques=False,
            entradas=ents,
            veredicto=veredicto,
            aceptada=aceptada,
            detenida=detenida,
            veredicto_transductor=trans_ar,
            bloque_final=plana.estados[est_id],
            estado_final=plana.estados[est_id],
            pasos_ejecutados=pasos,
            bloques_ejecutados=0,
            limite_pasos=limite,
            cintas_finales=vistas_fin,
            traza=traza,
            traza_truncada=traza_truncada,
        )


class ControladorSimulacionJFLAP:
    """Controlador interactivo paso a paso para una MTU `.jff` (1 cinta, bloques o multicinta).

    Permite avanzar 1 transición atómica (`Step…`), avanzar hasta el siguiente bloque
    (`Step by BuildingBlock`), retroceder y ejecutar de corrido respetando `limite_pasos`.
    """

    def __init__(
        self,
        maquina: MaquinaTuringJFLAP,
        entradas: str | list[str] | tuple[str, ...],
        limite_pasos: int = LIMITE_PASOS_MTU_DEFECTO,
    ) -> None:
        self.maquina = maquina
        self.entradas = maquina.normalizar_entradas(entradas)
        self.limite_pasos = max(1, int(limite_pasos))
        self.reiniciar()

    def reiniciar(self) -> PasoSimulacionJFLAP:
        k = self.maquina.num_cintas
        self._cintas: list[dict[int, str]] = [
            {i: ch for i, ch in enumerate(txt)} for txt in self.entradas
        ]
        self._cabezas: list[int] = [0] * k
        self._min_vis: list[int] = [0] * k
        self._max_vis: list[int] = [max(0, len(txt) - 1) for txt in self.entradas]
        self._paso = 0
        self._bloques = 0
        self._veredicto: str | None = None
        self._veredicto_transductor: str | None = None
        if self.maquina.es_bloques:
            self._blk_id = self.maquina.bloque_inicial
            tag = self.maquina.bloque_a_tag[self._blk_id]
            sub = self.maquina.submaquinas.get(tag)
            self._est_id = sub.inicial if sub else ""
        else:
            assert self.maquina.maquina_plana is not None
            self._blk_id = ""
            self._est_id = self.maquina.maquina_plana.inicial

        self._snapshots: list[tuple] = []
        paso0 = self._construir_paso("Inicio (cabezas en posición 0)")
        self._historial: list[PasoSimulacionJFLAP] = [paso0]
        return paso0

    @property
    def paso_actual(self) -> int:
        return self._paso

    @property
    def bloques_actuales(self) -> int:
        return self._bloques

    @property
    def veredicto(self) -> str | None:
        return self._veredicto

    @property
    def veredicto_transductor(self) -> str | None:
        return self._veredicto_transductor

    @property
    def terminado(self) -> bool:
        return self._veredicto is not None

    @property
    def historial(self) -> list[PasoSimulacionJFLAP]:
        return list(self._historial)

    def instantanea(self) -> PasoSimulacionJFLAP:
        return self._historial[-1]

    def _nombre_bloque_y_estado(self) -> tuple[str, str]:
        if self.maquina.es_bloques:
            bnom = self.maquina.bloques.get(self._blk_id, "")
            sub = self.maquina.submaquinas.get(self.maquina.bloque_a_tag.get(self._blk_id, ""))
            enom = sub.estados[self._est_id] if (sub and self._est_id in sub.estados) else bnom
            return bnom, enom
        assert self.maquina.maquina_plana is not None
        enom = self.maquina.maquina_plana.estados.get(self._est_id, self._est_id)
        return self.maquina.nombre_archivo, enom

    def _construir_paso(self, op_txt: str) -> PasoSimulacionJFLAP:
        vistas = tuple(
            _construir_vista_cinta(
                i + 1, self._cintas[i], self._cabezas[i], "□", self._min_vis[i], self._max_vis[i], radio_ventana=36
            )
            for i in range(self.maquina.num_cintas)
        )
        bnom, enom = self._nombre_bloque_y_estado()
        ver = self._veredicto if self._veredicto is not None else VEREDICTO_EN_PROGRESO
        return PasoSimulacionJFLAP(
            numero_paso=self._paso,
            numero_bloque=self._bloques,
            bloque_actual=bnom,
            estado_actual=enom,
            cintas=vistas,
            operacion_texto=op_txt,
            veredicto_paso=ver,
        )

    def _guardar_snapshot(self) -> None:
        self._snapshots.append(
            (
                [dict(c) for c in self._cintas],
                list(self._cabezas),
                list(self._min_vis),
                list(self._max_vis),
                self._paso,
                self._bloques,
                self._blk_id,
                self._est_id,
                self._veredicto,
                self._veredicto_transductor,
            )
        )
        if len(self._snapshots) > 120:
            self._snapshots.pop(0)

    def _paso_atomico(self) -> tuple[bool, bool, str]:
        """Ejecuta una transición atómica. Devuelve `(avanzo, cambio_bloque, operacion_texto)`."""
        if self._veredicto is not None:
            return False, False, ""

        k = self.maquina.num_cintas
        if self.maquina.es_bloques:
            tag = self.maquina.bloque_a_tag[self._blk_id]
            sub = self.maquina.submaquinas.get(tag)
            sym = self._cintas[0].get(self._cabezas[0], "")
            if sub is not None and self._est_id:
                tr = self.maquina._buscar_transicion_1c(sub, self._est_id, sym)
                if tr is not None:
                    if self._paso >= self.limite_pasos:
                        self._veredicto = VEREDICTO_INCONCLUSO
                        return False, False, "Límite de pasos alcanzado (INCONCLUSO)"
                    w_s = tr.escritos[0]
                    if w_s != "~":
                        if w_s == "":
                            self._cintas[0].pop(self._cabezas[0], None)
                        else:
                            self._cintas[0][self._cabezas[0]] = w_s
                    self._cabezas[0] += tr.desps[0]
                    self._min_vis[0] = min(self._min_vis[0], self._cabezas[0])
                    self._max_vis[0] = max(self._max_vis[0], self._cabezas[0])
                    self._est_id = tr.destino
                    self._paso += 1
                    bnom = self.maquina.bloques[self._blk_id]
                    op = (
                        f"[{bnom}] leyó '{sym or '□'}' → escribió '{w_s or '□'}', "
                        f"movió {tr.movs[0]} → {sub.estados[self._est_id]}"
                    )
                    return True, False, op
                if self._est_id not in sub.finales:
                    ver, _, tr_ar = self.maquina._evaluar_veredicto_parada(
                        self._blk_id, self._est_id, self._cintas, self._cabezas
                    )
                    self._veredicto = ver
                    self._veredicto_transductor = tr_ar
                    return False, False, f"Detenida en {self.maquina.bloques[self._blk_id]} ({ver})"

            dest_blk = self.maquina._buscar_transicion_bloque(self._blk_id, sym)
            if dest_blk is None:
                ver, _, tr_ar = self.maquina._evaluar_veredicto_parada(
                    self._blk_id, self._est_id, self._cintas, self._cabezas
                )
                self._veredicto = ver
                self._veredicto_transductor = tr_ar
                return False, False, f"Detenida en bloque '{self.maquina.bloques[self._blk_id]}' ({ver})"

            if self._paso >= self.limite_pasos:
                self._veredicto = VEREDICTO_INCONCLUSO
                return False, False, "Límite de pasos alcanzado (INCONCLUSO)"

            ant = self.maquina.bloques[self._blk_id]
            self._blk_id = dest_blk
            new_sub = self.maquina.submaquinas.get(self.maquina.bloque_a_tag[self._blk_id])
            self._est_id = new_sub.inicial if new_sub else ""
            self._paso += 1
            self._bloques += 1
            op = f"Cambio de bloque: {ant} --['{sym or '□'}']--> {self.maquina.bloques[self._blk_id]}"
            return True, True, op

        # Máquina plana (1 o k cintas)
        assert self.maquina.maquina_plana is not None
        plana = self.maquina.maquina_plana
        syms = tuple(self._cintas[i].get(self._cabezas[i], "") for i in range(k))
        tr = (
            self.maquina._buscar_transicion_1c(plana, self._est_id, syms[0])
            if k == 1
            else self.maquina._buscar_transicion_kc(plana, self._est_id, syms)
        )
        if tr is None:
            ver, _, tr_ar = self.maquina._evaluar_veredicto_parada(
                "", self._est_id, self._cintas, self._cabezas
            )
            self._veredicto = ver
            self._veredicto_transductor = tr_ar
            return False, False, f"Detenida en {plana.estados[self._est_id]} ({ver})"

        if self._paso >= self.limite_pasos:
            self._veredicto = VEREDICTO_INCONCLUSO
            return False, False, "Límite de pasos alcanzado (INCONCLUSO)"

        for i in range(k):
            w_s = tr.escritos[i]
            if w_s != "~":
                if w_s == "":
                    self._cintas[i].pop(self._cabezas[i], None)
                else:
                    self._cintas[i][self._cabezas[i]] = w_s
            self._cabezas[i] += tr.desps[i]
            self._min_vis[i] = min(self._min_vis[i], self._cabezas[i])
            self._max_vis[i] = max(self._max_vis[i], self._cabezas[i])
        self._est_id = tr.destino
        self._paso += 1
        op = f"→ {plana.estados[self._est_id]} | movs=({', '.join(tr.movs)})"
        return True, False, op

    def avanzar(self, pasos: int = 1) -> PasoSimulacionJFLAP:
        """Avanza `pasos` transiciones atómicas (equivalente a `Input → Step…` en JFLAP)."""
        if self._veredicto is not None:
            return self.instantanea()
        self._guardar_snapshot()
        ult_op = self._historial[-1].operacion_texto
        for _ in range(max(1, int(pasos))):
            avanzo, _, op = self._paso_atomico()
            if op:
                ult_op = op
            if not avanzo:
                break
        paso_n = self._construir_paso(ult_op)
        self._historial.append(paso_n)
        return paso_n

    def avanzar_bloque(self) -> PasoSimulacionJFLAP:
        """Avanza hasta el siguiente cambio de bloque (equivalente a `Step by BuildingBlock`)."""
        if self._veredicto is not None:
            return self.instantanea()
        if not self.maquina.es_bloques:
            return self.avanzar(1)
        self._guardar_snapshot()
        ult_op = self._historial[-1].operacion_texto
        while True:
            avanzo, cambio_blk, op = self._paso_atomico()
            if op:
                ult_op = op
            if not avanzo or cambio_blk:
                break
        paso_n = self._construir_paso(ult_op)
        self._historial.append(paso_n)
        return paso_n

    def retroceder(self) -> PasoSimulacionJFLAP:
        """Retrocede al paso/bloque anterior guardado."""
        if not self._snapshots:
            return self.instantanea()
        (
            self._cintas,
            self._cabezas,
            self._min_vis,
            self._max_vis,
            self._paso,
            self._bloques,
            self._blk_id,
            self._est_id,
            self._veredicto,
            self._veredicto_transductor,
        ) = self._snapshots.pop()
        if len(self._historial) > 1:
            self._historial.pop()
        return self.instantanea()

    def ejecutar_de_corrido(self) -> PasoSimulacionJFLAP:
        """Ejecuta hasta detenerse o alcanzar `limite_pasos`."""
        if self._veredicto is not None:
            return self.instantanea()
        self._guardar_snapshot()
        res = self.maquina.simular(
            self.entradas,
            limite_pasos=self.limite_pasos,
            guardar_traza=True,
            modo_traza="bloque" if self.maquina.es_bloques else "paso",
            max_traza=200,
        )
        # Sincronizar estado final del controlador desde el resultado rápido
        self._paso = res.pasos_ejecutados
        self._bloques = res.bloques_ejecutados
        self._veredicto = res.veredicto
        self._veredicto_transductor = res.veredicto_transductor
        for i, vc in enumerate(res.cintas_finales):
            self._cintas[i] = {pos: sym for pos, sym in vc.celdas if sym != "□"}
            self._cabezas[i] = vc.cabeza
            self._min_vis[i] = vc.min_indice
            self._max_vis[i] = vc.max_indice
        if res.traza:
            self._historial = list(res.traza)
            return self._historial[-1]
        paso_f = self._construir_paso(f"Finalizado: {res.veredicto}")
        self._historial.append(paso_f)
        return paso_f


# ---------------------------------------------------------------------------
# 4. Ejecución integrada y comparación MTU (.jff) vs. Simulador Directo (P8)
# ---------------------------------------------------------------------------

@dataclass
class ResultadoComparacionMTU:
    """Resultado paralelo de ejecutar M(w) directamente (P8) y U(⟨M, w⟩) con la MTU `.jff`."""

    decodificacion: ResultadoDecodificacionMTUP9
    resultado_directo: ResultadoSimulacionMT
    resultado_mtu: ResultadoSimulacionJFLAP
    cinta_simulada_extraida: str
    coincide_veredicto: bool
    coincide_cinta: bool


def cargar_mtu_practica9(ruta: str | Path = RUTA_MTU_P9_DEFECTO) -> MaquinaTuringJFLAP:
    """Carga el archivo `.jff` oficial de la MTU de la Práctica 9."""
    return MaquinaTuringJFLAP.cargar_jff(ruta)


def simular_y_comparar_p9(
    codigo: str,
    mtu: MaquinaTuringJFLAP | None = None,
    ruta_mtu: str | Path = RUTA_MTU_P9_DEFECTO,
    limite_pasos_mt: int = LIMITE_PASOS_DEFECTO,
    limite_pasos_mtu: int = LIMITE_PASOS_MTU_DEFECTO,
    mapa_estados_inv: dict[int, str] | None = None,
    mapa_simbolos_inv: dict[int, str] | None = None,
    guardar_traza_mtu: bool = True,
) -> ResultadoComparacionMTU:
    """Decodifica ⟨M, w⟩, ejecuta M sobre w (P8) y la MTU `.jff` sobre ⟨M, w⟩, y compara ambos."""
    dec = decodificar_esquema_p9(
        codigo,
        mapa_estados_inv=mapa_estados_inv,
        mapa_simbolos_inv=mapa_simbolos_inv,
    )
    maquina_u = mtu if mtu is not None else cargar_mtu_practica9(ruta_mtu)
    res_dir = dec.maquina.simular(dec.entrada, limite_pasos=limite_pasos_mt, guardar_traza=True)
    res_u = maquina_u.simular(
        dec.codigo_completo,
        limite_pasos=limite_pasos_mtu,
        guardar_traza=guardar_traza_mtu,
        modo_traza="bloque" if maquina_u.es_bloques else "paso",
        max_traza=250,
    )
    cinta_u_raw = res_u.cintas_finales[0].contenido_limpio if res_u.cintas_finales else ""
    cinta_sim = extraer_cinta_simulada_desde_mtu(
        cinta_u_raw,
        dec.inverso_simbolos,
        simbolo_blanco=dec.maquina.simbolo_blanco,
    )
    coincide_ver = res_dir.veredicto == res_u.veredicto
    coincide_cinta = (cinta_sim == res_dir.contenido_final_cinta) if res_u.detenida else True
    return ResultadoComparacionMTU(
        decodificacion=dec,
        resultado_directo=res_dir,
        resultado_mtu=res_u,
        cinta_simulada_extraida=cinta_sim,
        coincide_veredicto=coincide_ver,
        coincide_cinta=coincide_cinta,
    )
