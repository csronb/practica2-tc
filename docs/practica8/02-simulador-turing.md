# Ejercicio 2. Simulación de Máquinas de Turing en el Software Interactivo y Puntaje Adicional (MTU)

Este documento detalla la extensión del software interactivo iniciado en la Práctica 2 para definir, validar, dibujar y simular **Máquinas de Turing** paso a paso reutilizando el lienzo de la Práctica 5, así como la implementación del **puntaje adicional** correspondiente a la **Máquina de Turing Universal (MTU)** capaz de simular otras máquinas a partir de su codificación binaria $\langle M, w \rangle$.

---

## 1. Arquitectura y separación estricta lógica / interfaz

De acuerdo con los requisitos del curso, toda la lógica matemática, validación, importación/exportación `.jff`, simulación bilateral y codificación universal se mantiene completamente separada de la interfaz gráfica en **Flet** y sin bibliotecas externas de simulación o dibujo de autómatas:

| Capa | Módulos | Responsabilidad |
| :--- | :--- | :--- |
| **Núcleo puro (sin Flet)** | [`src/turing.py`](../../src/turing.py) | Modelo formal $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$, validaciones (`ErrorValidacionMT`), parseo `estado, lee > destino, escribe, L\|R`, importación/exportación `.jff` (1 cinta y multicinta), cinta infinita bilateral, `ControladorSimulacionMT` (avanzar, retroceder, ejecutar de corrido), verificación por lotes, eliminación de `S` y **Máquina de Turing Universal** (`codificar_mt`, `decodificar_mt`, `MaquinaTuringUniversal`). |
| **Catálogo Lista 7** | [`src/practica8_catalogo.py`](../../src/practica8_catalogo.py) | Definición oficial de las 16 máquinas del Ejercicio 1 (393–408), máquina no terminante de demostración (`crear_mt_no_detiene`) y generador determinista de los 16 archivos `.jff` en [`automatas/practica8/`](../../automatas/practica8/). |
| **Geometría y escenas P5** | [`src/visualizacion.py`](../../src/visualizacion.py) | Reutilización del motor geométrico de la Práctica 5 mediante `calcular_posiciones_iniciales_mt`, `construir_escena_mt` y `paso_mt_a_estado_visual`, más exportación vectorial `exportar_escena_svg`. |
| **Lienzo interactivo P5** | [`src/lienzo_flet.py`](../../src/lienzo_flet.py) | Extensión `LienzoAutomataFlet.cargar_mt(...)` sobre `flet.canvas.Canvas` con arrastre de estados y resaltado de estado activo y transición ejecutada. |
| **Interfaz gráfica Flet** | [`src/turing_ui.py`](../../src/turing_ui.py) · [`src/app.py`](../../src/app.py) | Sección superior de la aplicación con definición manual/importación (2.1), cinta visual bilateral + lienzo P5 + sucesión de IDs (2.2), reporte por lotes (2.3) y panel interactivo de la MTU (puntaje adicional). |

---

## 2. Cumplimiento detallado del Ejercicio 2

### 2.1. Definición de la máquina e importación `.jff`

La interfaz permite definir los 7 componentes de $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$:

- **Estados $Q$**, **alfabeto de entrada $\Sigma$**, **alfabeto de cinta $\Gamma$**, **símbolo blanco $B$** (configurable, `B` por defecto), **estado inicial $q_0$** y **estados de aceptación $F$**.
- **Captura de transiciones** en el formato exacto solicitado:
  ```text
  estado_actual, símbolo_cinta > estado_siguiente, símbolo_escribir, dirección_movimiento
  ```
  Ejemplo real (Ej. 393):
  ```text
  q0, 0 > q1, X, R
  q0, 1 > q2, X, R
  q0, X > q0, X, R
  q0, B > qf, B, R
  ```
- **Validaciones estrictas (`MaquinaTuring.validar`)**:
  1. Todos los símbolos leídos y escritos pertenecen a $\Gamma$.
  2. El símbolo blanco $B \in \Gamma$ y **$B \notin \Sigma$** (si se incluye $B$ en $\Sigma$ se rechaza con `ErrorValidacionMT`).
  3. Todo símbolo de $\Sigma$ pertenece a $\Gamma$.
  4. **Determinismo:** no pueden existir dos transiciones para el mismo par `(estado_actual, símbolo_cinta)`.
  5. En la captura manual solo se admiten direcciones `L` o `R` (y el botón **`Eliminar movimiento S (solo L/R)`** convierte automáticamente cualquier `.jff` importado con `S` a su equivalente estricto `{L, R}`).
- **Importación `.jff`:** `cargar_mt_jff` importa tanto las 14 máquinas de una cinta (393–406) como las 2 multicinta (407 y 408) directamente desde `automatas/practica8/`.

### 2.2. Simulación gráfica sobre el lienzo de la Práctica 5

- Permite ingresar cualquier cadena (incluyendo `λ` para la cadena vacía), fijar un **límite de pasos configurable**, **reiniciar**, **avanzar paso a paso**, **retroceder paso a paso** (mediante pila de deshacer exacta en `ControladorSimulacionMT`) y **ejecutar de corrido**.
- En cada paso se muestra simultáneamente:
  - El **estado actual**, la **operación realizada** (símbolo leído → símbolo escrito y movimiento) y el veredicto (`EN PROGRESO`, `ACEPTADA`, `RECHAZADA` o `INCONCLUSO`).
  - La **cinta visual** con índices de celda (incluidos índices negativos `-1, -2, ...` conforme la cabeza se expande hacia la izquierda y positivos más allá de la entrada) y marcador `▲` sobre la cabeza.
  - El **diagrama interactivo** sobre el lienzo de la Práctica 5 con etiquetas `lee ; escribe, mov`, resaltando en ámbar el estado activo y la transición aplicada.
  - La **sucesión de descripciones instantáneas** en la forma $X_1 \cdots X_{i-1}\, q\, X_i \cdots X_n$.

![Simulación paso a paso sobre lienzo P5 y cinta interactiva](../../evidencias/practica8/06_flet_practica8_simulacion_paso2.png)

![Diagrama SVG del motor P5 resaltando transición activa y expansión bilateral](../../evidencias/practica8/05_simulacion_paso_resaltado.svg)

#### Manejo de no detención (`INCONCLUSO` vs. `RECHAZADA`)

Una Máquina de Turing puede no detenerse (como en la máquina oscilatoria `crear_mt_no_detiene()` o los enumeradores 402 y 403). Cuando el contador alcanza `limite_pasos` sin que exista una detención formal, el simulador informa **`INCONCLUSO`** (`aceptada = None`, `detenida = False`), distinguiéndolo explícitamente del rechazo (`RECHAZADA`, que ocurre únicamente cuando la máquina se detiene en un estado $q \notin F$).

![Definición formal 2.1 y detección de INCONCLUSO en máquina no terminante](../../evidencias/practica8/08_flet_practica8_definicion_e_inconcluso.png)

### 2.3. Verificación por lotes y reporte

El panel **2.3** evalúa un lote completo de cadenas en una sola operación (`MaquinaTuring.evaluar_lote`) y genera un reporte consolidado (`generar_reporte_lote_texto`) con:

- Resumen del límite de pasos y totales de cadenas **aceptadas**, **rechazadas** e **inconclusas**.
- Tabla detallada con cada cadena de entrada, su veredicto (`ACEPTADA`, `RECHAZADA` o `INCONCLUSO`), número de pasos ejecutados, estado final y contenido final de la cinta.

---

## 3. Puntaje adicional — Máquina de Turing Universal (MTU)

### 3.1. Esquema de codificación binaria $\langle M, w \rangle \in \{0, 1\}^*$

Siguiendo a Hopcroft, Motwani y Ullman (2007, §9.2), cualquier Máquina de Turing de una cinta $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ junto con una entrada $w$ se codifica como una cadena estrictamente binaria $\langle M, w \rangle \in \{0, 1\}^*$:

- **Estados:** cada estado $q_i \in Q$ se codifica en unario como $0^i$, con el estado inicial siempre $q_0 \mapsto \texttt{0}$.
- **Símbolos de cinta:** cada símbolo $X_j \in \Gamma$ se codifica como $0^j$, reservando siempre el blanco $B \mapsto \texttt{0}$ para garantizar decodificación unívoca sin metadatos externos.
- **Direcciones:** $L \mapsto \texttt{0}$, $R \mapsto \texttt{00}$ (y $S \mapsto \texttt{000}$ si la máquina procede de JFLAP).
- **Transición:** $\delta(q_p, X_a) = (q_q, X_b, D_d)$ se codifica como `0^p 1 0^a 1 0^q 1 0^b 1 0^d`.
- **Estructura global de $\langle M, w \rangle$:**
  $$\langle M, w \rangle = \underbrace{t_1 \,\texttt{11}\, t_2 \,\texttt{11}\, \cdots \,\texttt{11}\, t_k \,\texttt{111}\, f_1 \,\texttt{11}\, \cdots \,\texttt{11}\, f_r}_{\langle M \rangle} \,\texttt{1111}\, \underbrace{w_1 \,\texttt{1}\, w_2 \,\texttt{1}\, \cdots \,\texttt{1}\, w_m}_{\text{cod}(w)}$$

Las cadenas mal formadas (símbolos fuera de $\{0,1\}$, ausencia del separador `111`, transiciones con número incorrecto de campos o códigos de dirección inválidos) se detectan en `decodificar_mt` lanzando `ErrorValidacionMT`.

### 3.2. Arquitectura de 3 cintas de la MTU

`MaquinaTuringUniversal` simula la arquitectura clásica de 3 cintas (Hopcroft et al., 2007, §9.2.3):

1. **Cinta 1 (cinta simulada de $M$):** almacena las celdas codificadas en unario de la cinta de $M$ con crecimiento bilateral y cabeza lectora-escritora.
2. **Cinta 2 (descripción $\langle M \rangle$):** contiene la codificación binaria de $\delta$ y $F$; en cada paso simulado la MTU escanea esta cinta para localizar la transición coincidente con `(C3, C1[cabeza])`.
3. **Cinta 3 (estado actual de $M$):** almacena el código unario $0^i$ del estado activo de $M$.

### 3.3. Demostración de uso y verificación de congruencia con ejemplos

Todos los ejemplos siguientes se ejecutan en la interfaz Flet (botón **`Simular en MTU (3 cintas) y comparar con M directa`**) y están automatizados en `tests/test_practica8.py`:

| Máquina simulada | Entrada $w$ | Longitud $\lvert\langle M, w\rangle\rvert$ | Ejecución directa $M(w)$ | Ejecución MTU (3 cintas) | Micro-pasos MTU | Cinta final | Congruencia |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Ej. 393** (igual 0's y 1's) | `0110` | 289 bits | `ACEPTADA` (17 pasos) | `ACEPTADA` (17 pasos) | 5,031 | `XXXX` | Exacta ✓ |
| **Ej. 393** (igual 0's y 1's) | `011` | 286 bits | `RECHAZADA` (7 pasos) | `RECHAZADA` (7 pasos) | 2,231 | `XXX` | Exacta ✓ |
| **Ej. 395** ($a^n b^n c^n$) | `aabbcc` | 471 bits | `ACEPTADA` (23 pasos) | `ACEPTADA` (23 pasos) | 10,906 | `XXYYZZ` | Exacta ✓ |
| **Ej. 396** ($n + 100_2$) | `1101` | 220 bits | `ACEPTADA` (10 pasos) | `ACEPTADA` (10 pasos) | 2,292 | `10001` | Exacta ✓ |
| **Ej. 400** (inversión $w^R$) | `abb` | 474 bits | `ACEPTADA` (30 pasos) | `ACEPTADA` (30 pasos) | 14,519 | `bba` | Exacta ✓ |
| **Ej. 406** (paréntesis) | `()((()))` | 172 bits | `ACEPTADA` (38 pasos) | `ACEPTADA` (38 pasos) | 5,782 | `XXXXXXXX` | Exacta ✓ |
| **Demo no terminante** | `01` | 101 bits | `INCONCLUSO` (límite 40) | `INCONCLUSO` (límite 40) | 3,971 | `01` | Exacta ✓ |

![Reporte por lotes 2.3 y simulación congruente en la MTU de 3 cintas](../../evidencias/practica8/07_flet_practica8_lote_y_mtu.png)

---

## 4. Resultados de las pruebas automatizadas (`pytest`) e integración continua

La suite [`tests/test_practica8.py`](../../tests/test_practica8.py) incorpora **56 pruebas nuevas** (elevando el repositorio a **246 pruebas acumuladas** de las Prácticas 2 a 8) que verifican:

- Existencia, importación `.jff` y coincidencia exacta de las **16 máquinas del Ejercicio 1** con todas las cadenas probadas en JFLAP.
- Eliminación automática del movimiento `S` en las 7 máquinas de una cinta que lo utilizan.
- **Ampliación bilateral de la cinta** hacia izquierda (índices negativos) y derecha (índices mayores que $\lvert w\rvert$).
- **Validación formal** de transiciones (símbolos fuera de $\Gamma$, $B \in \Sigma$, transiciones duplicadas, direcciones fuera de $\{L, R\}$ y sintaxis inválida).
- **Máquina no terminante** reportando `INCONCLUSO` (nunca `RECHAZADA`) bajo múltiples límites de pasos.
- Controlador paso a paso (avanzar, retroceder y descripciones instantáneas), reporte por lotes y reutilización del lienzo de la Práctica 5.
- **Puntaje adicional (MTU):** codificación binaria, decodificación, congruencia en 8 ejecuciones reales, manejo de no detención y rechazo de codificaciones mal formadas.

El flujo de GitHub Actions ([`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml)) ejecuta automáticamente toda la suite sobre **Python 3.11, 3.12 y 3.13**.

---

## 5. Conclusiones

1. Reutilizar el motor geométrico (`visualizacion.py`) y el lienzo nativo (`lienzo_flet.py`) de la Práctica 5 confirmó la ventaja de desacoplar la lógica formal de los autómatas respecto a la capa visual: bastó proyectar las transiciones `lee ; escribe, mov` y el resaltado de pasos para extender el simulador a Máquinas de Turing sin dependencias externas.
2. Implementar la cinta como estructura dispersa indexada en $\mathbb{Z}$ garantiza crecimiento bilateral real sin límites artificiales y hace visible en la interfaz cómo acarreos o marcadores se desplazan hacia índices negativos.
3. Distinguir explícitamente entre `RECHAZADA` e `INCONCLUSO` traduce directamente a código la frontera fundamental de la teoría de la computabilidad: el problema de la detención no es decidible, por lo que toda simulación práctica debe protegerse con un límite configurable de pasos.
4. La Máquina de Turing Universal demuestra constructivamente que un mismo programa fijo puede interpretar cualquier otra Máquina de Turing codificada en $\{0,1\}^*$, reproduciendo tanto sus decisiones como el contenido final de su cinta y su comportamiento de no detención.

---

## 6. Referencias (Formato APA 7.ª edición)

- Flet Developers. (2025). *Flet Documentation and Python Package Reference (Version 0.86.5)* [Documentación oficial de la herramienta]. https://flet.dev/docs/
- GitHub. (2025). *GitHub Actions Documentation: Building and testing Python* [Documentación oficial de la herramienta]. https://docs.github.com/en/actions/use-cases-and-examples/building-and-testing/building-and-testing-python
- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed., caps. 8 y 9). Pearson Educación.
- Linz, P. (2017). *An introduction to formal languages and automata* (6.ª ed.). Jones & Bartlett Learning.
- Merkel, D. (2014). Docker: Lightweight Linux containers for consistent development and deployment. *Linux Journal*, *2014*(239), Artículo 2.
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones & Bartlett Publishers.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
- Turing, A. M. (1936). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
