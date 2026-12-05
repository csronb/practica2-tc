#!/usr/bin/env bash
# =============================================================================
#  Comprobación de la Práctica 6 · Teoría de la Computación · 2027-1
#
#  Complementa a extras/comprobar.sh (material del profesor, ContenedorV1).
#  Verifica:
#  - Ejercicio 1: Los 18 archivos .jff de Autómatas de Pila (Anexo 1 y Lista 5,
#    Ejercicios 345–361) y la GIC del Ejercicio 361(a).
#  - Ejercicio 2: Motor puro `src/pda.py`, reutilización del lienzo de la
#    Práctica 5 y suite automatizada completa en `pytest`.
#
#  Se ejecuta desde dentro del contenedor:
#      docker compose up -d --build
#      docker compose exec teoria bash
#      bash extras/comprobar_practica6.sh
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

titulo "B · Ejercicio 1 (Autómatas de Pila .jff de Anexo 1 y Lista 5: Ej. 345–361)"
cd "$RAIZ" || exit 1
python - <<'PY'
import sys
sys.path.insert(0, "src")

from pda import cargar_pda
from pda_catalogo import DIR_PDA_P6, obtener_catalogo_pda

for caso in obtener_catalogo_pda():
    ruta = DIR_PDA_P6 / caso.archivo_jff
    pda = cargar_pda(ruta)
    r_ok = pda.simular(caso.cadena_demo_aceptada)
    r_no = pda.simular(caso.cadena_demo_rechazada)
    assert r_ok.aceptada, f"{caso.clave} debió aceptar {caso.cadena_demo_aceptada!r}"
    assert not r_no.aceptada, f"{caso.clave} debió rechazar {caso.cadena_demo_rechazada!r}"
    print(
        f"  {caso.clave:<8} | {caso.archivo_jff:<32} | "
        f"✓ '{caso.cadena_demo_aceptada or 'λ'}' ({r_ok.recorrido_principal.longitud_transiciones} tr) | "
        f"✗ '{caso.cadena_demo_rechazada or 'λ'}'"
    )
PY
if [ $? -eq 0 ]; then ok "Todos los .jff de Práctica 6 verificados."; else mal "Falló la verificación de los .jff."; fi

titulo "C · Pruebas automatizadas completas (pytest: Prácticas 2, 3, 4, 5 y 6)"
if res=$(python -m pytest -q -p no:cacheprovider 2>&1); then
    ok "pytest: $(printf '%s\n' "$res" | tail -1)"
else
    mal "Alguna prueba falló."
    printf '%s\n' "$res" | tail -20 | sed 's/^/    /'
fi

echo
if [ "$fallos" -eq 0 ]; then
    printf '%s%s  Práctica 6 lista y verificada.%s\n\n' "$NEGRITA" "$VERDE" "$FIN"
else
    printf '%s%s  %d comprobación(es) fallaron.%s\n\n' "$NEGRITA" "$ROJO" "$fallos" "$FIN"
    exit 1
fi
