# Ejercicio 3. Visualización de Autómatas y Simulación Gráfica en el Software Interactivo

En este documento se presenta el desarrollo completo del **Ejercicio 3** de la Práctica 5: la extensión del software interactivo en Python puro y Flet (`flet[web]==0.86.5`) para **dibujar autómatas directamente sobre el lienzo de Flet (`flet.canvas.Canvas`)** sin ninguna biblioteca externa de diagramación de grafos, aplicar la visualización a todas las conversiones de las **Prácticas 3 y 4**, ejecutar **simulación gráfica paso a paso** y verificar el comportamiento con pruebas automatizadas en `pytest` sobre Python 3.11, 3.12 y 3.13.

---

## 1. Arquitectura Desacoplada (Cálculo Separado del Dibujo)

Conforme al requisito **3.3**, toda la lógica geométrica y de simulación gráfica está completamente desacoplada de la capa visual de Flet:

| Capa | Archivo | Responsabilidad | Dependencias |
| :--- | :--- | :--- | :--- |
| **Cálculo geométrico y simulación visual** | [`src/visualizacion.py`](../../src/visualizacion.py) | Procedimiento propio de posicionamiento inicial (`calcular_posiciones_iniciales`), reubicación acotada (`reubicar_estado`), detección bajo cursor (`encontrar_estado_en_punto`), geometría de aristas/curvas/ciclos/flechas (`construir_escena_automata`), recorrido paso a paso sincronizado con `AutomataFinito.simular` (`calcular_recorrido_visual`, `ControladorSimulacionGrafica`) y exportador vectorial puro (`exportar_escena_svg`). | **Python puro** (biblioteca estándar + `automata.py`). Cero dependencias de Flet ni bibliotecas de grafos. |
| **Lienzo interactivo en Flet** | [`src/lienzo_flet.py`](../../src/lienzo_flet.py) | Traduce `EscenaAutomata` y `EstadoVisualSimulacion` a primitivas nativas de `flet.canvas` (`Rect`, `Line`, `Circle`, `Path` con `MoveTo`/`LineTo`/`QuadraticTo`/`CubicTo`/`Close`, `Text`) envueltas en un `GestureDetector` que soporta arrastre en vivo de cualquier estado. | `flet==0.86.5` y `visualizacion.py`. |
| **Interfaz unificada (Prácticas 1–5)** | [`src/app.py`](../../src/app.py) | Integra el lienzo principal interactivo con controles de simulación gráfica (`Inicio`, `Retroceder`, `Avanzar`, `Final`) y los pares de lienzos comparativos (Original vs. Obtenido) para las conversiones de las Prácticas 3 y 4. | `flet==0.86.5`, `lienzo_flet.py`, núcleo del curso. |
| **Pruebas automatizadas** | [`tests/test_practica5.py`](../../tests/test_practica5.py) | Verifica por AST la separación de capas, unicidad de posiciones en todos los casos de Prácticas 3 y 4, geometría sin encimamiento, coincidencia exacta de la secuencia resaltada con el simulador y coincidencia del veredicto final con prácticas anteriores. | `pytest==8.3.4` (CI en Python 3.11, 3.12 y 3.13). |

---

## 2. Subsección 3.1: Dibujo del Autómata sobre el Lienzo de Flet

### 2.1. Representación gráfica completa (AFD, AFN y AFN-$\lambda$)
Cualquier autómata importado desde `.jff`, `.json` o `.xml`, o definido manualmente desde la Sección 1 de la aplicación, se dibuja automáticamente en el lienzo nativo `flet.canvas.Canvas`:
- **Estados:** círculos con radio adaptativo al número de estados (`_calcular_radio_adaptativo`) y nombre centrado con tamaño de fuente ajustado para nombres simples (`A`, `q0`) y subconjuntos compuestos (`{q0,q1,q2}`).
- **Estado inicial ($q_0$):** relleno azul claro diferenciador y flecha entrante dirigida hacia la circunferencia izquierda de $q_0$ (con entrada diagonal de respaldo si $q_0$ se arrastra pegado al borde).
- **Estados de aceptación ($F$):** doble círculo concéntrico (anillo interior a $r - 5\,\text{px}$).
- **Transiciones y etiquetas sin encimamiento:**
  - **Agrupación por par $(u, v)$ y compresión de rangos:** todas las transiciones entre el mismo par de estados se combinan en una única arista sobre una pastilla redondeada dibujada al frente y repelida de los nodos y de otras etiquetas. Para alfabetos grandes (como los validadores de la Práctica 4), `formatear_etiqueta_simbolos` compacta automáticamente secuencias contiguas en rangos legibles (p. ej. `a-z, 0-9, _`), conservando íntegras las etiquetas de alfabetos pequeños (`0, 1`, `0, 1, 2`).
  - **Ciclos sobre un mismo estado ($u \to u$):** se selecciona el sector angular más despejado alrededor de $u$ (`_elegir_angulo_ciclo`) evitando aristas incidentes, la flecha inicial y los cuatro bordes del lienzo, y se traza una **curva Bézier cúbica** (`CubicTo`) exterior con punta de flecha tangente exacta y etiqueta en el ápice externo.
  - **Transiciones en ambos sentidos ($u \to v$ y $v \to u$):** al detectar la arista inversa, ambas se trazan como **curvas Bézier cuadráticas** (`QuadraticTo`) desplazadas a lo largo de la normal izquierda respecto a su dirección respectiva; como los vectores dirección son opuestos, ambas curvas y sus etiquetas quedan en **lados contrarios** sin encimarse jamás.
  - **Evasión de nodos intermedios:** si una arista en un solo sentido pasaría a menos de $1.45 r$ de un tercer estado $w$, se eleva automáticamente como curva cuadrática para rodearlo.

![Dibujo de AFN-λ y AFD bidireccional con ciclos sin encimamiento](../../evidencias/practica5/01_dibujo_afn_lambda_y_afd_bidireccional.svg)

### 2.2. Procedimiento propio de posicionamiento inicial y reubicación por arrastre
El algoritmo `calcular_posiciones_iniciales` en [`src/visualizacion.py`](../../src/visualizacion.py) calcula las coordenadas iniciales sin depender de bibliotecas externas ni de las coordenadas del archivo `.jff`:
1. **Descomposición en capas BFS desde $q_0$:** calcula la distancia mínima desde el estado inicial; los estados inaccesibles (como los de los ejercicios de minimización 151–157) se colocan ordenadamente en una capa final.
2. **Distribución adaptativa:**
   - Para autómatas compactos ($\le 6$ capas y $\le 14$ estados), distribuye las capas de izquierda a derecha y escalona verticalmente los nodos dentro de cada columna con un ligero desplazamiento horizontal alternado cuando una columna tiene 3 o más estados.
   - Para autómatas extensos ($> 6$ capas o $> 14$ estados, como los AFN-$\lambda$ de Kleene I o los validadores), emplea un recorrido en **serpentín (*boustrophedon*)** ordenado por descubrimiento BFS.
3. **Resolución determinista de colisiones (`_resolver_colisiones`):** ejecuta hasta 45 rondas de separación por repulsión acotada al lienzo y una verificación final que **garantiza matemáticamente que cada estado tiene una coordenada `(x, y)` única**.
4. **Reubicación interactiva arrastrando:** en [`src/lienzo_flet.py`](../../src/lienzo_flet.py), un `ft.GestureDetector` captura `on_pan_start`, `on_pan_update` y `on_pan_end`; identifica el estado bajo el cursor con `encontrar_estado_en_punto`, actualiza sus coordenadas acotadas con `reubicar_estado` y recalcula en tiempo real todas las aristas, curvas, puntas de flecha y etiquetas. El botón **`Restablecer posiciones`** devuelve el diagrama al layout inicial calculado por el procedimiento propio.

### 2.3. Aplicación a los resultados de las Prácticas 3 y 4 (Original vs. Obtenido)
La aplicación muestra dos lienzos interactivos independientes (ambos arrastrables) lado a lado para contrastar visualmente el autómata original frente al obtenido en cada conversión:
- **Práctica 3 (Sección 3 de la app):**
  - *2.2 Eliminación de transiciones $\lambda$:* AFN-$\lambda$ original vs. AFN sin $\lambda$ obtenido.
  - *2.3 Construcción de subconjuntos:* AFN / AFN-$\lambda$ original vs. AFD alcanzable obtenido.
  - *2.4 Minimización de AFD:* AFD original vs. AFD mínimo obtenido.
  - *2.4 Equivalencia de AFD:* AFD 1 mínimo vs. AFD 2 mínimo.
- **Práctica 4:**
  - *Ejercicio 2 (ER $\to$ Autómata, Sección 6):* comparador configurable entre AFN-$\lambda$ (Kleene I), AFN sin $\lambda$, AFD por subconjuntos, AFD mínimo y la pieza parcial actual de Thompson, con botones directos para enviar el AFN-$\lambda$ o el AFD mínimo al simulador gráfico.
  - *Ejercicio 3 (AFD $\to$ ER, Sección 7):* AFD original importado desde `.jff` vs. AFD mínimo reconstruido a partir de la expresión regular obtenida por eliminación de estados.
  - *Ejercicio 4 (Validadores, Sección 8):* AFD antes de minimizar vs. AFD mínimo de los cuatro validadores (`correo`, `telefono_nacional`, `url`, `fecha`).

![Visualización comparativa de conversiones de Prácticas 3 y 4](../../evidencias/practica5/02_comparativa_practica3_y_4.svg)

---

## 3. Subsección 3.2: Simulación Gráfica Paso a Paso

La simulación gráfica se apoya en `calcular_recorrido_visual` y `ControladorSimulacionGrafica` ([`src/visualizacion.py`](../../src/visualizacion.py)), consumiendo directamente la traza generada por `AutomataFinito.simular(cadena)`:

- **Navegación símbolo por símbolo:** el usuario introduce cualquier cadena (o la deja vacía para $\lambda$) y navega con **`⏮ Inicio`**, **`◀ Retroceder`**, **`Avanzar ▶`** y **`⏭ Final`**.
- **Resaltado dinámico en el lienzo:**
  - **En AFD:** resalta el estado actual y la arista exacta utilizada al consumir el símbolo.
  - **En AFN y AFN-$\lambda$:** resalta simultáneamente el **conjunto completo de estados activos** tras la $\lambda$-clausura, distinguiendo en color **ámbar** las transiciones directas tomadas con el símbolo leído y en **violeta** las transiciones $\lambda$ recorridas en la clausura.
- **Progreso de la cadena y veredicto final:** muestra en cada paso el prefijo ya leído (`Cadena leída: [...]`), el símbolo actual y el sufijo restante (`Restante: [...]`). Al llegar al último paso, indica explícitamente **`ACEPTADA`** (resaltando los estados de aceptación alcanzados en verde) o **`RECHAZADA`** (resaltando el conjunto final en rojo).

![Simulación gráfica paso a paso en AFN-λ Ej. 196](../../evidencias/practica5/03_simulacion_grafica_paso_a_paso.svg)

---

## 4. Subsección 3.3: Pruebas Automatizadas e Integración Continua

La suite [`tests/test_practica5.py`](../../tests/test_practica5.py) añade **52 pruebas automatizadas** (para un total acumulado de **135 pruebas** en el repositorio) ejecutadas por `.github/workflows/pruebas.yml` sobre **Python 3.11, 3.12 y 3.13**:

1. **Separación cálculo/dibujo (`test_calculo_separado_del_dibujo_sin_dependencias_externas`):** inspecciona el AST de `src/visualizacion.py` y `src/gramaticas.py` para garantizar cero importaciones de `flet`, `graphviz`, `networkx`, `pydot`, `matplotlib` o `tkinter`.
2. **Unicidad de posiciones (`test_posiciones_unicas_*`):** comprueba que cada estado recibe una tupla `(x, y)` única, finita, dentro del lienzo y sin colisiones en todos los 20 casos de la Práctica 3 y sus tres conversiones (sin $\lambda$, subconjuntos y mínimo), en los 7 casos del Ejercicio 3 de la Práctica 4, en las conversiones de ER $\to$ Autómata, en los 4 validadores y en casos límite (1 estado y grafos de 25 estados con inaccesibles).
3. **Geometría y arrastre (`test_geometria_ciclos_bidireccionales_sin_encimamiento_y_arrastre`):** comprueba que los ciclos son curvas cúbicas con etiqueta exterior, que las aristas bidireccionales se curvan hacia lados opuestos (producto cruzado con signos contrarios) y que `encontrar_estado_en_punto` + `reubicar_estado` actualizan la escena correctamente.
4. **Coincidencia exacta de la secuencia resaltada (`test_secuencia_estados_resaltados_coincide_con_simulador`):** recorre hacia adelante y hacia atrás paso a paso AFD, AFN y AFN-$\lambda$ verificando que `estados_activos`, `cadena_leida`, `cadena_restante`, transiciones resaltadas y veredicto coinciden exactamente con `AutomataFinito.simular`.
5. **Coincidencia con prácticas anteriores (`test_resultado_final_coincide_con_practicas_anteriores`):** contrasta la simulación gráfica contra el autómata de aplicación de la Práctica 2 (`ej5_pacman_ampliado`), las conversiones de la Práctica 3 y las expresiones regulares y validadores de la Práctica 4.
