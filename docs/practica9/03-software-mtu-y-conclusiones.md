# Práctica 9 · Ejercicio 3: MTU en el Software Interactivo, Conclusiones y Referencias

**Teoría de la Computación · ESCOM — IPN**

---

## 1. Arquitectura modular (lógica separada de la interfaz)

Se amplió el simulador de la Práctica 8 conservando la separación estricta entre los algoritmos en Python puro y la capa gráfica en Flet, reutilizando directamente el lienzo de la Práctica 5 (`LienzoAutomataFlet` + `visualizacion.py`) y el motor de simulación directa de la Práctica 8 (`MaquinaTuring`):

| Módulo | Responsabilidad |
| :--- | :--- |
| [`src/utm.py`](../../src/utm.py) | Lógica pura de Práctica 9: codificador y decodificador estricto `codificar_esquema_p9` / `decodificar_esquema_p9`, diagnósticos con posición exacta (`ErrorCodificacionMTU`), cargador y simulador nativo de archivos `.jff` de JFLAP 7.1 (`MaquinaTuringJFLAP` para 1 cinta, *Building Blocks* con `!x`/`~` y máquinas multicinta como Copstein–Melo), controlador paso a paso (`ControladorSimulacionJFLAP`), extracción de cinta simulada y comparación automática contra el simulador directo de Práctica 8 (`simular_y_comparar_p9`). |
| [`src/practica9_catalogo.py`](../../src/practica9_catalogo.py) | Definición formal de las 3 Máquinas de Turing (`M1` Palíndromos, `M2` `0*1*`, `M3` Suma binaria `x+y`), sus 18 casos de prueba, ejemplos de la presentación de Unidad III (CS 154 `ab`, Hopcroft $0^n1^n$, Copstein–Melo original y corregida) y generador reproducible de `.jff` y `codificaciones_18_casos.txt`. |
| [`src/utm_ui.py`](../../src/utm_ui.py) | Sección interactiva Flet de la Práctica 9 integrada en [`src/app.py`](../../src/app.py): entrada única de $\langle M, w \rangle$, reconstrucción visual en `LienzoAutomataFlet` (Práctica 5), tabla $\delta$ en Markdown, importación de `.jff` de MTU, simulación paso a paso (`Step…` y `Step by BuildingBlock`), visualización de cintas/cabezas y comparación en vivo con el simulador de Práctica 8. |
| [`tests/test_practica9.py`](../../tests/test_practica9.py) | 41 pruebas automatizadas en `pytest` cubriendo los 18 casos del Ejercicio 2, 16 variantes de codificaciones mal formadas, controlador paso a paso/bloques, veredicto `INCONCLUSO`, movimiento `S = 111`, ejemplos de las diapositivas y cotejo multicinta de Copstein–Melo. |

---

## 2. Funcionalidades implementadas (3.1, 3.2 y 3.3)

### 2.1 Decodificación de $\langle M, w \rangle$ y validación detallada (3.1)

- Recibe $\langle M, w \rangle$ como una **sola cadena** en el esquema del Ejercicio 2 (`[w] D<reglas> F[<finales>]`, con `L=1`, `R=11`, `S=111`).
- Reconstruye la tupla completa $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ como instancia `MaquinaTuring` (asignando símbolos canónicos de un solo carácter cuando se ingresa una cadena arbitraria sin leyenda externa, o conservando los nombres originales cuando se selecciona un caso del catálogo).
- Muestra la **tabla de transiciones $\delta$** y dibuja el diagrama de estados y transiciones de $M$ sobre el lienzo interactivo de la Práctica 5 (`LienzoAutomataFlet`).

![Diagramas M1, M2 y M3 reconstruidos sobre el motor visual Práctica 5](../../evidencias/practica9/06_diagramas_m1_m2_m3_lienzo_p5.svg)

- **Rechazo de codificaciones mal formadas:** ante cualquier error (cadena vacía, caracteres fuera de $\{0, 1, D, F\}$, ausencia o duplicidad de `D`/`F`, orden invertido `F` antes de `D`, reglas vacías, número de campos distinto de 5, campos unarios vacíos `00`, código de dirección fuera de `{1, 11, 111}`, transiciones duplicadas no deterministas o `0` colgante tras `F`), lanza `ErrorCodificacionMTU` indicando el **segmento** y la **posición exacta (índice de carácter)** del fallo.

![Captura Flet — Rechazo detallado de codificación mal formada](../../evidencias/practica9/08_flet_practica9_error_codificacion.png)

### 2.2 Importación y simulación de la MTU `.jff` y comparación directa (3.2)

- Importa directamente el archivo JFLAP [`automatas/practica9/mtu_universal_jflap71.jff`](../../automatas/practica9/mtu_universal_jflap71.jff) (10 bloques, 131 estados internos, 299 transiciones) —y también admite máquinas multicinta como [`copstein_melo_jflap71.jff`](../../automatas/practica9/copstein_melo_jflap71.jff) (4 cintas)— ejecutando las **transiciones reales del archivo `.jff`** con fidelidad paso a paso frente a `JFLAP7.1.jar`.
- Permite avanzar una transición atómica (**`Paso atómico ▶ (Step…)`**), avanzar bloque a bloque (**`Siguiente bloque ⏭ (BuildingBlock)`**), retroceder (**`◀ Anterior`**) o ejecutar de corrido y comparar automáticamente contra el simulador directo de la Práctica 8 (`MaquinaTuring.simular`).
- Muestra en cada instante el bloque y estado actual, el contenido de cada cinta con índices y posición resaltada de cada cabeza, la traza ejecutada y el panel de congruencia (veredicto, pasos y cinta simulada extraída).
- Conserva límites de pasos configurables (`limite_pasos_mtu` y `limite_pasos_mt`) y reporta **`INCONCLUSO`** (nunca `RECHAZADA`) cuando una máquina no se detiene dentro del límite (verificado con la demo no terminante de la Práctica 8 en `test_limite_pasos_y_veredicto_inconcluso_en_mtu`).

![Captura Flet — Decodificación de M2 en lienzo P5 y simulación congruente de la MTU .jff](../../evidencias/practica9/07_flet_practica9_decodificacion_y_mtu.png)

### 2.3 Pruebas automatizadas e Integración Continua (3.3)

- Suite en [`tests/test_practica9.py`](../../tests/test_practica9.py): **41 pruebas nuevas** (**287 pruebas acumuladas** en el repositorio cubriendo Prácticas 2–9).
- Ejecución automática en GitHub Actions ([`.github/workflows/pruebas.yml`](../../.github/workflows/pruebas.yml)) con las tres versiones de Python exigidas: **3.11, 3.12 y 3.13**.
- Script de verificación integral en contenedor Docker: [`extras/comprobar_practica9.sh`](../../extras/comprobar_practica9.sh).

---

## 3. Conclusiones

1. **Distinción formal entre parametrización y universalidad:** El análisis de los repositorios del Ejercicio 1 evidenció que aceptar la descripción codificada de un autómata como entrada no basta para ser universal; simular únicamente AFD decide $A_{\text{DFA}}$ (lenguaje recursivo), mientras que una MTU verdadera debe emular el modelo completo de Turing (escritura, movimiento bidireccional, blancos y estados de aceptación arbitrarios), reconociendo el lenguaje universal $A_{\text{TM}}$.
2. **Importancia crítica de $F$ y del blanco $B$ en la arquitectura de una MTU:** Al reproducir la diapositiva 225 sobre la MTU de 4 cintas de Copstein–Melo, se constató experimentalmente que omitir el conjunto de aceptación $F$ y el símbolo blanco $B$ produce tanto falsos negativos (`0101`) como falsos positivos (`0000`). En contraste, la arquitectura por bloques de `lyhng/universal-tm` (CS 154) implementa ambos mecanismos de manera fiel a la definición estándar de $L(M)$.
3. **Extensión limpia del movimiento estacionario `S`:** El reto planteado por el profesor se resolvió añadiendo un solo estado (`q25`) y cinco transiciones al bloque `move_head` de la MTU de JFLAP 7.1 (`S = 111`), permitiendo codificar y ejecutar directamente máquinas que emplean `S` —como `M1`, `M2` y `M3`— conservando compatibilidad total con las codificaciones previas `L = 1` y `R = 11`.
4. **Fidelidad exacta entre JFLAP 7.1 y el software interactivo:** El motor `MaquinaTuringJFLAP` en Python puro ejecuta directamente el XML de `mtu_universal_jflap71.jff` y `copstein_melo_jflap71.jff` coincidiendo **al paso exacto** con la clase `TMSimulator` de `JFLAP7.1.jar` en los 18 casos del Ejercicio 2, en el ejemplo `ab` (28 bloques / 4 658 pasos) y en los 4 casos de Copstein–Melo (525, 160, 419 y 477 pasos). Asimismo, el costo en pasos (de miles a cientos de miles de pasos de la MTU por decenas de pasos de $M$) ilustra de forma tangible el principio de la tesis de Church–Turing: una cinta y la simulación universal preservan la **computabilidad**, aunque con una sobrecarga polinomial en tiempo.

---

## 4. Referencias (Formato APA 7.ª edición)

- Copstein, R., & Melo, V. (2016). *Universal Turing Machine (Trabalho 3: Linguagens Formais e Autômatos)* [Repositorio de software e informe técnico en JFLAP]. GitHub. https://github.com/rcopstein/universal-turing-machine
- De Castro Korgi, R. (2004). *Teoría de la computación: Lenguajes, autómatas, gramáticas* (ISBN 978-958-701-429-7). Universidad Nacional de Colombia, Facultad de Ciencias.
- HaiTrieuNg. (2020). *Turing-Machine-TM-that-simulates-DFA* [Repositorio de software en JFLAP]. GitHub. https://github.com/HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA
- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed., ISBN 978-84-7829-088-8). Pearson Educación.
- Kelley, D. (1995). *Teoría de autómatas y lenguajes formales* (ISBN 978-0-13-497777-5). Prentice Hall.
- Kolesnikov, D. (2017). *DFAtoTuringMachine: Turing Machine that simulates a Deterministic Finite Automaton* [Repositorio de software en JFLAP, CS 154, San José State University]. GitHub. https://github.com/dankolesnikov/DFAtoTuringMachine
- Linz, P. (2017). *An introduction to formal languages and automata* (6.ª ed., ISBN 978-1-284-07724-7). Jones & Bartlett Learning.
- Lyhng. (2018). *universal-tm: Implementation of a universal Turing machine using JFLAP* [Repositorio de software en JFLAP]. GitHub. https://github.com/lyhng/universal-tm
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package* (ISBN 978-0-7637-3834-1). Jones & Bartlett Publishers.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed., ISBN 978-1-133-18779-0). Cengage Learning.
- Turing, A. M. (1936). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
- Yazdankhah, A. (2018). *Term Project: Universal Turing Machine (UTM)* [Especificación de proyecto, CS 154: Formal Languages and Computability]. Department of Computer Science, San José State University.
