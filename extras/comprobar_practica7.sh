#!/usr/bin/env bash
# =============================================================================
#  Comprobación de la Práctica 7 · Teoría de la Computación · 2027-1
#
#  Complementa a extras/comprobar.sh (material del profesor, ContenedorV1).
#  Verifica:
#  - Ejercicio 1: Archivos .jff de GIC y ADP (ejemplo de clase, Lista 6:
#    reactivos 368, 369, 377–380 y autómata original del puntaje adicional),
#    incluyendo copias normalizadas para Convert to Grammar de JFLAP 7.1.
#  - Ejercicio 2: Motor puro `src/equivalencia_gic_pda.py`, conversión GIC → ADP,
#    conversión inversa ADP → GIC (puntaje adicional), comparador con distinción
#    ACEPTADA / RECHAZADA / INCONCLUSO y suite completa en `pytest`.
#
#  Se ejecuta desde dentro del contenedor:
#      docker compose up -d --build
#      docker compose exec teoria bash
#      bash extras/comprobar_practica7.sh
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

titulo "B · Ejercicio 1 (Equivalencia GIC ↔ ADP en JFLAP — Lista 6 y Ejemplo de clase)"
cd "$RAIZ" || exit 1
python - <<'PY'
import sys
sys.path.insert(0, "src")

from equivalencia_gic_pda import COMPARACION_DISCREPANCIA, comparar_modelos_lote
from gramaticas import cargar_gramatica_jff
from pda import cargar_pda
from practica7_catalogo import DIR_GIC_P7, DIR_PDA_P7, obtener_catalogo_practica7

for caso in obtener_catalogo_practica7():
    gic = cargar_gramatica_jff(DIR_GIC_P7 / caso.archivo_gic_jff)
    pda = cargar_pda(DIR_PDA_P7 / caso.archivo_pda_jff)
    cadenas = list(caso.cadenas_aceptadas) + list(caso.cadenas_rechazadas)
    rep = comparar_modelos_lote(gic, pda, cadenas)
    assert rep.discrepancias == 0, f"Discrepancia en {caso.clave}: {rep.dictamen}"
    print(
        f"  {caso.clave:<13} | {caso.archivo_gic_jff:<26} | {caso.archivo_pda_jff:<34} | "
        f"Coinc={rep.coincidencias}/{rep.total_cadenas} Inc={rep.inconclusos} Disc={rep.discrepancias}"
    )
PY
if [ $? -eq 0 ]; then ok "Todos los pares .jff (GIC y ADP) de la Práctica 7 verificados sin discrepancias."; else mal "Falló la verificación de los .jff de la Práctica 7."; fi

titulo "C · Pruebas automatizadas completas (pytest: Prácticas 2, 3, 4, 5, 6 y 7)"
if res=$(python -m pytest -q -p no:cacheprovider 2>&1); then
    ok "pytest: $(printf '%s\n' "$res" | tail -1)"
else
    mal "Alguna prueba falló."
    printf '%s\n' "$res" | tail -20 | sed 's/^/    /'
fi

echo
if [ "$fallos" -eq 0 ]; then
    printf '%s%s  Práctica 7 lista y verificada.%s\n\n' "$NEGRITA" "$VERDE" "$FIN"
else
    printf '%s%s  %d comprobación(es) fallaron.%s\n\n' "$NEGRITA" "$ROJO" "$fallos" "$FIN"
    exit 1
fi
