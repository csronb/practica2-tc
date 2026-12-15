# Práctica 10 · Ejercicio 2: Modelado de Problemas Computacionales con la Teoría de la Computación

**Teoría de la Computación · ESCOM — IPN**

---

Se seleccionaron **dos problemas computacionales clásicos** de la lista del enunciado con propiedades complementarias de complejidad y modelado:

1. **Problema de la mochila 0/1 (versión de decisión con cota $K$):** modelado mediante una **Máquina de Turing**; ilustra un problema **decidible pero intratable** (**NP-completo**, sin algoritmo polinomial conocido).
2. **Problema de los jarrones:** modelado mediante un **grafo dirigido de estados / Autómata Finito Determinista (AFD)**; ilustra un problema **decidible** donde la búsqueda sobre el grafo es pseudopolinomial, pero su caracterización algebraica (teorema de Bézout) lo decide en **tiempo polinomial**.

Ambos modelos están implementados y verificados automáticamente en [`src/practica10_modelos.py`](../../src/practica10_modelos.py) y [`tests/test_practica10.py`](../../tests/test_practica10.py).

---

## 1. Problema de la mochila 0/1 (*0/1 Knapsack Decision Problem*)

### 1.1 Formulación como problema de decisión (lenguaje y codificación)

En su versión de optimización, el problema pide maximizar el valor total de los objetos elegidos sin exceder una capacidad $W$. Para formularlo como **problema de decisión** (Sipser, 2012, §7.5), introducimos una cota inferior de valor $K \in \mathbb{N}$:

- **Instancia:** Una tupla $I = \big((w_1, v_1), (w_2, v_2), \dots, (w_n, v_n), W, K\big)$ donde $n \ge 1$, cada objeto $i \in \{1, \dots, n\}$ tiene peso entero positivo $w_i \in \mathbb{Z}^+$ y valor entero no negativo $v_i \in \mathbb{N}$, $W \in \mathbb{N}$ es la capacidad máxima de la mochila y $K \in \mathbb{N}$ es el valor objetivo mínimo.
- **Codificación como cadena $\langle I \rangle$:** Sobre el alfabeto $\Sigma = \{0, 1, \text{,}, \text{;}, \text{\#}\}$, cada entero se escribe en **binario sin ceros a la izquierda** (`bin(x)`), los pares peso–valor se separan con `,`, los objetos con `;` y los parámetros globales $W$ y $K$ se delimitan con `#`:
  $$\langle I \rangle = \text{bin}(w_1)\text{,}\text{bin}(v_1)\text{;}\dots\text{;}\text{bin}(w_n)\text{,}\text{bin}(v_n)\text{\#}\text{bin}(W)\text{\#}\text{bin}(K).$$
  Por ejemplo, para 4 objetos $(2,3), (3,4), (4,5), (5,8)$ con $W = 7$ y $K = 11$:
  $$\langle I \rangle = \texttt{10,11;11,100;100,101;101,1000\#111\#1011}.$$
  La longitud de la entrada es $|x| = O\!\left(n (\log w_{\max} + \log v_{\max}) + \log W + \log K\right)$.
- **Lenguaje formal:**
  $$\text{MOCHILA} = \left\{ \langle I \rangle \in \Sigma^* \;\middle|\; \exists\, S \subseteq \{1, \dots, n\} \text{ tal que } \sum_{i \in S} w_i \le W \;\land\; \sum_{i \in S} v_i \ge K \right\}.$$

**Ejemplos de pertenencia (verificados en `test_mochila_fuerza_bruta_y_dp_coinciden`):**
- Con $I_1 = \big((2,3),(3,4),(4,5),(5,8), W=7, K=11\big)$: eligiendo $S = \{1, 4\}$ se obtiene peso $2+5=7 \le 7$ y valor $3+8=11 \ge 11$, por lo que **$\langle I_1 \rangle \in \text{MOCHILA}$**.
- Con $I_2 = \big((2,3),(3,4),(4,5),(5,8), W=7, K=12\big)$: el valor óptimo alcanzable con capacidad $7$ es $11 < 12$, por lo que **$\langle I_2 \rangle \notin \text{MOCHILA}$**.

### 1.2 Modelado con Máquinas de Turing y justificación del concepto elegido

**Concepto elegido:** **Máquina de Turing determinista (MT)** de múltiples cintas (equivalente en computabilidad a una MT de una cinta por Sipser, 2012, Teorema 3.13) y su contraparte **MT no determinista (MTND)** para el análisis de la clase **NP**.

**¿Por qué una Máquina de Turing y no un AFD o un ADP?**
- Un **Autómata Finito (AFD)** solo dispone de memoria finita $O(1)$ y no puede sumar enteros binarios de longitud arbitraria ni comparar simultáneamente las dos desigualdades $\sum w_i \le W$ y $\sum v_i \ge K$.
- Un **Autómata con Pila (ADP)** solo accede a la cima de una única pila LIFO y no puede retener simultáneamente el peso acumulado, el valor acumulado y el catálogo completo de pesos/valores para compararlos contra $W$ y $K$.
- La **Máquina de Turing** posee memoria de lectura/escritura ilimitada y acceso bidireccional, lo cual permite: (1) mantener un contador binario $m \in \{0, 1\}^n$ que enumere los $2^n$ subconjuntos posibles $S$, (2) sumar en cintas auxiliares los pesos y valores binarios de los elementos seleccionados y (3) comparar los totales contra $W$ y $K$.

### 1.3 Representación del modelo (arquitectura de MT y pseudocódigo)

```mermaid
flowchart LR
    A["Entrada ⟨I⟩ en Cinta 1"] --> B{"Validar sintaxis de ⟨I⟩"}
    B -- "Mal formada" --> R["Rechazar (q_rej)"]
    B -- "Válida" --> C["Inicializar máscara m = 0^n en Cinta 2"]
    C --> D["Acumular peso P y valor V de los bits activos de m en Cintas 3 y 4"]
    D --> E{"¿P ≤ W y V ≥ K?"}
    E -- "Sí" --> AC["Aceptar (q_acc)"]
    E -- "No" --> F{"¿m = 1^n?"}
    F -- "Sí (agotados los 2^n subconjuntos)" --> R
    F -- "No" --> G["Incrementar m ← m + 1 en Cinta 2"]
    G --> D
```

#### Pseudocódigo de la MT decididora $M_{\text{mochila}}$ (fuerza bruta sistemática)

```text
Algoritmo M_mochila(⟨I⟩):
  1. Verificar que ⟨I⟩ respete el formato binario w1,v1;...;wn,vn#W#K.
     Si no es válida, RECHAZAR.
  2. Inicializar en Cinta 2 un vector binario m = (m_1, ..., m_n) ← (0, ..., 0).
  3. Repetir para las 2^n asignaciones de m desde 0^n hasta 1^n:
       a. P ← 0, V ← 0   (en Cintas 3 y 4).
       b. Para i = 1 hasta n:
            Si m_i == 1 entonces P ← P + w_i ; V ← V + v_i.
       c. Si P ≤ W y V ≥ K entonces ACEPTAR.
       d. Si m == 1^n entonces salir del ciclo; si no, sumar 1 binario a m.
  4. RECHAZAR.
```

#### Alternativa por Programación Dinámica (tiempo pseudopolinomial $O(nW)$)

```text
Algoritmo Mochila_DP(objetos, W, K):
  1. Crear arreglo DP[0..W] inicializado en 0.
  2. Para cada objeto (w_i, v_i):
       Para c = W bajando hasta w_i:
         DP[c] ← max(DP[c], DP[c - w_i] + v_i).
  3. Si DP[W] ≥ K entonces ACEPTAR; en caso contrario RECHAZAR.
```

### 1.4 Justificación de decidibilidad y distinción *decidible vs. eficiente*

- **¿Es decidible? SÍ.** Para toda entrada válida $\langle I \rangle$ con $n$ objetos, el número total de subconjuntos $S \subseteq \{1, \dots, n\}$ es finito e igual a $2^n$. Cada iteración realiza a lo sumo $n$ sumas binarias y dos comparaciones binarias, cada una en tiempo polinomial en $|x|$. Por lo tanto, $M_{\text{mochila}}$ **siempre se detiene** en tiempo acotado por $O(2^n \cdot \text{poly}(|x|))$ y devuelve la respuesta exacta. Luego $\text{MOCHILA}$ es **decidible** (recursivo).
- **Decidible NO implica eficiente (Sipser, 2012, cap. 7):**
  - **Pertenencia a NP:** Una MT no determinista adivina el certificado $S \subseteq \{1, \dots, n\}$ en $O(n)$ pasos y verifica en tiempo polinomial $O(|x|)$ que $\sum_{i\in S} w_i \le W$ y $\sum_{i\in S} v_i \ge K$.
  - **NP-completitud:** $\text{SUBSET-SUM}$ se reduce en tiempo polinomial a $\text{MOCHILA}$ asignando $v_i = w_i$ y $K = W$ (Karp, 1972; Sipser, 2012, §7.5). Por tanto, $\text{MOCHILA}$ es **NP-completo**: aunque es **100 % decidible**, no se conoce ningún algoritmo que lo resuelva en tiempo polinomial respecto a la longitud binaria $|x|$ de la entrada (y existiría uno si y sólo si $\text{P} = \text{NP}$).
  - **Cuidado con la trampa del algoritmo $O(nW)$:** Aunque la programación dinámica toma tiempo $O(nW)$, el valor numérico $W$ es **exponencial** en el número de bits necesarios para escribirlo ($W \approx 2^{\log_2 W}$). Por ello $O(nW)$ es **pseudopolinomial**, no polinomial en $|x|$.

---

## 2. Problema de los jarrones (*Water Jugs Problem*)

### 2.1 Formulación como problema de decisión (lenguaje y codificación)

- **Instancia:** Una terna de enteros no negativos $I = (C_1, C_2, T)$, donde $C_1, C_2 \in \mathbb{Z}^+$ son las capacidades (en litros) de dos jarrones sin marcas intermedias y $T \in \mathbb{N}$ es la cantidad objetivo de agua a medir.
- **Operaciones permitidas** desde un estado $(x, y) \in \{0, \dots, C_1\} \times \{0, \dots, C_2\}$:
  - `L1`: llenar jarra 1 $\to (C_1, y)$
  - `L2`: llenar jarra 2 $\to (x, C_2)$
  - `V1`: vaciar jarra 1 $\to (0, y)$
  - `V2`: vaciar jarra 2 $\to (x, 0)$
  - `T12`: trasvasar de jarra 1 a jarra 2 $\to (x - \delta, y + \delta)$ con $\delta = \min(x, C_2 - y)$
  - `T21`: trasvasar de jarra 2 a jarra 1 $\to (x + \delta', y - \delta')$ con $\delta' = \min(y, C_1 - x)$
- **Codificación como cadena:** $\langle C_1, C_2, T \rangle = \text{bin}(C_1)\text{\#}\text{bin}(C_2)\text{\#}\text{bin}(T)$ sobre $\{0, 1, \text{\#}\}$.
- **Lenguaje formal:**
  $$\text{JARRONES} = \big\{ \langle C_1, C_2, T \rangle \;\big|\; \text{existe una secuencia finita de operaciones desde } (0,0) \text{ que alcanza } (x,y) \text{ con } x = T \lor y = T \big\}.$$

**Ejemplos verificados:**
- $\langle 4, 3, 2 \rangle \in \text{JARRONES}$: desde $(0,0)$ se alcanza $(4, 2)$ en **4 operaciones** (`L2`, `T21`, `L2`, `T21`).
- $\langle 4, 2, 3 \rangle \notin \text{JARRONES}$: toda operación conserva múltiplos de $\gcd(4, 2) = 2$, por lo que nunca se puede obtener $3$ litros.

### 2.2 Modelado con Grafo Dirigido de Estados y Autómata Finito Determinista (AFD)

**Conceptos elegidos:** **Grafo dirigido finito $G = (V, E)$** y, fijada una instancia concreta $(C_1, C_2, T)$, un **Autómata Finito Determinista (AFD)** $A_{(C_1, C_2, T)} = (Q, \Sigma_{\text{op}}, \delta, q_0, F)$:

- $Q = \{0, 1, \dots, C_1\} \times \{0, 1, \dots, C_2\}$ (conjunto finito de $(C_1 + 1)(C_2 + 1)$ estados).
- $\Sigma_{\text{op}} = \{\texttt{L1}, \texttt{L2}, \texttt{V1}, \texttt{V2}, \texttt{T12}, \texttt{T21}\}$.
- $q_0 = (0, 0)$.
- $F = \{(x, y) \in Q \mid x = T \lor y = T\}$.
- $\delta((x, y), \text{op})$ aplica la operación determinista correspondiente.

**Justificación:** El sistema es completamente **sin memoria histórica** (propiedad de Markov): las acciones posibles y el estado resultante dependen únicamente del par actual $(x, y)$, que pertenece a un espacio finito de estados. Así, una cadena de acciones $w \in \Sigma_{\text{op}}^*$ es aceptada por el AFD $A_{(C_1, C_2, T)}$ **si y sólo si** dicha secuencia de acciones resuelve el problema, y la instancia pertenece a $\text{JARRONES}$ si y sólo si $L(A_{(C_1, C_2, T)}) \ne \emptyset$ (problema de no vacuidad de un AFD / alcanzabilidad en grafos).

### 2.3 Representación visual del modelo (instancia clásica 4 L y 3 L, meta 2 L)

Para $(C_1 = 4, C_2 = 3, T = 2)$, de los $(4+1)(3+1) = 20$ pares posibles solo **14 estados son alcanzables** desde $(0,0)$ (nunca se puede tener ambas jarras parcialmente llenas al mismo tiempo: siempre alguna está llena o vacía). El diagrama vectorial generado directamente desde [`src/practica10_modelos.py`](../../src/practica10_modelos.py) muestra el grafo completo y la **ruta óptima BFS de 4 pasos**:

$$(0,0) \xrightarrow{\texttt{L2}} (0,3) \xrightarrow{\texttt{T21}} (3,0) \xrightarrow{\texttt{L2}} (3,3) \xrightarrow{\texttt{T21}} (4,2) \in F.$$

![Grafo de estados alcanzables — Problema de los jarrones (4 L, 3 L; meta T = 2 L)](../../evidencias/practica10/01_grafo_jarrones_4_3_meta2.svg)

#### Representación y simulación del AFD de los jarrones en AUTECH

El mismo modelo de 14 estados alcanzables y 50 transiciones no triviales se exportó al formato estándar JFLAP ([`automatas/practica10/ej2_afd_jarrones_4_3.jff`](../../automatas/practica10/ej2_afd_jarrones_4_3.jff)) codificando cada operación elemental con un símbolo de un carácter (`1` = `L1`, `2` = `L2`, `v` = `V1`, `w` = `V2`, `p` = `T12`, `q` = `T21`) y se importó directamente en el módulo de **Autómatas Finitos de AUTECH**:

![AFD de los jarrones (4 L, 3 L; meta 2 L) cargado en AUTECH — 14 estados y 50 transiciones](../../evidencias/practica10/autech_ej2_afd_jarrones.png)

Al ejecutar la herramienta **Probar cadenas** de AUTECH, el AFD acepta exactamente las secuencias de operaciones que alcanzan algún estado con 2 litros —como la ruta óptima `2q2q` (`(0,0) → (0,3) → (3,0) → (3,3) → (4,2)`), su extensión `2q2qv` (`(0,2)`) y la ruta alternativa de 6 pasos `1pwp1p` (`(0,0) → (4,0) → (1,3) → (1,0) → (0,1) → (4,1) → (2,3)`)— y rechaza secuencias incompletas como `1`, `2q` y `1p`:

![Pruebas por lote del AFD de jarrones en AUTECH (3 aceptadas y 3 rechazadas)](../../evidencias/practica10/autech_ej2_afd_jarrones_pruebas.png)

#### Pseudocódigo de decisión (BFS en grafo vs. criterio algebraico de Bézout)

```text
Algoritmo Jarrones_BFS(C1, C2, T):
  1. Si T > max(C1, C2) entonces RECHAZAR.
  2. Visitados ← {(0, 0)} ; Cola ← [(0, 0)].
  3. Mientras Cola no esté vacía:
       u ← extraer_frente(Cola)
       Si u.x == T o u.y == T entonces ACEPTAR.
       Para cada v en vecinos_6_operaciones(u, C1, C2):
         Si v ∉ Visitados entonces:
           Visitados ← Visitados ∪ {v}
           encolar(Cola, v)
  4. RECHAZAR.
```

```text
Algoritmo Jarrones_Bezout(C1, C2, T):
  1. Si T == 0 entonces ACEPTAR.
  2. Si T > max(C1, C2) entonces RECHAZAR.
  3. g ← Euclides_GCD(C1, C2).
  4. Si T mod g == 0 entonces ACEPTAR; en caso contrario RECHAZAR.
```

### 2.4 Justificación de decidibilidad y contraste *decidible vs. eficiente*

- **¿Es decidible? SÍ.** El grafo de estados tiene a lo sumo $|V| = (C_1 + 1)(C_2 + 1)$ vértices y $|E| \le 6|V|$ aristas. Como `Jarrones_BFS` marca cada estado en `Visitados` a lo sumo una vez, el ciclo `Mientras` ejecuta a lo sumo $(C_1 + 1)(C_2 + 1)$ iteraciones y **siempre se detiene**. Por consiguiente, $\text{JARRONES}$ es **decidible**.
- **Decidible vs. eficiente (contraste con la Mochila):**
  - El algoritmo `Jarrones_BFS` toma tiempo $O(C_1 C_2)$, que al igual que la DP de la mochila es **pseudopolinomial** en el tamaño binario de la entrada $|x| = O(\log C_1 + \log C_2 + \log T)$ (p. ej., para $C_1, C_2 \approx 10^9$ el grafo tendría $10^{18}$ nodos y sería intratable).
  - Sin embargo, aprovechando la estructura de **subgrupo aditivo generado en $\mathbb{Z}$** (identidad de Bézout), una cantidad $T \le \max(C_1, C_2)$ es alcanzable **si y sólo si** $\gcd(C_1, C_2) \mid T$ (propiedad verificada exhaustivamente en `test_jarrones_bfs_y_bezout_coinciden` para todo $1 \le C_1, C_2 \le 8$). Usando el algoritmo de Euclides, `Jarrones_Bezout` decide el problema en tiempo **$O(\log(\max(C_1, C_2)))$**, es decir, **estrictamente polinomial en $|x|$** ($\text{JARRONES} \in \text{P}$).

| Problema | Modelo principal | ¿Decidible? | Complejidad naive / grafo | Mejor clase conocida |
| :--- | :--- | :---: | :--- | :--- |
| **Mochila 0/1 (decisión)** | Máquina de Turing | **Sí** | $O(2^n \cdot \text{poly})$ / DP $O(nW)$ (pseudopolinomial) | **NP-completo** (sin algoritmo polinomial conocido) |
| **Jarrones** | Grafo de estados / AFD + Grupo $(\mathbb{Z}, +)$ | **Sí** | BFS $O(C_1 C_2)$ (pseudopolinomial) | **P** — $O(\log \max(C_1, C_2))$ vía Euclides/Bézout |
