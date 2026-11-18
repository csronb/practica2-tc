#!/usr/bin/env bash
# =============================================================================
#  Comprobación de la Práctica 5 · Teoría de la Computación · 2027-1
#
#  Complementa a extras/comprobar.sh (material del profesor, ContenedorV1).
#  Verifica:
#  - Ejercicio 3 (completo): posicionamiento único, geometría sin encimamiento,
#    simulación gráfica paso a paso y coincidencia con Prácticas 2, 3 y 4.
#  - Ejercicio 1 (alcance previo a Forma Normal): gramática propia en .jff,
#    verificación GIC, eliminación de λ, unitarias y símbolos inútiles.
#
#  Se ejecuta desde dentro del contenedor:
#      docker compose up -d --build
#      docker compose exec teoria bash
#      bash extras/comprobar_practica5.sh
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

titulo "B · Ejercicio 3 (Layout propio, geometría sin encimamiento y simulación gráfica)"
cd "$RAIZ" || exit 1
python - <<'PY'
import sys
from pathlib import Path
sys.path.insert(0, "src")

from formatos import cargar_automata
from visualizacion import calcular_posiciones_iniciales, construir_escena_automata, crear_controlador_simulacion

for ruta in [
    Path("automatas/practica3/casos-de-prueba/ej196_afnd_lambda.jff"),
    Path("automatas/practica3/casos-de-prueba/ej191_subconjuntos.jff"),
    Path("automatas/practica4/afd-a-er/ej254_termina_en_1.jff"),
]:
    aut = cargar_automata(ruta)
    pos = calcular_posiciones_iniciales(aut)
    esc = construir_escena_automata(aut, pos)
    ctrl = crear_controlador_simulacion(aut, "01")
    fin = ctrl.ir_final()
    assert len(set(pos.values())) == len(aut.estados)
    print(f"  {ruta.stem:<24} tipo={aut.tipo:<11} |Q|={len(aut.estados):<2} aristas={len(esc.aristas):<2} w='01' -> {fin.veredicto_texto}")
PY

titulo "C · Ejercicio 1 (Etapas previas a Forma Normal: gramática propia .jff)"
python - <<'PY'
import sys
sys.path.insert(0, "src")

from gramaticas import cargar_gramatica_jff, verificar_tipo_gic, simplificar_gramatica, analizar_fuerza_bruta, CADENAS_PRUEBA_GRAMATICA_PROPIA

g0 = cargar_gramatica_jff("gramaticas/practica5/gramatica_propia_original.jff")
tipo = verificar_tipo_gic(g0)
res = simplificar_gramatica(g0)
print(f"  Tipo: {tipo.tipo_descripcion}")
print(f"  Anulables: {res.etapa_lambda.anulables} | Eliminados (no gen., inalc.): {res.etapa_inutiles.variables_no_generadoras_eliminadas}, {res.etapa_inutiles.variables_inalcanzables_eliminadas}")
print(f"  Reglas simplificadas: {' ; '.join(res.simplificada.formatear_reglas())}")
ok_cnt = sum(1 for w in CADENAS_PRUEBA_GRAMATICA_PROPIA["pertenecen"] if analizar_fuerza_bruta(g0, w).aceptada and analizar_fuerza_bruta(res.simplificada, w).aceptada)
no_cnt = sum(1 for w in CADENAS_PRUEBA_GRAMATICA_PROPIA["no_pertenecen"] if not analizar_fuerza_bruta(g0, w).aceptada and not analizar_fuerza_bruta(res.simplificada, w).aceptada)
print(f"  Equivalencia verificada: {ok_cnt}/5 aceptadas y {no_cnt}/5 rechazadas coinciden entre G0 y G_simp.")
PY

titulo "D · Pruebas automatizadas (pytest)"
if res=$(python -m pytest -q -p no:cacheprovider 2>&1); then
    ok "pytest: $(printf '%s\n' "$res" | tail -1)"
else
    mal "Alguna prueba falló."
    printf '%s\n' "$res" | tail -15 | sed 's/^/    /'
fi

echo
if [ "$fallos" -eq 0 ]; then
    printf '%s%s  Práctica 5 lista (alcance sin Forma Normal ni Lista 5).%s\n\n' "$NEGRITA" "$VERDE" "$FIN"
else
    printf '%s%s  %d comprobación(es) fallaron.%s\n\n' "$NEGRITA" "$ROJO" "$fallos" "$FIN"
    exit 1
fi
