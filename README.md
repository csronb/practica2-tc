# Teoría de la Computación — Práctica 9

**Instituto Politécnico Nacional · Escuela Superior de Cómputo (ESCOM)**

| Campo | Información |
| :--- | :--- |
| **Alumno** | César Octavio Navarro Bahena |
| **Boleta** | `2023630464` |
| **Grupo** | `4CM4` |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Profesor** | M. en C. Gabriel Hurtado Avilés |
| **Entrega** | Práctica 9 — Etiqueta `practica9` |

---

## Práctica 9: Emulación de una Máquina de Turing mediante otra en JFLAP e Implementación de una Máquina de Turing Universal

Repositorio con el análisis comparativo de universalidad (Ejercicio 1 y Ejercicio teórico 461 de la Lista 8), la **Máquina de Turing Universal (MTU) en JFLAP 7.1** basada en `lyhng/universal-tm` (CS 154) y **extendida con soporte nativo para el movimiento `S = 111`** en `move_head`, el cotejo experimental de la MTU de 4 cintas de Copstein–Melo (diapositiva 225) con sus ajustes, las **3 Máquinas de Turing distintas con 18 simulaciones** (palíndromos, lenguaje regular $0^*1^*$ y suma en binario $x+y$), la ampliación del software interactivo en Python puro y Flet (reutilizando el simulador de la Práctica 8 y el lienzo de la Práctica 5) y la suite automatizada en `pytest` (CI en Python 3.11, 3.12 y 3.13).

### Documentación y evidencias de la Práctica 9

| Recurso | Ubicación | Contenido |
| :--- | :--- | :--- |
| **Ejercicio 1 y Teórico (Ej. 461)** | [`docs/practica9/01-analisis-universalidad-y-teorico.md`](docs/practica9/01-analisis-universalidad-y-teorico.md) | Análisis de `DFAtoTuringMachine` y `Turing-Machine-TM-that-simulates-DFA`, respuesta justificada sobre universalidad (NO son MTU) y demostración constructiva de que $L = \{\langle M, x \rangle \mid M \text{ es un AFD y } M \text{ se detiene en } x\}$ es recursivo. |
| **Ejercicio 2 (MTU en JFLAP y 18 casos)** | [`docs/practica9/02-mtu-jflap-y-simulaciones.md`](docs/practica9/02-mtu-jflap-y-simulaciones.md) | Comparativa `lyhng` vs. Copstein–Melo (diapositiva 225 y ajustes), solución al movimiento `S = 111`, esquema de codificación $\langle M, w \rangle$, explicación de los 10 bloques, tuplas/tablas/codificaciones de `M1`–`M3`, tablas de las 18 simulaciones y capturas reales de JFLAP 7.1. |
| **Ejercicio 3 (Software, Conclusiones y APA)** | [`docs/practica9/03-software-mtu-y-conclusiones.md`](docs/practica9/03-software-mtu-y-conclusiones.md) | Decodificación con ubicación exacta de errores, motor nativo de `.jff` (bloques y multicinta), capturas del simulador Flet, conclusiones y referencias APA 7.ª ed. |
| **Archivos `.jff` y 18 codificaciones** | [`automatas/practica9/`](automatas/practica9/) | `mtu_universal_jflap71.jff` (MTU con `S=111`), `m1_palindromos.jff`, `m2_lenguaje_regular_0star1star.jff`, `m3_suma_binaria.jff`, `copstein_melo_jflap71.jff` (4 cintas) y [`codificaciones_18_casos.txt`](automatas/practica9/codificaciones_18_casos.txt). |
| **Evidencias visuales (8)** | [`evidencias/practica9/`](evidencias/practica9/) | 5 capturas reales renderizadas con JFLAP 7.1 (`AutomatonPane` + `TMConfigurationIcon`), 1 diagrama SVG vectorial del lienzo P5 y 2 capturas reales de la app interactiva Flet. |
| **Código fuente** | [`src/utm.py`](src/utm.py), [`src/practica9_catalogo.py`](src/practica9_catalogo.py), [`src/utm_ui.py`](src/utm_ui.py) | Lógica pura separada de la interfaz Flet ([`src/app.py`](src/app.py), [`src/turing.py`](src/turing.py), [`src/lienzo_flet.py`](src/lienzo_flet.py)). |
| **Pruebas y verificación** | [`tests/test_practica9.py`](tests/test_practica9.py) · [`extras/comprobar_practica9.sh`](extras/comprobar_practica9.sh) | 41 pruebas nuevas (**287 pruebas** acumuladas en el repositorio). |
| **Bibliografía (APA 7.ª ed.)** | [`docs/bibliografia.md`](docs/bibliografia.md) | Referencias completas del curso y de la Práctica 9. |

---

## Cómo ejecutar el software y las pruebas

### En contenedor Docker (entorno del curso)

```bash
docker compose up -d --build          # Levantar el contenedor
docker compose exec teoria bash       # Entrar al contenedor
bash extras/comprobar_practica9.sh    # Verificación completa de la Práctica 9 (MTU .jff + 18 casos + Copstein + pytest)
pytest -q                             # Ejecutar las 287 pruebas (Prácticas 2–9)
```

### Interfaz gráfica Flet

```bash
python src/app.py                     # Abre la interfaz interactiva en Flet
```

En la sección superior (**Práctica 9 — Máquina de Turing Universal**):

1. **Decodificar $\langle M, w \rangle$ (3.1):** selecciona cualquiera de los **18 casos del Ejercicio 2**, los ejemplos de las diapositivas (`ab`, `0ⁿ1ⁿ`), las demos de error, o pega cualquier cadena $\langle M, w \rangle$ (`[w] D<reglas> F[<finales>]` con `L=1, R=11, S=111`) y pulsa **`Decodificar ⟨M, w⟩ y dibujar M`**. Se reconstruye $M$, se genera su tabla $\delta$ y se dibuja en el lienzo interactivo de la Práctica 5; si la cadena está mal formada, se reporta el segmento y la posición exacta del error.
2. **Simular la MTU `.jff` y comparar (3.2):** la aplicación importa directamente [`automatas/practica9/mtu_universal_jflap71.jff`](automatas/practica9/mtu_universal_jflap71.jff) (y permite importar cualquier otro `.jff`, incluso multicinta como `copstein_melo_jflap71.jff`). Usa **`Paso atómico ▶ (Step…)`**, **`Siguiente bloque ⏭ (BuildingBlock)`**, **`◀ Anterior`** o **`▶▶ Ejecutar MTU y comparar con M directa`** para observar el estado/bloque actual, las cintas con la posición de cada cabeza y la congruencia exacta contra el simulador directo de la Práctica 8 (conservando el límite de pasos y `INCONCLUSO`).

### En JFLAP 7.1

1. En *Preferences → Turing Machine Preferences*, desmarcar **«Accept by Halting»** y mantener activas las otras tres opciones.
2. Abrir [`automatas/practica9/mtu_universal_jflap71.jff`](automatas/practica9/mtu_universal_jflap71.jff) con *File → Open…*.
3. Usar *Input → Step by BuildingBlock* o *Input → Multiple Run (Transducer)* pegando cualquiera de las 18 cadenas de [`automatas/practica9/codificaciones_18_casos.txt`](automatas/practica9/codificaciones_18_casos.txt) y comprobar la salida **`A`** (acepta) o **`R`** (rechaza) bajo la cabeza.

---

## Prácticas anteriores en este repositorio

| Práctica | Etiqueta Git | Documentación | Pruebas |
| :--- | :---: | :--- | :--- |
| **Práctica 8** — Máquinas de Turing y simulador | `practica8` | [`docs/practica8/01-maquinas-turing-jflap.md`](docs/practica8/01-maquinas-turing-jflap.md) · [`02-simulador-turing.md`](docs/practica8/02-simulador-turing.md) | [`tests/test_practica8.py`](tests/test_practica8.py) |
| **Práctica 7** — Equivalencia GIC ↔ ADP | `practica7` | [`docs/practica7/01-equivalencia-jflap.md`](docs/practica7/01-equivalencia-jflap.md) · [`02-software-equivalencia.md`](docs/practica7/02-software-equivalencia.md) | [`tests/test_practica7.py`](tests/test_practica7.py) |
| **Práctica 6** — Autómatas de pila | `practica6` | [`docs/practica6/01-automatas-pila-jflap.md`](docs/practica6/01-automatas-pila-jflap.md) · [`02-simulador-pda.md`](docs/practica6/02-simulador-pda.md) | [`tests/test_practica6.py`](tests/test_practica6.py) |
| **Práctica 5** — Lienzo interactivo y GIC | `practica5` | [`docs/practica5/01-simplificacion-gic.md`](docs/practica5/01-simplificacion-gic.md) · [`02-visualizacion-software.md`](docs/practica5/02-visualizacion-software.md) | [`tests/test_practica5.py`](tests/test_practica5.py) |
| **Práctica 4** — Teorema de Kleene y validadores | `practica4` | [`docs/practica4/`](docs/practica4/) | [`tests/test_practica4.py`](tests/test_practica4.py) |
| **Práctica 3** — AFN-λ, subconjuntos y minimización | `practica3` | [`docs/practica3/`](docs/practica3/) | [`tests/test_practica3.py`](tests/test_practica3.py) |
| **Práctica 2** — Simulador base y JFLAP | — | [`docs/01-entorno.md`](docs/01-entorno.md) · [`03-simulador.md`](docs/03-simulador.md) | [`tests/test_practica2.py`](tests/test_practica2.py) |
| **Práctica 1** — Cadenas y lenguajes | — | [github.com/csronb/practica1-tc](https://github.com/csronb/practica1-tc) | — |
