# Práctica 10 · Ejercicio 3: Teoría de la Computación y Compiladores, Conclusiones y Referencias

**Teoría de la Computación · ESCOM — IPN**

---

## 1. Fases de un compilador y su sustento en la Teoría de la Computación

Un compilador traduce un programa fuente escrito en un lenguaje de alto nivel a un programa objeto equivalente en lenguaje máquina o código intermedio. Siguiendo la arquitectura clásica de **Aho, Lam, Sethi y Ullman (2007, §1.2)**, el proceso se organiza en **seis fases secuenciales** apoyadas transversalmente por la **tabla de símbolos** y el **manejador de errores**:

![Arquitectura de un compilador y sustento en la Teoría de la Computación](../../evidencias/practica10/02_fases_compilador_y_teoria.svg)

| Fase del compilador | Función principal (Aho et al., 2007, §1.2) | Modelo teórico que la sustenta | Garantías y límites teóricos |
| :--- | :--- | :--- | :--- |
| **1. Análisis léxico** (*Scanner*) | Lee el flujo de caracteres del código fuente, descarta espacios/comentarios y agrupa lexemas en una secuencia de **tokens** (`id`, `num`, `if`, `+`, …). | **Expresiones regulares (ER)** y **Autómatas Finitos (AFN → AFD minimizado)** (Hopcroft et al., 2007, §3.3). | **Decidible en tiempo lineal $O(n)$** con memoria constante $O(1)$. Herramientas como `Flex`/`Lex` compilan ER directamente a tablas de AFD. |
| **2. Análisis sintáctico** (*Parser*) | Agrupa los tokens en una estructura jerárquica (**árbol de sintaxis** o AST) verificando que el programa siga las reglas gramaticales (bloques anidados, precedencia de operadores). | **Gramáticas Independientes del Contexto (GIC)** y **Autómatas con Pila (ADP)** deterministas (`LL(k)`, `LR(k)`, `LALR`) (Hopcroft et al., 2007, §5.3). | **Decidible** ($O(n)$ para gramáticas deterministas `LL`/`LR`, $O(n^3)$ en general vía CYK/Earley). Un AFD no basta porque no puede contar anidamientos arbitrarios (p. ej. paréntesis balanceados). |
| **3. Análisis semántico** | Verifica coherencia dependiente del contexto: declaración previa de variables, compatibilidad de tipos, aridad de funciones y alcances (*scopes*). | **Gramáticas con atributos**, sistemas de tipos y **Máquinas de Turing** para la noción general de propiedades semánticas; acotado por la **indecidibilidad y el Teorema de Rice** (Hopcroft et al., 2007, §9.3). | Las reglas estáticas locales (tipado estático) son decidibles, pero **propiedades semánticas dinámicas generales** (¿habrá división entre cero?, ¿se desreferenciará `null`?) son **indecidibles**. |
| **4. Generación de código intermedio** | Traduce el AST anotado a una representación independiente de la máquina destino (p. ej. código de tres direcciones `TAC` o forma `SSA`). | **Traducción dirigida por sintaxis** sobre GIC y **grafos de flujo de control (CFG)**. | **Computable y decidible** en tiempo polinomial respecto al tamaño del AST. |
| **5. Optimización de código** | Transforma el código intermedio para reducir tiempo de ejecución, memoria o energía preservando la semántica (propagación de constantes, eliminación de código muerto, reducción de fuerza). | Análisis de flujo de datos sobre retículos finitos; limitado estrictamente por el **problema de la detención** y el **Teorema de Rice** (Hopcroft et al., 2007, §9.3). | La **optimización perfecta** (hallar el programa equivalente más corto o detectar todo código inalcanzable) es **indecidible**. Los compiladores aplican aproximaciones conservadoras (*sound*) que nunca alteran el significado del programa. |
| **6. Generación de código objeto** | Mapea el código intermedio optimizado a instrucciones concretas del procesador destino, asigna registros y planifica instrucciones. | Selección de instrucciones (recorrido de árboles/autómatas de árboles) y **coloración de grafos de interferencia** (teoría de grafos). | Decidible, pero la asignación óptima de registros equivale a **$k$-coloración de grafos**, problema **NP-completo** (Sipser, 2012, cap. 7); se resuelve con heurísticas polinomiales (Chaitin–Briggs). |

---

## 2. Ejemplos concretos

### 2.1 Análisis léxico: expresión regular y AFD para identificadores (construido en AUTECH)

En la mayoría de los lenguajes imperativos (C, C++, Java, Python), un identificador válido debe iniciar con una **letra** (`[A-Za-z]`) o un **guion bajo** (`_`), seguido de cero o más **letras**, **dígitos** (`[0-9]`) o **guiones bajos**.

- **Expresión regular:**
  $$R_{\text{id}} = (L \cup \{\_\})(L \cup D \cup \{\_\})^*$$
  donde $L = \{a, \dots, z, A, \dots, Z\}$ y $D = \{0, \dots, 9\}$. Para modelarlo de forma compacta y directa en **AUTECH** (sin explotar a 63 flechas por estado), agrupamos los caracteres en sus tres clases de equivalencia léxica $\Sigma_{\text{abs}} = \{\texttt{l}, \texttt{d}, \texttt{\_}\}$ (`l` = letra, `d` = dígito, `_` = guion bajo):
  $$R_{\text{id, abs}} = (\texttt{l} + \texttt{\_})(\texttt{l} + \texttt{d} + \texttt{\_})^*$$

- **Definición formal del AFD completo:**
  $$A_{\text{id}} = (\{q_0, q_1, q_{\text{err}}\},\; \{\texttt{l}, \texttt{d}, \texttt{\_}\},\; \delta_{\text{id}},\; q_0,\; \{q_1\})$$

| Estado | `l` *(letra)* | `_` *(guion bajo)* | `d` *(dígito)* | Rol del estado |
| :--- | :---: | :---: | :---: | :--- |
| → `q0` | `q1` | `q1` | `q_err` | Estado inicial: exige letra o `_` como primer carácter. |
| `*` `q1` | `q1` | `q1` | `q1` | Estado de aceptación: permite letras, dígitos o `_` indefinidamente. |
| `q_err` | `q_err` | `q_err` | `q_err` | Estado trampa (sumidero): rechaza cadenas que inician con dígito. |

- **Pruebas verificadas (`tests/test_practica10.py`):**
  - **Aceptadas:** `x` (`l`), `_tmp` (`_lll`), `contador_1` (`llllllll_d`), `A9_b0` (`ld_ld`), `__init__` (`__llll__`).
  - **Rechazadas:** `λ` (vacía, queda en `q0`), `1abc` (`dlll` → `q_err`), `9` (`d` → `q_err`), `0_var` (`d_lll` → `q_err`), `mi-var` (carácter `-` fuera de $\Sigma$).

#### Capturas reales de AUTECH — AFD de identificadores ($A_{\text{id}}$)

El autómata $A_{\text{id}}$ ([`automatas/practica10/ej3_afd_identificadores.jff`](../../automatas/practica10/ej3_afd_identificadores.jff)) se cargó y verificó en la herramienta **Construcción de autómatas y Expresiones Regulares** de AUTECH (`3 estados · 9 transiciones`), comprobando mediante **Probar cadenas** las 5 cadenas válidas (`l`, `_`, `ld`, `_ldd`, `l_d`) y las 4 inválidas (`d`, `dl`, `d_`, `ddd`):

![AFD de identificadores en AUTECH (q0, q1 final, q_err sumidero)](../../evidencias/practica10/autech_ej3_afd_identificadores.png)

![Pruebas por lote del AFD de identificadores en AUTECH (5 aceptadas y 4 rechazadas)](../../evidencias/practica10/autech_ej3_afd_pruebas.png)

---

### 2.2 Análisis sintáctico: gramática para expresiones aritméticas y derivación

Para evitar ambigüedad y codificar directamente la **precedencia** (`*` tiene mayor precedencia que `+`) y la **asociatividad por la izquierda**, se define la gramática independiente del contexto $G_{\text{arit}} = (V, T, P, E)$ (Aho et al., 2007, §2.2; Hopcroft et al., 2007, §5.3):

- **Variables:** $V = \{E, T, F\}$ (expresión, término, factor)
- **Terminales:** $T = \{\texttt{id}, \texttt{+}, \texttt{*}, \texttt{(}, \texttt{)}\}$
- **Símbolo inicial:** $E$
- **Producciones $P$:**
  $$\begin{aligned}
  E &\to E + T \;\mid\; T \\
  T &\to T * F \;\mid\; F \\
  F &\to (E) \;\mid\; \texttt{id}
  \end{aligned}$$

#### Derivación más a la izquierda de la expresión `id + id * id`

$$
\begin{aligned}
E &\Rightarrow E + T \\
  &\Rightarrow T + T \\
  &\Rightarrow F + T \\
  &\Rightarrow \texttt{id} + T \\
  &\Rightarrow \texttt{id} + T * F \\
  &\Rightarrow \texttt{id} + F * F \\
  &\Rightarrow \texttt{id} + \texttt{id} * F \\
  &\Rightarrow \texttt{id} + \texttt{id} * \texttt{id}
\end{aligned}
$$

![Árbol de derivación para id + id * id](../../evidencias/practica10/03_arbol_derivacion_aritmetica.svg)

La estructura estratificada ($E \to T \to F$) garantiza que el subárbol de `id * id` quede subordinado al operando derecho de `+`, produciendo una única interpretación semántica `id + (id * id)` sin ambigüedad.

---

### 2.3 Límites de indecidibilidad: una propiedad que ningún compilador puede decidir en general

**Propiedad elegida: Eliminación perfecta de código muerto (alcanzabilidad de una sentencia).**

Considérese la siguiente pregunta que un optimizador ideal desearía responder de forma exacta para cualquier programa $P$ y cualquier sentencia etiquetada $s$ dentro de $P$:

> *«¿La sentencia $s$ es inalcanzable para toda entrada posible (es decir, puede eliminarse siempre sin alterar el comportamiento del programa)?»*

Formalmente, definimos el lenguaje:

$$L_{\text{muerto}} = \{ \langle P, s \rangle \mid \text{ninguna ejecución del programa } P \text{ alcanza la sentencia } s \}.$$

**Demostración de indecidibilidad (dos vías equivalentes):**

1. **Reducción directa desde $A_{\text{TM}}$ (problema de aceptación de MT):**
   Supongamos por contradicción que existiera un compilador/decisor $D$ que decidiera $L_{\text{muerto}}$. Dada una instancia arbitraria $\langle M, w \rangle$ de $A_{\text{TM}}$, construimos el programa:
   ```text
   programa P_{M,w}(x):
     simular M(w)
     s: imprimir("alcanzada")
   ```
   Observamos que la sentencia `s` se alcanza si y sólo si $M$ acepta (o se detiene en) $w$; es decir, $\langle P_{M,w}, s \rangle \in L_{\text{muerto}} \iff \langle M, w \rangle \notin H_{\text{TM}}$. Invocando $D(\langle P_{M,w}, s \rangle)$ e invirtiendo su respuesta, decidiríamos el problema de la detención $H_{\text{TM}}$, lo cual es imposible (Turing, 1936; Sipser, 2012, §5.1).

2. **Aplicación del Teorema de Rice (Rice, 1953; Hopcroft et al., 2007, §9.3.3):**
   El **Teorema de Rice** establece que *toda propiedad no trivial de los lenguajes recursivamente enumerables (es decir, del comportamiento semántico de las Máquinas de Turing) es indecidible*. La propiedad «el programa acepta/produce el mismo comportamiento que otro programa $Q$» (*equivalencia de programas*, $L_{\text{eq}}$) y «el programa nunca entra en bucle infinito para ninguna entrada» (*terminación total*) son propiedades semánticas no triviales (algunos programas las cumplen y otros no). Por el Teorema de Rice, **ningún compilador puede decidirlas en general**.

**Consecuencia en la ingeniería de compiladores:** Los compiladores reales (GCC, Clang/LLVM, javac) **no intentan resolver el problema exacto**; en su lugar emplean **análisis estáticos conservadores** (flujo de datos sobre el grafo de flujo de control) que únicamente eliminan una sentencia cuando pueden *demostrar* por reglas sintácticas/locales que es inalcanzable (por ejemplo, código inmediatamente posterior a un `return` incondicional o dentro de `if (false)`), aceptando conscientemente falsos negativos para nunca introducir errores semánticos ni quedarse en bucle infinito durante la compilación.

---

## 3. Discusión: la Teoría de la Computación como fundamento de los compiladores

La construcción de compiladores es una de las aplicaciones más directas, exitosas y completas de la Teoría de la Computación en la ingeniería de software:

1. **Principio de mínima potencia necesaria (Jerarquía de Chomsky):** Un compilador no utiliza una Máquina de Turing general para analizar sintaxis ni un ADP para analizar tokens. Al descomponer la compilación en capas y asignar a cada capa el **modelo formal más débil suficiente** (ER/AFD para lo léxico, GIC/ADP para lo sintáctico), se obtienen analizadores con **garantía matemática de terminación** y **tiempo lineal $O(n)$**, además de poder generarlos automáticamente a partir de especificaciones declarativas (`Lex`/`Flex`, `Yacc`/`Bison`, `ANTLR`).
2. **Garantías de corrección y ausencia de ambigüedad:** Las propiedades algebraicas de las ER, la minimización de AFD (Hopcroft, 1971) y la teoría de gramáticas `LL(k)`/`LR(k)` permiten demostrar formalmente que un lenguaje de programación no tiene ambigüedades sintácticas antes siquiera de escribir el código del compilador.
3. **Cartografía exacta de lo posible, lo intratable y lo imposible:** La teoría de la **complejidad** explica por qué la asignación óptima de registros y la planificación óptima de instrucciones requieren heurísticas (al ser NP-completos), mientras que la teoría de la **computabilidad** (problema de la detención y Teorema de Rice) evita que los diseñadores de compiladores pierdan tiempo intentando construir verificadores o optimizadores «perfectos» imposibles, guiándolos hacia análisis estáticos seguros y decidibles.

---

## 4. Conclusiones

### Retos encontrados
- **Diseñar variantes reconocedoras limpias para un simulador visual (AUTECH):** Al construir $M_1^{\text{loop}}$ y $M_2^{\text{loop}}$, un bucle que avanza infinitamente hacia la derecha sobre celdas en blanco desborda visualmente la cinta; diseñar un **ciclo acotado de periodo 2** entre dos estados (`q1 ↔ q_inf` sobre `{X, 0}` y `q2 ↔ q_inf` sobre `{Y, b, Z}`) permitió observar en AUTECH exactamente la detención preventiva por límite de pasos (**`⏱️ Simulación no concluyente — Se alcanzó el límite de 500 pasos sin observar una parada.`**), sin desbordar la cinta y garantizando $L(M^{\text{loop}}) = L(M)$.
- **Distinguir complejidad pseudopolinomial de polinomial:** Tanto la programación dinámica de la mochila $O(nW)$ como BFS en el problema de los jarrones $O(C_1 C_2)$ parecen «rápidos» a primera vista, pero ambos son exponenciales respecto al tamaño binario de la entrada; contrastarlos con el algoritmo de Euclides $O(\log \max(C_1, C_2))$ aclaró de forma muy concreta la frontera entre $\text{P}$ y $\text{NP}$-completo.

### Aprendizajes
- Una simulación experimental (por amplia que sea) solo aporta evidencia sobre casos finitos; la **decidibilidad** exige una **demostración formal de terminación** basada en invariantes y cotas en función de $|w|$.
- La diferencia entre **reconocer** y **decidir** es estructural: dos máquinas que aceptan exactamente el mismo lenguaje pueden diferir radicalmente en su utilidad algorítmica si una de ellas diverge en entradas fuera del lenguaje.
- Los cuatro bloques temáticos del curso (autómatas finitos, gramáticas/ADP, Máquinas de Turing y decidibilidad/complejidad) no son temas aislados, sino exactamente las piezas que ensamblan un compilador real.

### Aplicaciones
- **Ingeniería de compiladores e intérpretes:** diseño de analizadores léxicos (`Flex`), parsers (`Bison`/`ANTLR`), sistemas de tipos y analizadores estáticos conservadores (linters, sanitizadores y pases de optimización en LLVM).
- **Verificación formal y modelado de sistemas:** modelado de protocolos y problemas de planificación como grafos de estados finitos (*model checking*), así como identificación temprana de problemas NP-completos (como la mochila o la asignación de recursos) para aplicar heurísticas, aproximaciones o programación dinámica según el rango de los datos.

---

## 5. Referencias (Formato APA 7.ª edición)

- Aho, A. V., Lam, M. S., Sethi, R., & Ullman, J. D. (2007). *Compilers: Principles, techniques, and tools* (2.ª ed., ISBN 978-0-321-48681-3). Pearson / Addison-Wesley.
- Hopcroft, J. E. (1971). An $n \log n$ algorithm for minimizing states in a finite automaton. En Z. Kohavi & A. Paz (Eds.), *Theory of machines and computations* (pp. 189–196). Academic Press. https://doi.org/10.1016/B978-0-12-417750-5.50022-1
- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed., ISBN 978-84-7829-088-8). Pearson Educación.
- Hurtado Avilés, G. (2025). *AUTECH* [Aplicación móvil para Android]. Google Play. https://play.google.com/store/apps/details?id=ovh.gabrielhuav.autech
- Karp, R. M. (1972). Reducibility among combinatorial problems. En R. E. Miller & J. W. Thatcher (Eds.), *Complexity of computer computations* (pp. 85–103). Plenum Press. https://doi.org/10.1007/978-1-4684-2001-2_9
- Linz, P. (2017). *An introduction to formal languages and automata* (6.ª ed., ISBN 978-1-284-07724-7). Jones & Bartlett Learning.
- Rice, H. G. (1953). Classes of recursively enumerable sets and their decision problems. *Transactions of the American Mathematical Society*, *74*(2), 358–366. https://doi.org/10.1090/S0002-9947-1953-0053041-6
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed., ISBN 978-1-133-18779-0). Cengage Learning.
- Turing, A. M. (1936). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
