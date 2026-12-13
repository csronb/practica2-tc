#!/usr/bin/env bash
# =============================================================================
#  Comprobación de la Práctica 8 · Teoría de la Computación · 2027-1
#
#  Complementa a extras/comprobar.sh (material del profesor, ContenedorV1).
#  Verifica:
#  - Ejercicio 1: Los 16 archivos .jff de la Lista 7 (393–406 de una cinta y
#    407–408 multicinta) con sus cadenas de prueba, funciones y generadoras.
#  - Ejercicio 2: Motor puro `src/turing.py`, expansión bilateral, validación,
#    verificación por lotes, límite de pasos (`INCONCLUSO`) y puntaje adicional
#    (Máquina de Turing Universal de 3 cintas sobre codificación binaria ⟨M, w⟩).
#  - Suite completa de pruebas automatizadas con `pytest`.
#
#  Se ejecuta desde dentro del contenedor:
#      docker compose up -d --build
#      docker compose exec teoria bash
#      bash extras/comprobar_practica8.sh
# =============================================================================
set -uo pipefail

AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RAIZ="$(cd "$AQUI/.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1
ROJO=$'\033[0;31m'; VERDE=$'\033[0;32m'; NEGRITA=$'\033[1m'; FIN=$'\033[0m'
fallos=0

titulo() { printf '\n%s%s%s\n' "$NEGRITA" "$1" "$FIN"; }
ok()     { printf '  %s✓%s %s\n' "$VERDE" "$FIN" "$1"; }
mal()    { printf '  %s✗%s %s\n' "$ROJO" "$FIN" "$1"; fallos=$((fallos + 1)); }

titulo "A · Entorno del curso (extras/comprobar.sh)"
if bash "$AQUI/comprobar.sh"; then ok "Entorno del curso listo."; else mal "Falló la comprobación del entorno."; fi

titulo "B · Ejercicio 1 (16 Máquinas de Turing .jff de la Lista 7: 393–408)"
cd "$RAIZ" || exit 1
python - <<'PY'
import sys
sys.path.insert(0, "src")

from practica8_catalogo import DIR_MT_P8, obtener_catalogo_practica8
from turing import (
    VEREDICTO_ACEPTADA,
    VEREDICTO_INCONCLUSO,
    VEREDICTO_RECHAZADA,
    MaquinaTuringUniversal,
    cargar_mt_jff,
)

utm = MaquinaTuringUniversal()
for caso in obtener_catalogo_practica8():
    ruta = DIR_MT_P8 / caso.archivo_jff
    mt = cargar_mt_jff(
        ruta,
        alfabeto_entrada=caso.maquina.alfabeto_entrada,
        alfabeto_cinta=caso.maquina.alfabeto_cinta,
    )
    if caso.categoria == "lenguaje":
        for w in caso.cadenas_aceptadas:
            assert mt.simular(w, limite_pasos=5000).veredicto == VEREDICTO_ACEPTADA
        for w in caso.cadenas_rechazadas:
            assert mt.simular(w, limite_pasos=5000).veredicto == VEREDICTO_RECHAZADA
        resumen = f"{len(caso.cadenas_aceptadas)} acep / {len(caso.cadenas_rechazadas)} rech"
    elif caso.categoria == "funcion":
        for ent, esp in caso.casos_funcion:
            r = mt.simular(ent, limite_pasos=5000)
            assert r.veredicto == VEREDICTO_ACEPTADA
            out = r.cintas_finales[-1].contenido_limpio if mt.num_cintas == 3 else r.contenido_final_cinta
            assert out == esp
        for w in caso.cadenas_rechazadas:
            assert mt.simular(w, limite_pasos=5000).veredicto == VEREDICTO_RECHAZADA
        resumen = f"{len(caso.casos_funcion)} entradas válidas"
    else:
        r = mt.simular("", limite_pasos=caso.pasos_generacion)
        assert r.veredicto == VEREDICTO_INCONCLUSO
        tokens = r.contenido_final_cinta.split("#")[1:-1]
        for idx, esp in enumerate(caso.primeras_generadas):
            assert tokens[idx] == esp
        resumen = f"generadas >= {len(caso.primeras_generadas)} (INCONCLUSO en {r.pasos_ejecutados} pasos)"
    print(f"  {caso.clave:<6} | {caso.archivo_jff:<44} | {caso.num_cintas}C | {resumen}")

# Verificación rápida de la MTU (puntaje adicional)
for clave, cad in (("ej393", "0110"), ("ej396", "1101"), ("ej406", "()((()))")):
    mt = [c.maquina for c in obtener_catalogo_practica8() if c.clave == clave][0]
    r_dir = mt.simular(cad, limite_pasos=3000)
    cod, r_utm = utm.simular_maquina(mt, cad, limite_pasos=3000)
    assert r_dir.veredicto == r_utm.veredicto and r_dir.contenido_final_cinta == r_utm.cinta_final
    print(f"  MTU({clave}, {cad!r}) -> {r_utm.veredicto} | cinta={r_utm.cinta_final!r} | |<M,w>|={len(cod.codigo_completo)} bits")
PY
if [ $? -eq 0 ]; then ok "Todas las máquinas .jff de la Lista 7 y la MTU verificadas sin discrepancias."; else mal "Falló la verificación de los .jff o la MTU."; fi

titulo "C · Pruebas automatizadas completas (pytest: Prácticas 2, 3, 4, 5, 6, 7 y 8)"
if res=$(python -m pytest -q -p no:cacheprovider 2>&1); then
    ok "pytest: $(printf '%s\n' "$res" | tail -1)"
else
    mal "Alguna prueba falló."
    printf '%s\n' "$res" | tail -20 | sed 's/^/    /'
fi

echo
if [ "$fallos" -eq 0 ]; then
    printf '%s%s  Práctica 8 lista y verificada.%s\n\n' "$NEGRITA" "$VERDE" "$FIN"
else
    printf '%s%s  %d comprobación(es) fallaron.%s\n\n' "$NEGRITA" "$ROJO" "$fallos" "$FIN"
    exit 1
fi
