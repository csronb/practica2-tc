# Ejercicio 2. Simulación de Autómatas de Pila en el Software Interactivo

Este documento describe la ampliación del software interactivo iniciado en la Práctica 2 y extendido en las Prácticas 3, 4 y 5 para **definir, dibujar, importar/exportar y simular gráficamente Autómatas de Pila (PDA)** manteniendo la lógica de simulación completamente desacoplada de la interfaz Flet y reutilizando el lienzo `flet.canvas.Canvas` de la Práctica 5.

---

## 1. Arquitectura Desacoplada (Lógica Separada de la Interfaz)

| Capa | Archivo | Responsabilidad | Dependencias |
| :--- | :--- | :--- | :--- |
| **Núcleo de simulación PDA** | [`src/pda.py`](../../src/pda.py) | Modelo `AutomataPila` $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$, criterios `estado_final` y `pila_vacia`, motor BFS no determinista por configuraciones `(estado, entrada_pendiente, pila)`, protección contra ciclos $\lambda$, controlador paso a paso (`ControladorSimulacionPila`) y serialización `.jff` (JFLAP 7.1) y `.json`. | **Python puro** (biblioteca estándar). Cero dependencias de Flet o librerías de grafos. |
| **Catálogo de casos (Anexo 1 y Lista 5)** | [`src/pda_catalogo.py`](../../src/pda_catalogo.py) | Definición formal de los 18 autómatas de pila (Anexo 1 + Lista 5, Ej. 345–361), la GIC del Ej. 361(a) y generador reproducible de los archivos `.jff`. | **Python puro** (`pda.py`, `gramaticas.py`). |
| **Motor geométrico reutilizado** | [`src/visualizacion.py`](../../src/visualizacion.py) | Reutiliza el algoritmo BFS propio de posicionamiento único (`calcular_posiciones_iniciales_pda`), construcción de escena con etiquetas multilínea (`construir_escena_pda`), adaptación visual de pasos (`paso_pda_a_estado_visual`) y exportación SVG (`exportar_escena_svg`). | **Python puro** (`automata.py`, `pda.py`). |
| **Lienzo interactivo Flet (Práctica 5)** | [`src/lienzo_flet.py`](../../src/lienzo_flet.py) | Extiende `LienzoAutomataFlet` con `cargar_pda` y renderizado de pastillas multilínea para etiquetas `lee, desapila / apila` sobre el mismo `flet.canvas.Canvas` y `GestureDetector` arrastrable de la Práctica 5. | `flet==0.86.5`, `visualizacion.py`, `pda.py`. |
| **Interfaz PDA y aplicación unificada** | [`src/pda_ui.py`](../../src/pda_ui.py), [`src/app.py`](../../src/app.py) | Formularios interactivos de definición, importación/exportación `.jff`/`.json`, visor gráfico vertical de la pila en vivo, selector de ramas no deterministas y navegación paso a paso por transición. | `flet==0.86.5`, `lienzo_flet.py`, `pda.py`. |
| **Pruebas automatizadas** | [`tests/test_practica6.py`](../../tests/test_practica6.py) | 31 pruebas con `pytest` (separación AST, operaciones de pila, $\lambda$-transiciones, ciclos $\lambda$, no determinismo, oráculos exhaustivos, equivalencias y validación de los 18 `.jff`). | `pytest==8.3.4` (CI Python 3.11, 3.12 y 3.13). |

---

## 2. Subsección 2.1: Definición y Dibujo del Autómata de Pila

La sección superior de la aplicación (`src/pda_ui.py`) permite:

1. **Definir interactivamente todos los componentes de un PDA:**
   - Conjunto de estados $Q$, alfabeto de entrada $\Sigma$ y alfabeto de pila $\Gamma$.
   - Estado inicial $q_0$, **símbolo inicial de pila $Z_0$** (por defecto `Z`, configurable a `X`, `α0`, etc.) y **criterio de aceptación** (`Por estado final` o `Por pila vacía`).
   - Estados finales $F$ y lista editable de transiciones en formato `origen, lee, desapila / apila -> destino` (aceptando `λ`, `ε` o vacío para la cadena vacía).
2. **Cargar directamente cualquiera de los 18 archivos `.jff` de la Práctica 6** o importar/exportar archivos `.jff` (compatibles con JFLAP 7.1, `<type>pda</type>`) y `.json`.
3. **Dibujar sobre el lienzo reutilizado de la Práctica 5 (`LienzoAutomataFlet`):**
   - Distingue visualmente el **estado inicial $q_0$** (relleno azul claro + flecha entrante) y los **estados finales $F$** (doble círculo concéntrico).
   - Etiqueta cada transición agrupada por par $(u, v)$ en pastillas multilínea con formato `lee, desapila / apila` (usando `λ` en operaciones o lecturas vacías), conservando curvas Bézier cuadráticas para aristas bidireccionales, curvas cúbicas para ciclos y arrastre libre de estados con el ratón.

---

## 3. Subsección 2.2: Simulación Gráfica Paso a Paso y No Determinismo

La simulación en `AutomataPila.simular` y `ControladorSimulacionPila` implementa:

- **Navegación por transición (`⏮ Inicio`, `◀ Retroceder`, `Avanzar ▶`, `⏭ Final`):**
  - Resalta en el lienzo el **estado actual** y la **transición aplicada** en el paso activo:
    - **Ámbar (`#d97706`)** cuando la transición consume un símbolo de la entrada.
    - **Violeta (`#7c3aed`)** cuando se ejecuta una **transición $\lambda$** sin consumir entrada.
    - **Verde (`#15803d`)** al finalizar si la cadena resulta **ACEPTADA** (tanto en estado final como en aceptación por pila vacía); **Rojo (`#b91c1c`)** si resulta **RECHAZADA**.
- **Visor en vivo de entrada y pila:**
  - Muestra la **entrada leída**, la **entrada pendiente**, el **tope actual de la pila**, el **contenido completo de la pila** (en notación JFLAP tope a la izquierda y en notación Anexo 1 tope a la derecha) y un **panel gráfico vertical de la pila** que apila y desapila bloques visuales en cada paso.
- **No determinismo y distinción de configuraciones:**
  - El motor BFS distingue cada configuración mediante la terna inmutable `(estado, entrada_pendiente, pila)` (`ConfiguracionPila`).
  - Cuando existen varias transiciones aplicables (como en el Ej. 346 o el Ej. 356), se muestran las configuraciones distintas activas en el nivel actual y se habilita un **selector de ramas exploradas**, seleccionando por defecto el recorrido aceptador más corto si existe.
  - La aceptación exige **consumir toda la cadena** (`entrada_pendiente == ""`) y cumplir el criterio configurado (`estado ∈ F` o `pila == ()`) en al menos un recorrido.
  - Los ciclos $\lambda$ que repiten `(estado, entrada_pendiente, pila)` se podan automáticamente, y los ciclos $\lambda$ que hacen crecer la pila se acotan de forma segura (`max_altura_pila`, `max_profundidad`, `max_configuraciones`).

## 4. Capturas del Simulador Interactivo en Funcionamiento

### 4.1. Avance paso a paso y actualización de la pila en vivo (`aabb`, Paso 2/5)

![Simulador Flet — Anexo 1 paso 2 con pila Y, Y, Z](../../evidencias/practica6/05_flet_anexo1_paso2_pila.png)

### 4.2. Transición $\lambda$ sin consumo de entrada y aceptación final (`aabb`, Paso 5/5)

![Simulador Flet — Anexo 1 transición lambda y aceptación en q2](../../evidencias/practica6/06_flet_anexo1_aceptada_lambda.png)

### 4.3. Rechazo por criterio de estado final (`aab`, Paso 3/3)

![Simulador Flet — Anexo 1 rechazo de cadena aab en q1](../../evidencias/practica6/07_flet_anexo1_rechazada.png)

### 4.4. Simulación no determinista con selector de ramas y configuraciones (`Ej. 346`, `aabbcc`)

![Simulador Flet — Ejercicio 346 no determinista aceptado en q3](../../evidencias/practica6/08_flet_ej346_no_determinista.png)

### 4.5. Resumen vectorial de trazas (Anexo 1 y Ejercicios 353–356)

![Simulación gráfica paso a paso del Anexo 1](../../evidencias/practica6/01_anexo1_anbn_paso_a_paso.svg)

![Simulación no determinista y por pila vacía — Ejercicios 353 a 356](../../evidencias/practica6/04_simulacion_no_determinista_y_pila.svg)

---

## 5. Subsección 2.3: Pruebas Automatizadas e Integración Continua

La suite [`tests/test_practica6.py`](../../tests/test_practica6.py) añade **31 pruebas automatizadas** (para un total acumulado de **166 pruebas** en el repositorio) ejecutadas por [`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml) sobre **Python 3.11, 3.12 y 3.13**:

1. **Separación de capas por AST:** verifica que `src/pda.py`, `src/pda_catalogo.py` y `src/visualizacion.py` no importan `flet`, `graphviz`, `networkx`, `pydot`, `matplotlib` ni `tkinter`.
2. **Operaciones de pila:** verifica `push`, apilado múltiple (tope a la izquierda), `pop`, `nop`, `replace`, desapilado vacío (`λ`) y símbolos multicaracter (`α0`).
3. **Transiciones $\lambda$ y ciclos:** verifica consumo nulo de entrada en transiciones $\lambda$ y terminación garantizada frente a ciclos $\lambda$ con y sin crecimiento de pila.
4. **Criterios de aceptación y no determinismo:** confirma que no se acepta si queda entrada pendiente, que se distinguen configuraciones por `(estado, entrada_pendiente, pila)` y que en el Ej. 346 con `aabbcc` se encuentran las dos ramas aceptadoras ($q_3$ y $q_7$).
5. **Comparación contra todos los `.jff` de JFLAP y oráculos exhaustivos:** valida el esquema XML `<type>pda</type>` de los 18 `.jff`, compara cada caso con su lenguaje formal en todas las cadenas cortas, comprueba la equivalencia $N(P) = L(R)$ en los Ej. 355 y 356, la equivalencia $L_{357} = L_{360}$ y la triple equivalencia GIC / pila vacía / estado final del Ej. 361.
6. **Controlador paso a paso y lienzo reutilizado:** verifica el avance y retroceso exacto de `ControladorSimulacionPila`, la unicidad de coordenadas en `calcular_posiciones_iniciales_pda` y el renderizado en `LienzoAutomataFlet` y SVG.

```bash
# Ejecución local o dentro del contenedor oficial
pytest -v tests/test_practica6.py
pytest -q
bash extras/comprobar_practica6.sh
```
