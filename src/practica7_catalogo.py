"""Módulo `practica7_catalogo.py`: Catálogo de casos y generador de archivos `.jff` — Práctica 7.

Reúne todos los casos de la **Práctica 7** y de la **6.ª Lista de Problemas y Ejercicios (2027-1)**:
- Ejemplo de clase (`L = {a^n b^n | n >= 0}`): los tres modelos (ADP inicial, GIC obtenida y
  ADP reconstruido) con pruebas obligatorias en `λ`, `ab`, `aabb` (aceptadas) y `abab`, `aabbab` (rechazadas).
- ADP → GIC: Reactivos **368** (Figura 1) y **369** (Figura 2) de la Lista 6, incluyendo sus copias
  normalizadas para *Convert to Grammar* de JFLAP 7.1 (fondo `Z`, único final `qf`, pop=1, push ∈ {0, 2}).
- GIC → ADP: Reactivos **377** (FNG en notación BNF), **378**, **379** y **380** de la Lista 6.
- Puntaje adicional (Ej. 1): Autómata de pila original `L = {a^n b^{n+1} | n >= 0}` distinto del
  ejemplo de clase, con conversión manual a GIC, normalización JFLAP y ADP reconstruido.

Python puro (sin dependencias de Flet ni bibliotecas externas de grafos).
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

try:
    from equivalencia_gic_pda import (
        convertir_gic_a_pda,
        convertir_pda_a_gic,
        normalizar_pda_para_jflap,
        parsear_gramatica_texto,
    )
    from gramaticas import GramaticaIC, Produccion, guardar_gramatica_jff
    from pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        AutomataPila,
        TransicionPila,
        guardar_pda,
    )
except ImportError:  # pragma: no cover
    from src.equivalencia_gic_pda import (
        convertir_gic_a_pda,
        convertir_pda_a_gic,
        normalizar_pda_para_jflap,
        parsear_gramatica_texto,
    )
    from src.gramaticas import GramaticaIC, Produccion, guardar_gramatica_jff
    from src.pda import (
        CRITERIO_ESTADO_FINAL,
        CRITERIO_PILA_VACIA,
        AutomataPila,
        TransicionPila,
        guardar_pda,
    )


RAIZ_PROYECTO = Path(__file__).resolve().parent.parent
DIR_PDA_P7 = RAIZ_PROYECTO / "automatas" / "practica7"
DIR_GIC_P7 = RAIZ_PROYECTO / "gramaticas" / "practica7"


@dataclass(frozen=True)
class CasoCatalogoPractica7:
    """Especificación completa de un caso de equivalencia GIC ↔ ADP de la Práctica 7."""

    clave: str
    reactivo: str
    titulo: str
    direccion: str  # "adp_a_gic" | "gic_a_adp" | "ciclo_completo"
    lenguaje: str
    descripcion: str
    gramatica: GramaticaIC
    pda_principal: AutomataPila
    pda_secundario: AutomataPila | None  # Copia normalizada JFLAP o ADP reconstruido/estándar
    cadenas_aceptadas: tuple[str, ...]
    cadenas_rechazadas: tuple[str, ...]
    cadena_demo_aceptada: str
    cadena_demo_rechazada: str
    archivo_gic_jff: str
    archivo_pda_jff: str
    archivo_pda_sec_jff: str | None = None
    texto_fuente_gramatica: str = ""
    modo_gic_a_pda: str = "estandar"


# =============================================================================
# CONSTRUCTORES DE LOS CASOS DE LA PRÁCTICA 7 Y LISTA 6 (2027-1)
# =============================================================================

def construir_ejemplo_clase_pda() -> AutomataPila:
    """ADP inicial del ejemplo de clase: L = {a^n b^n | n >= 0} (pila vacía, pop=1, push ∈ {0,2})."""
    return AutomataPila(
        estados=["q0", "q1"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "A"],
        inicial="q0",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            TransicionPila("q0", "a", "Z", "AZ", "q0"),
            TransicionPila("q0", "a", "A", "AA", "q0"),
            TransicionPila("q0", "b", "A", "", "q1"),
            TransicionPila("q1", "b", "A", "", "q1"),
            TransicionPila("q0", "", "Z", "", "q1"),
            TransicionPila("q1", "", "Z", "", "q1"),
        ],
        coordenadas={"q0": (220.0, 200.0), "q1": (580.0, 200.0)},
        nombre="ejemplo_clase_anbn_adp_inicial",
        descripcion="Ejemplo de clase: L = {a^n b^n | n >= 0} con aceptación por pila vacía.",
    )


def construir_ejemplo_clase_gic() -> GramaticaIC:
    """GIC simplificada del ejemplo de clase: S -> aSb | λ."""
    return GramaticaIC(
        variables=["S"],
        terminales=["a", "b"],
        inicial="S",
        producciones=[
            Produccion("S", "aSb"),
            Produccion("S", ""),
        ],
    )


def construir_ej368_pda(simbolo_fondo: str = "Z") -> AutomataPila:
    """Lista 6, Ej. 368 (Figura 1): ADP por pila vacía (Z ≡ α0 en JFLAP)."""
    z = simbolo_fondo
    return AutomataPila(
        estados=["A", "B"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=[z, "0", "1"],
        inicial="A",
        simbolo_inicial_pila=z,
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            # Lazo en A
            TransicionPila("A", "0", z, "0", "A"),
            TransicionPila("A", "1", z, "1", "A"),
            TransicionPila("A", "0", "1", "", "A"),
            # Arco A -> B
            TransicionPila("A", "1", "0", "00", "B"),
            TransicionPila("A", "0", "1", "", "B"),
            # Lazo en B
            TransicionPila("B", "0", "0", "", "B"),
            TransicionPila("B", "1", "1", "", "B"),
            # Arco B -> A
            TransicionPila("B", "0", "1", "10", "A"),
            TransicionPila("B", "1", "0", "01", "A"),
        ],
        coordenadas={"A": (230.0, 210.0), "B": (610.0, 210.0)},
        nombre="ej368_adp_pila_vacia",
        descripcion="Lista 6, Ej. 368 (Figura 1): AP por pila vacía con estado inicial A y cima inicial α0.",
    )


def construir_ej369_pda(simbolo_fondo: str = "Z") -> AutomataPila:
    """Lista 6, Ej. 369 (Figura 2): ADP por pila vacía (Z ≡ α0 en JFLAP)."""
    z = simbolo_fondo
    return AutomataPila(
        estados=["A", "B"],
        alfabeto_entrada=["0", "1"],
        alfabeto_pila=[z, "0", "1"],
        inicial="A",
        simbolo_inicial_pila=z,
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            # Lazo en A
            TransicionPila("A", "0", z, "0", "A"),
            TransicionPila("A", "1", z, "1", "A"),
            TransicionPila("A", "1", "1", "", "A"),
            TransicionPila("A", "0", "0", "", "A"),
            # Arco A -> B
            TransicionPila("A", "1", "0", "00", "B"),
            TransicionPila("A", "0", "1", "11", "B"),
            # Lazo en B
            TransicionPila("B", "1", "0", "1", "B"),
            TransicionPila("B", "0", "1", "0", "B"),
            # Arco B -> A
            TransicionPila("B", "1", "1", "11", "A"),
            TransicionPila("B", "0", "0", "00", "A"),
        ],
        coordenadas={"A": (230.0, 210.0), "B": (610.0, 210.0)},
        nombre="ej369_adp_pila_vacia",
        descripcion="Lista 6, Ej. 369 (Figura 2): AP por pila vacía con estado inicial A y cima inicial α0.",
    )


def construir_adp_original_adicional() -> AutomataPila:
    """Puntaje adicional Ej. 1: ADP original para L = {a^n b^{n+1} | n >= 0} (pila vacía, pop=1, push ∈ {0,2})."""
    return AutomataPila(
        estados=["p", "q"],
        alfabeto_entrada=["a", "b"],
        alfabeto_pila=["Z", "A"],
        inicial="p",
        simbolo_inicial_pila="Z",
        aceptacion=[],
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        transiciones=[
            TransicionPila("p", "a", "Z", "AZ", "p"),
            TransicionPila("p", "a", "A", "AA", "p"),
            TransicionPila("p", "b", "A", "", "q"),
            TransicionPila("q", "b", "A", "", "q"),
            TransicionPila("p", "b", "Z", "", "q"),
            TransicionPila("q", "b", "Z", "", "q"),
        ],
        coordenadas={"p": (220.0, 200.0), "q": (580.0, 200.0)},
        nombre="adp_original_anbn1_pila_vacia",
        descripcion="Autómata de pila original (puntaje adicional): L = {a^n b^{n+1} | n >= 0}.",
    )


def construir_gic_original_adicional() -> GramaticaIC:
    """GIC simplificada del autómata original: S -> aSb | b."""
    return GramaticaIC(
        variables=["S"],
        terminales=["a", "b"],
        inicial="S",
        producciones=[
            Produccion("S", "aSb"),
            Produccion("S", "b"),
        ],
    )


BNF_EJ377 = """<S> ::= "a" <S> <B> | "b" <A> | "b" | "d"
<A> ::= "b" <A> | "b"
<B> ::= "c"
"""

TEXTO_EJ378 = """S -> 0S1 | E
E -> 1E0 | S | λ"""

TEXTO_EJ379 = """S -> aEE
E -> aE | bE | a"""

TEXTO_EJ380 = """S -> E1 | S0 | 1S0
E -> 0F0 | 1E | 1
F -> 1 | 0 | SE"""


def obtener_catalogo_practica7() -> list[CasoCatalogoPractica7]:
    """Devuelve todos los casos de la Práctica 7 (ejemplo de clase, Lista 6 y puntaje adicional)."""
    # 1. Ejemplo de clase (ciclo completo ADP -> GIC -> ADP)
    pda_clase_ini = construir_ejemplo_clase_pda()
    gic_clase = construir_ejemplo_clase_gic()
    pda_clase_rec = convertir_gic_a_pda(
        gic_clase,
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        modo="estandar",
        nombre="ejemplo_clase_gic_a_adp_pila_vacia",
    ).pda

    # 2. Ej. 368 (ADP -> GIC)
    pda_368 = construir_ej368_pda("Z")
    norm_368 = normalizar_pda_para_jflap(pda_368, nombre="ej368_jflap_normalizado").pda_normalizado
    gic_368 = convertir_pda_a_gic(pda_368).gramatica_simplificada

    # 3. Ej. 369 (ADP -> GIC)
    pda_369 = construir_ej369_pda("Z")
    norm_369 = normalizar_pda_para_jflap(pda_369, nombre="ej369_jflap_normalizado").pda_normalizado
    gic_369 = convertir_pda_a_gic(pda_369).gramatica_simplificada

    # 4. Ej. 377 (GIC FNG/BNF -> ADP)
    gic_377 = parsear_gramatica_texto(BNF_EJ377, simbolo_inicial="S")
    pda_377_fng = convertir_gic_a_pda(
        gic_377,
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        modo="greibach",
        nombre="ej377_fng_pda_pila_vacia",
    ).pda
    pda_377_est = convertir_gic_a_pda(
        gic_377,
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        modo="estandar",
        nombre="ej377_estandar_pda_pila_vacia",
    ).pda

    # 5. Ej. 378 (GIC -> ADP)
    gic_378 = parsear_gramatica_texto(TEXTO_EJ378, simbolo_inicial="S")
    pda_378 = convertir_gic_a_pda(
        gic_378,
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        modo="estandar",
        nombre="ej378_pda_pila_vacia",
    ).pda
    pda_378_ef = convertir_gic_a_pda(
        gic_378,
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        modo="estandar",
        nombre="ej378_pda_estado_final",
    ).pda

    # 6. Ej. 379 (GIC -> ADP)
    gic_379 = parsear_gramatica_texto(TEXTO_EJ379, simbolo_inicial="S")
    pda_379 = convertir_gic_a_pda(
        gic_379,
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        modo="estandar",
        nombre="ej379_pda_pila_vacia",
    ).pda
    pda_379_ef = convertir_gic_a_pda(
        gic_379,
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        modo="estandar",
        nombre="ej379_pda_estado_final",
    ).pda

    # 7. Ej. 380 (GIC -> ADP)
    gic_380 = parsear_gramatica_texto(TEXTO_EJ380, simbolo_inicial="S")
    pda_380 = convertir_gic_a_pda(
        gic_380,
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        modo="estandar",
        nombre="ej380_pda_pila_vacia",
    ).pda
    pda_380_ef = convertir_gic_a_pda(
        gic_380,
        criterio_aceptacion=CRITERIO_ESTADO_FINAL,
        modo="estandar",
        nombre="ej380_pda_estado_final",
    ).pda

    # 8. Puntaje adicional: Autómata original L = {a^n b^{n+1} | n >= 0}
    pda_orig = construir_adp_original_adicional()
    norm_orig = normalizar_pda_para_jflap(pda_orig, nombre="adp_original_jflap_normalizado").pda_normalizado
    gic_orig = construir_gic_original_adicional()

    return [
        CasoCatalogoPractica7(
            clave="ejemplo_clase",
            reactivo="Ejemplo de clase",
            titulo="Ejemplo de clase: L = {a^n b^n | n ≥ 0} (ADP → GIC → ADP)",
            direccion="ciclo_completo",
            lenguaje="L = {a^n b^n | n ≥ 0}",
            descripcion=(
                "Ciclo completo de equivalencia sobre los tres modelos: ADP inicial, GIC S → aSb | λ "
                "y ADP reconstruido. Todos aceptan λ, ab, aabb y rechazan abab, aabbab."
            ),
            gramatica=gic_clase,
            pda_principal=pda_clase_rec,
            pda_secundario=pda_clase_ini,
            cadenas_aceptadas=("", "ab", "aabb", "aaabbb"),
            cadenas_rechazadas=("abab", "aabbab", "a", "b", "aab", "abb"),
            cadena_demo_aceptada="aabb",
            cadena_demo_rechazada="abab",
            archivo_gic_jff="ejemplo_clase_anbn.jff",
            archivo_pda_jff="ejemplo_clase_gic_a_adp.jff",
            archivo_pda_sec_jff="ejemplo_clase_adp_inicial.jff",
            texto_fuente_gramatica="S -> aSb | λ",
            modo_gic_a_pda="estandar",
        ),
        CasoCatalogoPractica7(
            clave="ej368",
            reactivo="Lista 6 · Ej. 368",
            titulo="Ej. 368 (ADP → GIC): Figura 1 (pila vacía)",
            direccion="adp_a_gic",
            lenguaje="N(M_368) dado por Figura 1",
            descripcion=(
                "Conversión ADP → GIC del autómata por pila vacía de la Figura 1 (9 transiciones) "
                "y copia normalizada para Convert to Grammar de JFLAP 7.1."
            ),
            gramatica=gic_368,
            pda_principal=pda_368,
            pda_secundario=norm_368,
            cadenas_aceptadas=("10", "0100", "01011001", "01110010"),
            cadenas_rechazadas=("", "0", "1", "00", "11", "01", "000", "0101"),
            cadena_demo_aceptada="0100",
            cadena_demo_rechazada="01",
            archivo_gic_jff="ej368_gic_desde_adp.jff",
            archivo_pda_jff="ej368_adp_pila_vacia.jff",
            archivo_pda_sec_jff="ej368_adp_jflap_norm.jff",
            texto_fuente_gramatica="\n".join(gic_368.formatear_reglas()),
        ),
        CasoCatalogoPractica7(
            clave="ej369",
            reactivo="Lista 6 · Ej. 369",
            titulo="Ej. 369 (ADP → GIC): Figura 2 (pila vacía; pruebas 00 y 01)",
            direccion="adp_a_gic",
            lenguaje="N(M_369) dado por Figura 2",
            descripcion=(
                "Conversión ADP → GIC del autómata por pila vacía de la Figura 2 (10 transiciones) "
                "y comprobación explícita de 00 (aceptada) y 01 (rechazada)."
            ),
            gramatica=gic_369,
            pda_principal=pda_369,
            pda_secundario=norm_369,
            cadenas_aceptadas=("00", "11", "010000", "101111", "0111110", "1000001"),
            cadenas_rechazadas=("", "0", "1", "01", "10", "000", "111", "0101"),
            cadena_demo_aceptada="00",
            cadena_demo_rechazada="01",
            archivo_gic_jff="ej369_gic_desde_adp.jff",
            archivo_pda_jff="ej369_adp_pila_vacia.jff",
            archivo_pda_sec_jff="ej369_adp_jflap_norm.jff",
            texto_fuente_gramatica="\n".join(gic_369.formatear_reglas()),
        ),
        CasoCatalogoPractica7(
            clave="ej377",
            reactivo="Lista 6 · Ej. 377",
            titulo="Ej. 377 (GIC FNG/BNF → ADP): a^n (b^+ | d) c^n",
            direccion="gic_a_adp",
            lenguaje="L = {a^n b^m c^n | n ≥ 0, m ≥ 1} ∪ {a^n d c^n | n ≥ 0}",
            descripcion=(
                "Gramática en Forma Normal de Greibach escrita en BNF convertida a ADP por pila vacía "
                "(construcción directa FNG y versión estándar de 4 bloques)."
            ),
            gramatica=gic_377,
            pda_principal=pda_377_fng,
            pda_secundario=pda_377_est,
            cadenas_aceptadas=("d", "b", "bb", "adc", "abc", "abbc", "aadcc", "aabbcc"),
            cadenas_rechazadas=("", "a", "c", "ac", "ab", "bc", "ad", "aadc", "abcc"),
            cadena_demo_aceptada="abbc",
            cadena_demo_rechazada="aadc",
            archivo_gic_jff="ej377_gic_fng.jff",
            archivo_pda_jff="ej377_adp_fng_pila_vacia.jff",
            archivo_pda_sec_jff="ej377_adp_estandar_pila_vacia.jff",
            texto_fuente_gramatica=BNF_EJ377.strip(),
            modo_gic_a_pda="greibach",
        ),
        CasoCatalogoPractica7(
            clave="ej378",
            reactivo="Lista 6 · Ej. 378",
            titulo="Ej. 378 (GIC → ADP): S → 0S1 | E, E → 1E0 | S | λ",
            direccion="gic_a_adp",
            lenguaje="L = {w · comp(w)^R | w ∈ {0, 1}*}",
            descripcion=(
                "GIC con ciclo unitario (S → E → S) y producción λ convertida a ADP por pila vacía."
            ),
            gramatica=gic_378,
            pda_principal=pda_378,
            pda_secundario=pda_378_ef,
            cadenas_aceptadas=("", "01", "10", "0011", "0101", "1010", "1100"),
            cadenas_rechazadas=("0", "1", "00", "11", "0110", "1001", "001"),
            cadena_demo_aceptada="0101",
            cadena_demo_rechazada="0110",
            archivo_gic_jff="ej378_gic.jff",
            archivo_pda_jff="ej378_adp_pila_vacia.jff",
            archivo_pda_sec_jff="ej378_adp_estado_final.jff",
            texto_fuente_gramatica=TEXTO_EJ378,
            modo_gic_a_pda="estandar",
        ),
        CasoCatalogoPractica7(
            clave="ej379",
            reactivo="Lista 6 · Ej. 379",
            titulo="Ej. 379 (GIC → ADP): S → aEE, E → aE | bE | a",
            direccion="gic_a_adp",
            lenguaje="L = a (a + b)* a (a + b)* a",
            descripcion=(
                "GIC ambigua (cadenas que empiezan y terminan en 'a' con al menos tres 'a') "
                "convertida a ADP no determinista por pila vacía."
            ),
            gramatica=gic_379,
            pda_principal=pda_379,
            pda_secundario=pda_379_ef,
            cadenas_aceptadas=("aaa", "abaa", "aaba", "ababa", "aaabaa"),
            cadenas_rechazadas=("", "a", "b", "aa", "aab", "baa", "bab"),
            cadena_demo_aceptada="ababa",
            cadena_demo_rechazada="aab",
            archivo_gic_jff="ej379_gic.jff",
            archivo_pda_jff="ej379_adp_pila_vacia.jff",
            archivo_pda_sec_jff="ej379_adp_estado_final.jff",
            texto_fuente_gramatica=TEXTO_EJ379,
            modo_gic_a_pda="estandar",
        ),
        CasoCatalogoPractica7(
            clave="ej380",
            reactivo="Lista 6 · Ej. 380",
            titulo="Ej. 380 (GIC → ADP): S → E1 | S0 | 1S0 (recursión izquierda)",
            direccion="gic_a_adp",
            lenguaje="L(G_380) con recursión izquierda S → S0 y recursión mutua S ↔ E ↔ F",
            descripcion=(
                "GIC con recursión izquierda (S → S0) convertida a ADP por pila vacía; demuestra "
                "la distinción entre ACEPTADA, RECHAZADA e INCONCLUSO al alcanzar límite de exploración."
            ),
            gramatica=gic_380,
            pda_principal=pda_380,
            pda_secundario=pda_380_ef,
            cadenas_aceptadas=("11", "110", "111", "0101", "0001", "1110", "11100"),
            cadenas_rechazadas=("", "0", "1", "00", "10", "01", "000"),
            cadena_demo_aceptada="0101",
            cadena_demo_rechazada="00",
            archivo_gic_jff="ej380_gic.jff",
            archivo_pda_jff="ej380_adp_pila_vacia.jff",
            archivo_pda_sec_jff="ej380_adp_estado_final.jff",
            texto_fuente_gramatica=TEXTO_EJ380,
            modo_gic_a_pda="estandar",
        ),
        CasoCatalogoPractica7(
            clave="adp_original",
            reactivo="Puntaje adicional · Ej. 1",
            titulo="Autómata original (ADP → GIC): L = {a^n b^{n+1} | n ≥ 0}",
            direccion="adp_a_gic",
            lenguaje="L = {a^n b^{n+1} | n ≥ 0}",
            descripcion=(
                "Autómata de pila original distinto del ejemplo de clase (6 transiciones, pop=1, push ∈ {0, 2}) "
                "convertido manualmente a GIC S → aSb | b y normalizado para JFLAP."
            ),
            gramatica=gic_orig,
            pda_principal=pda_orig,
            pda_secundario=norm_orig,
            cadenas_aceptadas=("b", "abb", "aabbb", "aaabbbb"),
            cadenas_rechazadas=("", "a", "ab", "bb", "aabb", "aba", "aabbbab"),
            cadena_demo_aceptada="aabbb",
            cadena_demo_rechazada="aabb",
            archivo_gic_jff="adp_original_anbn1.jff",
            archivo_pda_jff="adp_original_anbn1_pila_vacia.jff",
            archivo_pda_sec_jff="adp_original_anbn1_jflap_norm.jff",
            texto_fuente_gramatica="S -> aSb | b",
        ),
    ]


def obtener_caso_practica7_por_clave(clave: str) -> CasoCatalogoPractica7:
    for caso in obtener_catalogo_practica7():
        if caso.clave == clave:
            return caso
    raise KeyError(f"No existe el caso de Práctica 7 con clave '{clave}'.")


def generar_todos_los_jff_practica7(
    dir_pda: Path = DIR_PDA_P7,
    dir_gic: Path = DIR_GIC_P7,
) -> tuple[list[Path], list[Path]]:
    """Genera todos los archivos `.jff` de autómatas de pila y gramáticas de la Práctica 7."""
    dir_pda.mkdir(parents=True, exist_ok=True)
    dir_gic.mkdir(parents=True, exist_ok=True)

    rutas_pda: list[Path] = []
    rutas_gic: list[Path] = []

    for caso in obtener_catalogo_practica7():
        r_gic = guardar_gramatica_jff(caso.gramatica, dir_gic / caso.archivo_gic_jff)
        rutas_gic.append(r_gic)

        r_pda = guardar_pda(caso.pda_principal, dir_pda / caso.archivo_pda_jff)
        rutas_pda.append(r_pda)

        if caso.pda_secundario is not None and caso.archivo_pda_sec_jff is not None:
            r_sec = guardar_pda(caso.pda_secundario, dir_pda / caso.archivo_pda_sec_jff)
            rutas_pda.append(r_sec)

    # También guardar la copia normalizada JFLAP del ejemplo de clase (para Convert to Grammar)
    norm_clase = normalizar_pda_para_jflap(
        construir_ejemplo_clase_pda(),
        nombre="ejemplo_clase_adp_jflap_norm",
    ).pda_normalizado
    rutas_pda.append(guardar_pda(norm_clase, dir_pda / "ejemplo_clase_adp_jflap_norm.jff"))

    # Y el ADP reconstruido para el autómata original (ciclo completo)
    pda_orig_rec = convertir_gic_a_pda(
        construir_gic_original_adicional(),
        criterio_aceptacion=CRITERIO_PILA_VACIA,
        modo="estandar",
        nombre="adp_original_gic_a_adp",
    ).pda
    rutas_pda.append(guardar_pda(pda_orig_rec, dir_pda / "adp_original_gic_a_adp.jff"))

    return rutas_pda, rutas_gic


if __name__ == "__main__":
    p_pda, p_gic = generar_todos_los_jff_practica7()
    print(f"Generados {len(p_pda)} archivos .jff de ADP en {DIR_PDA_P7} y {len(p_gic)} de GIC en {DIR_GIC_P7}.")
