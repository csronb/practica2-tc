# Ejercicio 2. Extensión del Software Interactivo para Equivalencia GIC ↔ ADP

Este documento detalla la extensión del software interactivo (iniciado en la Práctica 2 y ampliado en las Prácticas 3, 4, 5 y 6) para **definir GIC, convertirlas a Autómatas de Pila equivalentes, simular y comparar ambos modelos paso a paso sobre el lienzo reutilizado de la Práctica 5, emitir reportes de equivalencia y ejecutar la conversión inversa ADP → GIC (puntaje adicional)**, manteniendo toda la lógica estrictamente desacoplada de la interfaz gráfica.

---

## 1. Arquitectura Desacoplada (Lógica Separada de la Interfaz)

| Capa | Archivo | Responsabilidad | Dependencias |
| :--- | :--- | :--- | :--- |
| **Núcleo de equivalencia GIC ↔ ADP** | [`src/equivalencia_gic_pda.py`](../../src/equivalencia_gic_pda.py) | Parseo/validación de GIC (estándar y BNF), analizador general **Earley** con derivación izquierda mínima verificada, conversión **GIC → ADP** (modos `estandar`, `un_estado` y `greibach`), conversión inversa **ADP → GIC** (puntaje adicional), normalizador JFLAP (`pop=1, push ∈ {0, 2}`) y comparador por lote (`ACEPTADA` / `RECHAZADA` / `INCONCLUSO` / `DISCREPANCIA`). | **Python puro** (biblioteca estándar + `pda.py`, `gramaticas.py`). Cero dependencias de Flet o librerías de grafos. |
| **Catálogo Práctica 7 y generador `.jff`** | [`src/practica7_catalogo.py`](../../src/practica7_catalogo.py) | Especificación de los 8 casos (Ejemplo de clase, Lista 6: Ej. 368, 369, 377–380 y autómata original) y generación reproducible de los 18 `.jff` de ADP y 8 `.jff` de GIC. | **Python puro**. |
| **Simulador PDA y Lienzo reutilizados** | [`src/pda.py`](../../src/pda.py), [`src/visualizacion.py`](../../src/visualizacion.py), [`src/lienzo_flet.py`](../../src/lienzo_flet.py) | Reutilización directa de `AutomataPila`, `ControladorSimulacionPila`, `paso_pda_a_estado_visual` (Práctica 6) y `LienzoAutomataFlet` arrastrable sobre `flet.canvas.Canvas` (Práctica 5). | `flet==0.86.5` sólo en `lienzo_flet.py`. |
| **Interfaz interactiva Práctica 7** | [`src/equivalencia_ui.py`](../../src/equivalencia_ui.py), [`src/app.py`](../../src/app.py) | Editor de GIC/BNF, insignias numeradas y coloreadas de correspondencia, botones de conversión directa/inversa/JFLAP, navegación paso a paso con panel **Pila en Vivo**, derivación izquierda y generador de reporte comparativo. | `flet==0.86.5`. |
| **Pruebas automatizadas** | [`tests/test_practica7.py`](../../tests/test_practica7.py) | 24 pruebas con `pytest` (separación AST, validación GIC/BNF, Earley, GIC → ADP, ADP → GIC desde pila vacía y estado final, normalización JFLAP, reportes de coincidencia/inconcluso/discrepancia y validación de todos los `.jff`). | `pytest==8.3.4` (CI Python 3.11, 3.12 y 3.13). |

---

## 2. Subsección 2.1: Definición de GIC y Conversión GIC → ADP

La sección superior de la aplicación (`src/equivalencia_ui.py`) permite:

1. **Introducir cualquier GIC con una sola variable en el lado izquierdo** de cada producción, tanto en notación estándar (`S -> aSb | λ`) como en notación Backus–Naur (`<S> ::= "a" <S> <B> | "d"`), o cargar cualquiera de los 8 casos precargados e importar/exportar archivos `.jff`. Toda entrada con más de una variable o con terminales en el lado izquierdo es rechazada explícitamente con un error descriptivo.
2. **Convertir la GIC a un ADP equivalente** seleccionando modo (`Estándar 4 bloques`, `Un estado por pila vacía` o `Directo FNG`) y criterio de aceptación (`Por pila vacía` o `Por estado final`):
   - **#1 (Azul):** transición inicial $\delta(q_0, \lambda, Z) \ni (q_1, SZ)$.
   - **#2..#(1+|P|) (Paleta diferenciada):** una transición $\lambda$ por cada producción $A \to \alpha \in P$ ($\delta(q_1, \lambda, A) \ni (q_1, \alpha)$).
   - **Terminales (Ámbar):** transiciones de lectura $\delta(q_1, a, a) \ni (q_1, \lambda)$ para cada $a \in \Sigma$.
   - **Salida (Verde):** $\delta(q_1, \lambda, Z) \ni (q_2, \lambda)$ para pila vacía ($F = \emptyset$) o $\delta(q_1, \lambda, Z) \ni (q_2, Z)$ para estado final ($F = \{q_2\}$), mostrando la explicación explícita del criterio elegido.

### Captura 1: Definición de GIC, conversión y correspondencia numerada/coloreada

![Interfaz Flet Práctica 7 — Correspondencia numerada y coloreada GIC a ADP](../../evidencias/practica7/06_flet_practica7_conversion_colores.png)

---

## 3. Subsección 2.2: Simulación Paso a Paso y Reporte Comparativo

Al evaluar una cadena $w$, el software ejecuta en paralelo ambos modelos:

1. **Analizador general de GIC (`analizar_cadena_gic` — algoritmo de Earley con avance Aycock–Horspool):**
   - Maneja de forma nativa producciones $\lambda$, ciclos unitarios (como $S \to E \to S$ en el Ej. 378), ambigüedad (Ej. 379) y recursión izquierda directa o mutua (Ej. 380) en tiempo polinomial $O(n^3)$ sin ciclarse.
   - Si la gramática acepta, reconstruye mediante programación dinámica el árbol sintáctico de costo mínimo (garantizado acíclico) y presenta la **derivación izquierda verificada** paso a paso junto con las reglas aplicadas.
   - Si se alcanza el parámetro `max_items`, devuelve `INCONCLUSO`.
2. **Simulador de Autómata de Pila (Práctica 6) sobre el lienzo existente (Práctica 5):**
   - Reutiliza `AutomataPila.simular` (BFS no determinista por configuraciones `(estado, entrada_pendiente, pila)` con transiciones $\lambda$ sin consumo de entrada) y `ControladorSimulacionPila`.
   - Permite avanzar y retroceder por transición (`⏮ Inicio`, `◀ Retroceder`, `Avanzar ▶`, `⏭ Final`), cambiar entre ramas alternativas cuando hay no determinismo, y observar en vivo el **estado activo resaltado en el lienzo**, la **entrada leída y pendiente**, el **tope** y el **contenido completo de la pila** (panel gráfico vertical **Pila en Vivo** y tabla de descripciones instantáneas).
3. **Reporte comparativo (`comparar_modelos_lote`, `generar_reporte_equivalencia_texto`):**
   - Distingue tres veredictos por modelo y cadena: **`ACEPTADA`**, **`RECHAZADA`** e **`INCONCLUSO`** (cuando `limite_alcanzado` es verdadero sin haberse hallado aceptación, como ocurre en el Ej. 380 con `S → S0` ante cadenas rechazadas).
   - Dictamen formal: una sola **discrepancia concluyente** (`ACEPTADA` vs. `RECHAZADA`) **refuta** la equivalencia exhibiendo la cadena como contraejemplo; las **coincidencias** respaldan los casos probados mientras la construcción formal justifica $L(G) = L(M)$.

### Captura 2: Simulación paso a paso de `aabb` (Paso 3/9), derivación izquierda y Pila en Vivo

![Interfaz Flet Práctica 7 — Simulación paso a paso con lienzo resaltado y Pila en Vivo](../../evidencias/practica7/07_flet_practica7_simulacion_paso3.png)

### Captura 3: Tabla de recorrido del ADP y Reporte Comparativo GIC vs. ADP

![Interfaz Flet Práctica 7 — Reporte Comparativo GIC vs ADP](../../evidencias/practica7/08_flet_practica7_reporte_comparativo.png)

### Evidencia de casos límite: `INCONCLUSO` (Ej. 380) y `DISCREPANCIA` (control negativo)

![Reporte comparativo — Distinción entre ACEPTADA, RECHAZADA, INCONCLUSO y DISCREPANCIA](../../evidencias/practica7/05_simulacion_y_reporte_equivalencia.svg)

---

## 4. Puntaje Adicional: Conversión Inversa ADP → GIC y Tratamiento del Criterio de Aceptación

La función `convertir_pda_a_gic` en [`src/equivalencia_gic_pda.py`](../../src/equivalencia_gic_pda.py) (accesible en la interfaz mediante el botón **`Convertir ADP → GIC (Inversa Extra)`**) acepta **cualquier** `AutomataPila` de la Práctica 6 o 7 y explica explícitamente cómo trata su criterio de aceptación:

1. **Si el ADP de entrada acepta por pila vacía (`criterio_aceptacion == "pila_vacia"`):**
   - Se conserva directamente $N(M)$ sin añadir estados vaciadores (salvo si $Z_0 = \lambda$, caso en que se inicializa un marcador).
   - Si alguna transición no retira exactamente un símbolo de la cima (`desapila == ""` o `|desapila| ≥ 2`), se reescribe primero a la forma $\delta(q, x, X)$ retirando exactamente 1 símbolo: una regla con `desapila = λ` se expande a una transición por cada $Y \in \Gamma$ retirando $Y$ y apilando $\gamma Y$.
2. **Si el ADP de entrada acepta por estado final (`criterio_aceptacion == "estado_final"`):**
   - Como el Teorema 6.14 con variables $[p, X, q]$ exige aceptación por pila vacía, el algoritmo aplica primero la construcción estándar $L(M) \to N(M_{\text{pv}})$ (Teorema 6.11 de Hopcroft et al., 2007):
     - Introduce un nuevo estado inicial $q_i$, un símbolo de fondo protegido $Z_\bot \notin \Gamma$ y un estado vaciador $q_v$.
     - Añade $\delta'(q_i, \lambda, Z_\bot) = \{(q_0, Z_0 Z_\bot)\}$ para impedir que el autómata original vacíe accidentalmente la pila durante la simulación.
     - Normaliza y copia todas las transiciones originales de $M$.
     - Desde cada estado final $f \in F$ y para todo $Y \in \Gamma \cup \{Z_\bot\}$ añade $\delta'(f, \lambda, Y) \ni (q_v, \lambda)$ y $\delta'(q_v, \lambda, Y) \ni (q_v, \lambda)$, permitiendo vaciar cualquier contenido residual de la pila al alcanzar un estado final.
3. **Generación de reglas y simplificación sin eliminar $\lambda$:**
   - Genera $S \to [q_0', Z_0', q]$ y las producciones numeradas/coloreadas por cada transición.
   - Elimina variables **no generadoras** (permitiendo $\lambda$ como producción generadora) y luego variables **inalcanzables** desde $S$, preservando intacto $\lambda \in L(M)$ cuando corresponde, y mapea las variables útiles a letras de un carácter compatibles con JFLAP 7.1.
   - Probado exhaustivamente en `tests/test_practica7.py` tanto con autómatas por pila vacía (Ej. 368, Ej. 369, ejemplo de clase, autómata original) como con autómatas por estado final (Anexo 1 de Práctica 6 y autómata tipo C2 con `desapila = λ` y pila residual no vacía).

---

## 5. Subsección 2.3: Pruebas Automatizadas e Integración Continua

La suite [`tests/test_practica7.py`](../../tests/test_practica7.py) incorpora **24 pruebas automatizadas** (para un total acumulado de **190 pruebas** en el repositorio) ejecutadas por [`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml) sobre **Python 3.11, 3.12 y 3.13**:

```bash
# Ejecución local o dentro del contenedor oficial
pytest -v tests/test_practica7.py
pytest -q
bash extras/comprobar_practica7.sh
```

---

## 6. Conclusiones

1. Separar el núcleo de equivalencia ([`src/equivalencia_gic_pda.py`](../../src/equivalencia_gic_pda.py)) de la interfaz Flet ([`src/equivalencia_ui.py`](../../src/equivalencia_ui.py)) permitió reutilizar directamente `AutomataPila`, `ControladorSimulacionPila` y `LienzoAutomataFlet` sin duplicar motores de simulación ni dibujo.
2. Utilizar el algoritmo de **Earley** con reconstrucción de árbol mínimo por programación dinámica dota al software de un analizador GIC completo capaz de decidir cadenas sobre gramáticas con $\lambda$, ciclos unitarios y recursión izquierda, complementando de forma rigurosa la simulación BFS del ADP.
3. La incorporación de la conversión inversa **ADP → GIC** con tratamiento automático del criterio de aceptación (estado final $\to$ pila vacía) y normalización de transiciones cierra el ciclo completo de equivalencia dentro de la misma aplicación interactiva.

---

## 7. Referencias (Formato APA 7.ª Edición)

- Aycock, J., & Horspool, R. N. (2002). Practical Earley parsing. *The Computer Journal*, *45*(6), 620–630. https://doi.org/10.1093/comjnl/45.6.620
- Earley, J. (1970). An efficient context-free parsing algorithm. *Communications of the ACM*, *13*(2), 94–102. https://doi.org/10.1145/362007.362035
- Flet Developers. (2025). *Flet Documentation and Python Package Reference (Version 0.86.5)* [Documentación oficial de la herramienta]. https://flet.dev/docs/
- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed., ISBN 978-84-7829-088-8). Pearson Educación.
- Linz, P. (2017). *An introduction to formal languages and automata* (6.ª ed., ISBN 978-1-284-07724-7). Jones & Bartlett Learning.
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package* (ISBN 978-0-7637-3834-1). Jones & Bartlett Publishers.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed., ISBN 978-1-133-18779-0). Cengage Learning.
