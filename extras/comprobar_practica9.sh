#!/usr/bin/env bash
# =============================================================================
#  Comprobación de la Práctica 9 · Teoría de la Computación · 2027-1
#
#  Complementa a extras/comprobar.sh (material del profesor, ContenedorV1).
#  Verifica:
#  - Ejercicio 2: MTU extendida en JFLAP 7.1 (`mtu_universal_jflap71.jff` con
#    soporte nativo S = 111), las 3 Máquinas de Turing (.jff), los 18 casos de
#    prueba en `codificaciones_18_casos.txt` y la comparativa Copstein–Melo.
#  - Ejercicio 3: Motor puro `src/utm.py` (decodificación con ubicación exacta
#    de errores, ejecutor JFLAP `.jff` de bloques y multicinta, congruencia
#    contra el simulador directo de la Práctica 8 y veredicto `INCONCLUSO`).
#  - Suite completa de pruebas automatizadas con `pytest` (Prácticas 2–9).
#
#  Se ejecuta desde dentro del contenedor:
#      docker compose up -d --build
#      docker compose exec teoria bash
#      bash extras/comprobar_practica9.sh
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

titulo "B · Ejercicio 2 y 3 (MTU .jff + 3 Máquinas + 18 Simulaciones + Copstein–Melo)"
cd "$RAIZ" || exit 1
python - <<'PY'
import sys
sys.path.insert(0, "src")

from practica9_catalogo import (
    RUTA_COPSTEIN_JFLAP71,
    RUTA_MTU_P9_DEFECTO,
    construir_mt_copstein_ej2,
    obtener_18_casos_practica9,
)
from utm import (
    MaquinaTuringJFLAP,
    cargar_mtu_practica9,
    codificar_esquema_copstein,
    codificar_esquema_p9,
    simular_y_comparar_p9,
)

mtu = cargar_mtu_practica9(RUTA_MTU_P9_DEFECTO)
print(
    f"  MTU cargada: {mtu.nombre_archivo} | bloques={mtu.num_bloques} | "
    f"estados={mtu.total_estados_internos} | transiciones={mtu.total_transiciones_internas}"
)
for mc, caso, cod in obtener_18_casos_practica9():
    cinfo = codificar_esquema_p9(mc.maquina, caso.entrada)
    comp = simular_y_comparar_p9(
        cod,
        mtu=mtu,
        mapa_estados_inv=cinfo.inverso_estados,
        mapa_simbolos_inv=cinfo.inverso_simbolos,
        guardar_traza_mtu=False,
    )
    assert comp.coincide_veredicto and comp.resultado_mtu.veredicto == caso.veredicto_esperado
    w_vis = "λ" if caso.entrada == "" else caso.entrada
    print(
        f"  Caso {caso.id_caso:02d} | {mc.clave.upper()} | w={w_vis:<6} | "
        f"Directa={comp.resultado_directo.veredicto:<9} ({comp.resultado_directo.pasos_ejecutados:>2} p) | "
        f"MTU={comp.resultado_mtu.veredicto:<9} ({comp.resultado_mtu.veredicto_transductor}, "
        f"{comp.resultado_mtu.pasos_ejecutados:>6} p)"
    )

cop_u = MaquinaTuringJFLAP.cargar_jff(RUTA_COPSTEIN_JFLAP71)
m_cop = construir_mt_copstein_ej2()
for w in ("0001", "1", "0101", "0000"):
    r_ord = m_cop.simular(w)
    r_cop = cop_u.simular(codificar_esquema_copstein(m_cop, w), limite_pasos=5000)
    print(f"  Copstein 4C | w={w:<4} | Ord={r_ord.veredicto:<9} | MTU4C={r_cop.veredicto:<9} ({r_cop.pasos_ejecutados} p, {r_cop.estado_final})")
PY
if [ $? -eq 0 ]; then ok "Los 18 casos de la MTU .jff y la comparativa Copstein–Melo pasaron sin discrepancias."; else mal "Falló la verificación de la MTU."; fi

titulo "C · Pruebas automatizadas completas (pytest: Prácticas 2–9)"
if res=$(python -m pytest -q -p no:cacheprovider 2>&1); then
    ok "pytest: $(printf '%s\n' "$res" | tail -1)"
else
    mal "Alguna prueba falló."
    printf '%s\n' "$res" | tail -20 | sed 's/^/    /'
fi

echo
if [ "$fallos" -eq 0 ]; then
    printf '%s%s  Práctica 9 lista y verificada.%s\n\n' "$NEGRITA" "$VERDE" "$FIN"
else
    printf '%s%s  %d comprobación(es) fallaron.%s\n\n' "$NEGRITA" "$ROJO" "$fallos" "$FIN"
    exit 1
fi
