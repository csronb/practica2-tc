# Teoría de la Computación — Práctica 8

**Instituto Politécnico Nacional · Escuela Superior de Cómputo (ESCOM)**

| Campo | Información |
| :--- | :--- |
| **Alumno** | César Octavio Navarro Bahena |
| **Boleta** | `2023630464` |
| **Grupo** | `4CM4` |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Profesor** | M. en C. Gabriel Hurtado Avilés |
| **Entrega** | Práctica 8 — Etiqueta `practica8` |

---

## Práctica 8: Máquinas de Turing en JFLAP, Simulador Paso a Paso y Máquina de Turing Universal

Repositorio con la implementación en **JFLAP 7.1** de las **16 Máquinas de Turing** de la **Lista 7 de 2027-1** (14 de una cinta: ejercicios **393–406**, y 2 multicinta: ejercicios **407 y 408**), la extensión del software interactivo en Python puro y Flet reutilizando el lienzo de la Práctica 5, el **puntaje adicional** (Máquina de Turing Universal de 3 cintas sobre codificación binaria $\langle M, w \rangle$) y la suite automatizada en `pytest` (CI en Python 3.11, 3.12 y 3.13).

### Documentación y evidencias

| Recurso | Ubicación | Contenido |
| :--- | :--- | :--- |
| **Ejercicio 1 (JFLAP)** | [`docs/practica8/01-maquinas-turing-jflap.md`](docs/practica8/01-maquinas-turing-jflap.md) | Tuplas $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$, tablas de transición $\delta$, reemplazo de `S` con `L`/`R`, pruebas (≥ 5 aceptadas y ≥ 5 rechazadas / ≥ 5 entradas de función / primeras 5 generadas), descripciones instantáneas $X_1\cdots X_{i-1} q X_i\cdots X_n$ y análisis de detención/recursividad para los ejercicios **393–408**. |
| **Ejercicio 2 y MTU (Extra)** | [`docs/practica8/02-simulador-turing.md`](docs/practica8/02-simulador-turing.md) | Definición formal `estado, lee > destino, escribe, L\|R`, validaciones, importación `.jff`, simulación gráfica bilateral sobre el lienzo P5, detección de `INCONCLUSO`, reporte por lotes y **Máquina de Turing Universal** con ejemplos congruentes. |
| **Máquinas `.jff` (16)** | [`automatas/practica8/`](automatas/practica8/) | Archivos `.jff` compatibles con JFLAP 7.1 para las 14 máquinas de una cinta (`ej393`–`ej406`) y las 2 multicinta (`ej407`, `ej408`). |
| **Evidencias visuales** | [`evidencias/practica8/`](evidencias/practica8/) | 5 diagramas SVG vectoriales generados por el motor P5 y 3 capturas reales de la app Flet (simulación paso a paso, reporte + MTU, y definición + `INCONCLUSO`). |
| **Código fuente** | [`src/turing.py`](src/turing.py), [`src/practica8_catalogo.py`](src/practica8_catalogo.py), [`src/turing_ui.py`](src/turing_ui.py) | Lógica pura de MT y MTU separada de la interfaz Flet ([`src/app.py`](src/app.py), [`src/lienzo_flet.py`](src/lienzo_flet.py), [`src/visualizacion.py`](src/visualizacion.py)). |
| **Pruebas y verificación** | [`tests/test_practica8.py`](tests/test_practica8.py) · [`extras/comprobar_practica8.sh`](extras/comprobar_practica8.sh) | 56 pruebas nuevas (**246 pruebas** acumuladas en el repositorio). |
| **Bibliografía (APA 7.ª ed.)** | [`docs/bibliografia.md`](docs/bibliografia.md) | Referencias completas del curso y de la Práctica 8. |

---

## Cómo ejecutar el software y las pruebas

### En contenedor Docker (entorno del curso)

```bash
docker compose up -d --build          # Levantar el contenedor
docker compose exec teoria bash       # Entrar al contenedor
bash extras/comprobar_practica8.sh    # Verificación completa de la Práctica 8 (16 .jff + MTU + pytest)
pytest -q                             # Ejecutar las 246 pruebas (Prácticas 2–8)
```

### Interfaz gráfica Flet

```bash
python src/app.py                     # Abre la interfaz interactiva en Flet
```

En la sección superior (**Práctica 8 — Simulador de Máquinas de Turing**):

1. **Definir o importar (2.1):** selecciona cualquiera de las 16 máquinas de la Lista 7 (o la **Demo no terminante**), importa un `.jff` con **`Importar .jff`** o edita directamente la tupla $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ con transiciones `q0, a > q1, X, R` y pulsa **`Definir y Validar MT (L/R)`** (o **`Eliminar movimiento S (solo L/R)`**).
2. **Simular paso a paso (2.2):** introduce una cadena (o `λ`), ajusta el **Límite de pasos** y usa **`◀ Paso anterior`**, **`Paso siguiente ▶`** o **`▶▶ Ejecutar de corrido`** para ver el estado actual, la operación ejecutada, la cinta bilateral con índices negativos/positivos, el resaltado en el lienzo P5 y la sucesión de descripciones instantáneas (reportando `INCONCLUSO` si se alcanza el límite sin detenerse).
3. **Verificar lotes y MTU (2.3 y Puntaje adicional):** pulsa **`Evaluar lote y generar reporte`** para obtener la tabla consolidada de resultados, pasos y cinta final; en el panel inferior pulsa **`Codificar MT actual + w a ⟨M, w⟩`** y **`Simular en MTU (3 cintas) y comparar con M directa`** para comprobar la simulación universal.

---

## Prácticas anteriores en este repositorio

| Práctica | Etiqueta Git | Documentación | Pruebas |
| :--- | :---: | :--- | :--- |
| **Práctica 7** — Equivalencia GIC ↔ ADP | `practica7` | [`docs/practica7/01-equivalencia-jflap.md`](docs/practica7/01-equivalencia-jflap.md) · [`02-software-equivalencia.md`](docs/practica7/02-software-equivalencia.md) | [`tests/test_practica7.py`](tests/test_practica7.py) |
| **Práctica 6** — Autómatas de pila | `practica6` | [`docs/practica6/01-automatas-pila-jflap.md`](docs/practica6/01-automatas-pila-jflap.md) · [`02-simulador-pda.md`](docs/practica6/02-simulador-pda.md) | [`tests/test_practica6.py`](tests/test_practica6.py) |
| **Práctica 5** — Lienzo interactivo y GIC | `practica5` | [`docs/practica5/01-simplificacion-gic.md`](docs/practica5/01-simplificacion-gic.md) · [`02-visualizacion-software.md`](docs/practica5/02-visualizacion-software.md) | [`tests/test_practica5.py`](tests/test_practica5.py) |
| **Práctica 4** — Teorema de Kleene y validadores | `practica4` | [`docs/practica4/`](docs/practica4/) | [`tests/test_practica4.py`](tests/test_practica4.py) |
| **Práctica 3** — AFN-λ, subconjuntos y minimización | `practica3` | [`docs/practica3/`](docs/practica3/) | [`tests/test_practica3.py`](tests/test_practica3.py) |
| **Práctica 2** — Simulador base y JFLAP | — | [`docs/01-entorno.md`](docs/01-entorno.md) · [`03-simulador.md`](docs/03-simulador.md) | [`tests/test_practica2.py`](tests/test_practica2.py) |
| **Práctica 1** — Cadenas y lenguajes | — | [github.com/csronb/practica1-tc](https://github.com/csronb/practica1-tc) | — |
