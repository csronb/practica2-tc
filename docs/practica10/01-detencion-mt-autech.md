# Práctica 10 · Ejercicio 1: Detención de Máquinas de Turing en Problemas Decidibles (AUTECH)

**Teoría de la Computación · ESCOM — IPN**

---

## Selección de problemas decidibles

Para este ejercicio se seleccionaron **dos problemas decidibles definidos por propiedades matemáticas claras** provenientes de la **7.ª Lista de Problemas y Ejercicios** del curso (verificados también en [Práctica 8](../practica8/01-maquinas-turing-jflap.md) y en [`src/practica10_modelos.py`](../../src/practica10_modelos.py)):

1. **Problema 1 (Lista 7, Ej. 393 — Equilibrio de cardinalidades):**
   $$L_1 = \{ w \in \{0, 1\}^* \mid n_0(w) = n_1(w) \}$$
   Determina si una cadena binaria tiene exactamente la misma cantidad de símbolos `0` y `1` (propiedad aritmética sobre frecuencias de símbolos; lenguaje libre de contexto determinista y decidible).
2. **Problema 2 (Lista 7, Ej. 395 — Bloques ordenados de igual longitud):**
   $$L_2 = \{ a^n b^n c^n \mid n \ge 0 \}$$
   Determina si una cadena sobre $\{a, b, c\}$ consta de tres bloques consecutivos del mismo tamaño $n$ (lenguaje **no libre de contexto**, sensible al contexto y decidible).

> **Nota sobre la 6.ª Lista (ejercicios de transición hacia la Unidad III):** En la 6.ª Lista del curso, los ejercicios de cierre sobre sucesión de Fibonacci (Ej. 388) y sucesión de primos (Ej. 389) anticipan el modelo de Máquinas de Turing mediante diseños de **4 cintas** en notación unaria. Dado que el simulador de **AUTECH** (`Herramientas → Máquina de Turing`) opera sobre **una sola cinta**, los ejercicios 393 y 395 de la Lista 7 permiten construir, ejecutar paso a paso y visualizar el grafo completo en AUTECH con pocos estados y sin pérdida de rigor formal.

En todas las definiciones formales se usa la tupla estándar $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ con el símbolo blanco $B \in \Gamma \setminus \Sigma$ (Hopcroft et al., 2007, §8.2; Sipser, 2012, §3.1) y movimientos exclusivamente en $\{L, R\}$. Todas las máquinas y variantes fueron verificadas automáticamente en [`tests/test_practica10.py`](../../tests/test_practica10.py).

---

## Problema 1: Igual cantidad de `0`s y `1`s ($L_1 = \{w \in \{0, 1\}^* \mid n_0(w) = n_1(w)\}$)

### 1.1 Definición formal (tupla) y tabla de transiciones

$$M_1 = (Q_1, \Sigma_1, \Gamma_1, \delta_1, q_0, B, F_1)$$

- **$Q_1$** $= \{q_0, q_1, q_2, q_3, q_f\}$
- **$\Sigma_1$** $= \{0, 1\}$
- **$\Gamma_1$** $= \{0, 1, X, B\}$ (con $B \in \Gamma_1$ y $B \notin \Sigma_1$)
- **Estado inicial:** $q_0$
- **Símbolo blanco:** $B$ *(en el editor de texto de AUTECH se captura mediante `_`, conforme a la indicación de la aplicación: «Usa `"_"` para el símbolo blanco»)*
- **Conjunto de estados de aceptación:** $F_1 = \{q_f\}$

#### Tabla de transiciones $\delta_1$ (reconstruible sin la aplicación)

| Estado | `0` | `1` | `X` | `B` |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | `(q1, X, R)` | `(q2, X, R)` | `(q0, X, R)` | `(qf, B, R)` |
| `q1` | `(q1, 0, R)` | `(q3, X, L)` | `(q1, X, R)` | — *(rechaza)* |
| `q2` | `(q3, X, L)` | `(q2, 1, R)` | `(q2, X, R)` | — *(rechaza)* |
| `q3` | `(q3, 0, L)` | `(q3, 1, L)` | `(q3, X, L)` | `(q0, B, R)` |
| `*` `qf` | — *(acepta)* | — *(acepta)* | — *(acepta)* | — *(acepta)* |

*(En formato de quintuplas `estado_origen, lee -> estado_destino, escribe, mov`:)*
1. `(q0, 0) -> (q1, X, R)`
2. `(q0, 1) -> (q2, X, R)`
3. `(q0, X) -> (q0, X, R)`
4. `(q0, B) -> (qf, B, R)`
5. `(q1, 0) -> (q1, 0, R)`
6. `(q1, 1) -> (q3, X, L)`
7. `(q1, X) -> (q1, X, R)`
8. `(q2, 0) -> (q3, X, L)`
9. `(q2, 1) -> (q2, 1, R)`
10. `(q2, X) -> (q2, X, R)`
11. `(q3, 0) -> (q3, 0, L)`
12. `(q3, 1) -> (q3, 1, L)`
13. `(q3, X) -> (q3, X, L)`
14. `(q3, B) -> (q0, B, R)`

### 1.2 Identificación de estados, transiciones y comportamiento de aceptación/rechazo

- **`q0` (selector de pasada / verificación final):** Recorre la cinta de izquierda a derecha saltando símbolos ya emparejados (`X`). Si encuentra un `0`, lo marca con `X` y pasa a `q1` para buscar su pareja `1`. Si encuentra un `1`, lo marca con `X` y pasa a `q2` para buscar su pareja `0`. Si llega al blanco derecho `B` sin haber hallado símbolos sin marcar, significa que todos los `0`s y `1`s fueron emparejados uno a uno (o bien $w = \lambda$), por lo que transita a `qf` y **acepta**.
- **`q1` (búsqueda de un `1` complementario):** Avanza hacia la derecha ignorando `0` y `X`. Al hallar el primer `1`, lo marca con `X` y pasa a `q3` moviéndose a la izquierda. Si alcanza `B` sin hallar un `1`, no existe transición definida y **se detiene rechazando** (sobró al menos un `0`).
- **`q2` (búsqueda de un `0` complementario):** Simétrico a `q1`: avanza a la derecha saltando `1` y `X`. Al hallar un `0`, lo marca con `X` y regresa en `q3`. Si alcanza `B`, **se detiene rechazando** (sobró al menos un `1`).
- **`q3` (rebobinado):** Retrocede hacia la izquierda sobre `0`, `1` y `X` hasta tocar el blanco izquierdo `B`; entonces da un paso a la derecha y devuelve el control a `q0` para iniciar una nueva pasada.
- **`qf` (aceptación):** Estado de parada aceptador sin transiciones salientes.
- **Equivalencia con el rechazo explícito de Sipser (§3.1):** Cualquier celda marcada como `—` en los estados no finales (`(q1, B)` y `(q2, B)`) equivale formalmente a una transición hacia un estado explícito de parada $q_{\text{rej}} \notin F_1$ sin transiciones salientes.

### 1.3 Simulaciones verificadas (6 aceptadas y 6 rechazadas, incluidos casos límite)

| # | Entrada $w$ | Caso | Veredicto | Pasos | Estado final | Cinta final |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| 1 | `λ` *(vacía)* | Caso límite ($n=0$, $0=0$) | **ACEPTADA** | 1 | `qf` | `B` |
| 2 | `01` | Mínima no vacía ($0$ primero) | **ACEPTADA** | 7 | `qf` | `XX` |
| 3 | `10` | Mínima no vacía ($1$ primero) | **ACEPTADA** | 7 | `qf` | `XX` |
| 4 | `0110` | Simétrica ($n_0 = n_1 = 2$) | **ACEPTADA** | 17 | `qf` | `XXXX` |
| 5 | `110010` | Mezclada ($n_0 = n_1 = 3$) | **ACEPTADA** | 33 | `qf` | `XXXXXX` |
| 6 | `001101` | Bloques + alternancia ($n_0 = n_1 = 3$) | **ACEPTADA** | 33 | `qf` | `XXXXXX` |
| 7 | `0` | Caso límite ($n=1$, sobra un `0`) | **RECHAZADA** | 1 | `q1` | `X` |
| 8 | `1` | Caso límite ($n=1$, sobra un `1`) | **RECHAZADA** | 1 | `q2` | `X` |
| 9 | `011` | Desbalance de un `1` extra | **RECHAZADA** | 7 | `q2` | `XXX` |
| 10 | `001` | Desbalance de un `0` extra | **RECHAZADA** | 9 | `q1` | `XXX` |
| 11 | `10101` | Longitud impar (imposible equilibrar) | **RECHAZADA** | 17 | `q2` | `XXXXX` |
| 12 | `0001` | Varios `0`s sin pareja | **RECHAZADA** | 12 | `q1` | `XX0X` |

#### Capturas reales de AUTECH — Problema 1 ($M_1$)

En modo horizontal de AUTECH (`Herramientas → Máquina de Turing`), la pantalla de simulación muestra de forma sincronizada la **cinta paso a paso (Simulación)** a la izquierda y el **diagrama de estados (Grafo)** a la derecha, además de la vista completa de lienzo (**Grafo**):

![Grafo completo de M1 en AUTECH (5 estados, 14 transiciones)](../../evidencias/practica10/autech_m1_grafo.png)

- **Corrida aceptada (`0110`):** AUTECH alcanza el estado final `qf` tras las 17 transiciones (19 cuadros incluyendo configuración inicial y veredicto), deja `XXXX` en la cinta y reporta `✅ ¡Cadena aceptada! — Cadena ACEPTADA en estado qf`, resaltando `qf` en el grafo:

![Simulación y Grafo en AUTECH — M1 acepta 0110](../../evidencias/practica10/autech_m1_aceptada_simulacion.png)

- **Corrida rechazada (`001`):** Tras marcar una pareja `(0, 1)` y el segundo `0` restante (`XXX`), `q1` alcanza el blanco derecho `_` en la celda 4 sin transición definida; AUTECH se detiene en el cuadro `11/11` y muestra `❌ Cadena rechazada — Sin transición para (q1, _) — RECHAZADA`, resaltando `q1` en el grafo:

![Simulación y Grafo en AUTECH — M1 rechaza 001](../../evidencias/practica10/autech_m1_rechazada_simulacion.png)

### 1.4 Demostración formal de detención y decidibilidad de $L_1$

**Teorema 1.** *Para toda cadena de entrada $w \in \{0, 1\}^*$ de longitud $n = |w|$, la máquina $M_1$ se detiene en un número finito de pasos acotado por $O(n^2)$ y acepta $w$ si y sólo si $n_0(w) = n_1(w)$. Por lo tanto, $L_1$ es **decidible**.*

**Demostración:**
1. **Invariante de longitud de la porción no blanca:** Ninguna transición de $M_1$ escribe un símbolo no blanco sobre una celda con blanco `B`. En consecuencia, la región no blanca de la cinta permanece confinada permanentemente a las $n$ celdas iniciales $\{0, 1, \dots, n-1\}$.
2. **Función variante (progreso estricto por pasada):** Definamos el potencial $U(t) \in \mathbb{N}$ como el número de símbolos aún no marcados (`0` o `1`) presentes en la cinta al inicio de cada visita a `q0` en la celda $0$. Inicialmente $U = n$.
   - Si $U = 0$ (solo hay `X`s, o la cadena es vacía): `q0` avanza estrictamente a la derecha $n$ veces sobre `X` y al leer `B` en la celda $n$ transita a `qf` y **se detiene aceptando** en $n + 1$ pasos.
   - Si $U \ge 1$: `q0` avanza estrictamente a la derecha a lo sumo $n$ celdas hasta el primer símbolo sin marcar $s \in \{0, 1\}$ y lo reemplaza por `X`, pasando a `q1` (si $s=0$) o `q2` (si $s=1$).
   - En `q1` o `q2`, la cabeza se mueve **únicamente hacia la derecha** dentro de $\{0, \dots, n\}$. Por tanto, en a lo sumo $n$ pasos ocurre una de dos cosas:
     - Alcanza `B` en la celda $n$, donde no hay transición definida y **se detiene rechazando**.
     - Encuentra un símbolo complementario $\bar{s}$, lo reemplaza por `X` (disminuyendo $U$ en **2 unidades exactas**: $U' = U - 2$) y pasa a `q3`.
   - En `q3`, la cabeza se mueve **únicamente hacia la izquierda** dentro de $\{-1, 0, \dots, n-1\}$. En a lo sumo $n + 1$ pasos alcanza el blanco izquierdo `B` en la celda $-1$ y regresa a `q0` en la celda $0$.
3. **Cota explícita de pasadas y pasos:** Como cada pasada completa reduce $U$ en $2$ y $U \ge 0$, el número de pasadas completas es **a lo sumo $\lfloor n/2 \rfloor$**, más a lo sumo **1 pasada final** (de aceptación en `q0` o de rechazo en `q1`/`q2`). Cada pasada ejecuta a lo sumo $2n + 2$ transiciones, por lo que $M_1$ siempre se detiene en a lo sumo:
   $$T_1(n) \le \left(\left\lfloor \frac{n}{2} \right\rfloor + 1\right)(2n + 2) + 1 = O(n^2) \text{ pasos.}$$
4. **Correctitud:** En cada pasada exitosa se marca exactamente un `0` y un `1`, conservando la diferencia $n_0 - n_1$. Por ello, todos los símbolos quedan marcados si y sólo si $n_0(w) = n_1(w)$, caso en el que $M_1$ acepta; en caso contrario, en alguna pasada queda un símbolo sin pareja y $M_1$ rechaza. Al existir un decisor $M_1$ que siempre se detiene, $L_1$ es **decidible** (recursivo). $\blacksquare$

### 1.5 Variante reconocedora no decididora ($M_1^{\text{loop}}$)

Construimos $M_1^{\text{loop}} = (Q_1 \cup \{q_{\text{inf}}\}, \Sigma_1, \Gamma_1, \delta_1^{\text{loop}}, q_0, B, \{q_f\})$ conservando las 14 transiciones de $M_1$ y añadiendo **tres transiciones**:

| Origen | Lee | Destino | Escribe | Mov. | Efecto |
| :--- | :---: | :--- | :---: | :---: | :--- |
| `q1` | `B` (`_`) | `q_inf` | `B` (`_`) | `L` | En lugar de rechazar cuando falta un `1`, retrocede una celda a la izquierda. |
| `q_inf` | `X` | `q1` | `X` | `R` | Si la última celda antes de `B` era `X` (p. ej. `0`, `001`), vuelve a `q1` sobre `B`. |
| `q_inf` | `0` | `q1` | `0` | `R` | Si la última celda antes de `B` era `0` (p. ej. `00`, `0110010`), vuelve a `q1` sobre `B`. |

- **Mismo lenguaje reconocido ($L(M_1^{\text{loop}}) = L_1$):** Para toda cadena $w \in L_1$, cada `0` tiene un `1` correspondiente en la cinta, de modo que `q1` siempre encuentra un `1` antes de llegar al blanco derecho `B`. En consecuencia, las tres transiciones nuevas **nunca se disparan** cuando $w \in L_1$, y $M_1^{\text{loop}}$ acepta exactamente las mismas cadenas que $M_1$.
- **No detención con cadenas fuera de $L_1$ (toda cadena con $n_0(w) > n_1(w)$, p. ej. `0`, `00`, `001`):**
  Para `w = 0`:
  ```text
  q0 0  ⊢  X q1 B  ⊢  q_inf X B  ⊢  X q1 B  ⊢  q_inf X B  ⊢  ...  (bucle infinito)
  ```
  Como `q1` solo puede llegar al blanco derecho tras haber escrito `X` y saltado `0`s y `X`s, la celda inmediatamente a la izquierda de `B` contiene necesariamente `X` o `0`. Así, la cabeza oscila indefinidamente entre las celdas $n-1$ y $n$ en un ciclo de periodo 2 sin detenerse jamás (y sin expandir la cinta). Con cadenas donde $n_1(w) > n_0(w)$ (como `1`), todavía se detiene rechazando en `q2`.
- **Qué muestra AUTECH al simular `w = 0` en $M_1^{\text{loop}}$:** Al ejecutar `0` en AUTECH, el simulador avanza oscilando entre `(q1, _)` en la celda `1` y `(q_inf, X)` en la celda `0` hasta agotar su cota interna de ejecución (`502/502` cuadros = inicio + 500 transiciones + aviso final). AUTECH detiene la reproducción en color ámbar mostrando el encabezado **`⏱️ Simulación no concluyente`** y el mensaje exacto **`Se alcanzó el límite de 500 pasos sin observar una parada.`**. Este aviso refleja fielmente la teoría: un simulador acotado **no puede concluir `RECHAZADA`** solo por exceder un límite de pasos (pues en general el problema de la detención es indecidible), por lo que reporta un resultado no concluyente:

![Simulación y Grafo en AUTECH — M1_loop con entrada 0 alcanza el límite de 500 pasos (Simulación no concluyente)](../../evidencias/practica10/autech_m1_loop_simulacion.png)

---

## Problema 2: Lenguaje sensible al contexto $L_2 = \{a^n b^n c^n \mid n \ge 0\}$

### 2.1 Definición formal (tupla) y tabla de transiciones

$$M_2 = (Q_2, \Sigma_2, \Gamma_2, \delta_2, q_0, B, F_2)$$

- **$Q_2$** $= \{q_0, q_1, q_2, q_3, q_4, q_5, q_f\}$
- **$\Sigma_2$** $= \{a, b, c\}$
- **$\Gamma_2$** $= \{a, b, c, X, Y, Z, B\}$ (con $B \in \Gamma_2$ y $B \notin \Sigma_2$)
- **Estado inicial:** $q_0$
- **Símbolo blanco:** $B$
- **Conjunto de estados de aceptación:** $F_2 = \{q_f\}$

#### Tabla de transiciones $\delta_2$ (reconstruible sin la aplicación)

| Estado | `a` | `b` | `c` | `X` | `Y` | `Z` | `B` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| → `q0` | `(q1, X, R)` | — | — | — | `(q4, Y, R)` | — | `(qf, B, R)` |
| `q1` | `(q1, a, R)` | `(q2, Y, R)` | — | — | `(q1, Y, R)` | — | — |
| `q2` | — | `(q2, b, R)` | `(q3, Z, L)` | — | — | `(q2, Z, R)` | — |
| `q3` | `(q3, a, L)` | `(q3, b, L)` | — | `(q0, X, R)` | `(q3, Y, L)` | `(q3, Z, L)` | — |
| `q4` | — | — | — | — | `(q4, Y, R)` | `(q5, Z, R)` | — |
| `q5` | — | — | — | — | — | `(q5, Z, R)` | `(qf, B, R)` |
| `*` `qf` | — | — | — | — | — | — | — |

### 2.2 Identificación de estados, transiciones y comportamiento de aceptación/rechazo

- **`q0` (inicio de terna):** Si lee `B` (caso $n=0$, cadena vacía $\lambda$), acepta de inmediato en `qf`. Si lee una `a`, la marca como `X` y pasa a `q1`. Si todas las `a` ya fueron marcadas, ve la primera `Y` y salta a `q4` para comprobar que no queden símbolos sobrantes. Ante cualquier otro símbolo (`b`, `c`, `Z`), **se detiene rechazando**.
- **`q1` (búsqueda de `b`):** Salta las `a` restantes y las `Y` ya marcadas. Al leer la primera `b`, la marca con `Y` y pasa a `q2`. Si lee `c` o `B` antes de hallar una `b`, rechaza.
- **`q2` (búsqueda de `c`):** Salta las `b` restantes y las `Z` ya marcadas. Al leer la primera `c`, la marca con `Z` y pasa a `q3` moviéndose hacia la izquierda. Si lee `a` o `B`, rechaza.
- **`q3` (rebobinado a la última `X`):** Retrocede hacia la izquierda sobre `Z`, `b`, `Y` y `a` hasta encontrar la `X` recién escrita; entonces da un paso a la derecha y regresa a `q0` posicionado sobre la siguiente `a` (o sobre la primera `Y`).
- **`q4` y `q5` (verificación de cierre):** `q4` consume todas las `Y` marcadas y exige pasar a `Z` en `q5`; `q5` consume todas las `Z` y solo acepta en `qf` si inmediatamente después aparece `B` (evitando aceptar cadenas con sufijos extra como `abcabc` o `aabbccc`).
- **`qf` (aceptación):** Estado final de parada.

### 2.3 Simulaciones verificadas (5 aceptadas y 6 rechazadas, incluidos casos límite)

| # | Entrada $w$ | Caso | Veredicto | Pasos | Estado final | Cinta final |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| 1 | `λ` *(vacía)* | Caso límite ($n=0$) | **ACEPTADA** | 1 | `qf` | `B` |
| 2 | `abc` | Caso base ($n=1$) | **ACEPTADA** | 8 | `qf` | `XYZ` |
| 3 | `aabbcc` | $n=2$ | **ACEPTADA** | 23 | `qf` | `XXYYZZ` |
| 4 | `aaabbbccc` | $n=3$ | **ACEPTADA** | 46 | `qf` | `XXXYYYZZZ` |
| 5 | `aaaabbbbcccc` | $n=4$ | **ACEPTADA** | 77 | `qf` | `XXXXYYYYZZZZ` |
| 6 | `a` | Caso límite (sin `b` ni `c`) | **RECHAZADA** | 1 | `q1` | `X` |
| 7 | `ab` | Falta bloque `c` | **RECHAZADA** | 2 | `q2` | `XY` |
| 8 | `aabbc` | Falta una `c` ($n_a=n_b=2, n_c=1$) | **RECHAZADA** | 13 | `q2` | `XXYYZ` |
| 9 | `abbcc` | Faltan `a`s (sobran `b` y `c`) | **RECHAZADA** | 8 | `q4` | `XYbZc` |
| 10 | `abcabc` | Sufijo repetido tras `Z` | **RECHAZADA** | 7 | `q5` | `XYZabc` |
| 11 | `acb` | Orden inválido de bloques | **RECHAZADA** | 1 | `q1` | `Xcb` |

#### Capturas reales de AUTECH — Problema 2 ($M_2$)

![Grafo completo de M2 en AUTECH (7 estados, 18 transiciones)](../../evidencias/practica10/autech_m2_grafo.png)

- **Corrida aceptada (`aabbcc`):** AUTECH ejecuta las 23 transiciones (`25/25` cuadros), marca la cinta como `XXYYZZ` y se detiene en `qf` mostrando `✅ ¡Cadena aceptada! — Cadena ACEPTADA en estado qf`:

![Simulación y Grafo en AUTECH — M2 acepta aabbcc](../../evidencias/practica10/autech_m2_aceptada_simulacion.png)

- **Corrida rechazada (`aabbc`):** Tras marcar la primera terna y la segunda pareja `a`/`b` (`XXYYZ`), `q2` busca la segunda `c` y alcanza el blanco `_` en la celda 5; AUTECH se detiene en el cuadro `15/15` con `❌ Cadena rechazada — Sin transición para (q2, _) — RECHAZADA`:

![Simulación y Grafo en AUTECH — M2 rechaza aabbc](../../evidencias/practica10/autech_m2_rechazada_simulacion.png)

### 2.4 Demostración formal de detención y decidibilidad de $L_2$

**Teorema 2.** *Para toda cadena $w \in \{a, b, c\}^*$ de longitud $n = |w|$, la máquina $M_2$ se detiene en $O(n^2)$ pasos y acepta $w$ si y sólo si $w = a^k b^k c^k$ para algún $k \ge 0$. Por lo tanto, $L_2$ es **decidible**.*

**Demostración:**
1. **Confinamiento de cinta:** Ninguna transición de $M_2$ escribe sobre celdas con `B`, de modo que todos los símbolos no blancos permanecen en las posiciones $\{0, 1, \dots, n-1\}$.
2. **Progreso estricto por pasada:** Sea $U$ la cantidad de símbolos originales (`a`, `b`, `c`) sin marcar en la cinta al entrar en `q0`.
   - En cada pasada iniciada en `q0` con `a`: `q0` sustituye `a` por `X` y mueve a la derecha; `q1` se mueve **solo a la derecha** (a lo sumo $n$ pasos) hasta rechazar o sustituir `b` por `Y`; `q2` se mueve **solo a la derecha** (a lo sumo $n$ pasos) hasta rechazar o sustituir `c` por `Z`; finalmente `q3` se mueve **solo a la izquierda** (a lo sumo $n$ pasos) hasta hallar la `X` recién escrita (que existe necesariamente a la izquierda de la cabeza) y volver a `q0`.
   - Así, cada iteración completa ejecuta a lo sumo $2n$ pasos y **marca exactamente 3 símbolos distintos** (`a→X`, `b→Y`, `c→Z`), reduciendo $U$ en $3$ unidades: $U' = U - 3$.
3. **Fase de verificación final (`q4`, `q5`):** Cuando `q0` deja de ver `a` y entra en `q4` (sobre `Y`), tanto `q4` como `q5` se desplazan **exclusivamente hacia la derecha**, deteniéndose (aceptando o rechazando) en a lo sumo $n + 1$ pasos.
4. **Cota total y decidibilidad:** Como $U$ decrece de 3 en 3 desde $n$, existen a lo sumo $\lfloor n/3 \rfloor$ pasadas de emparejamiento más una única pasada final de verificación, acotando el tiempo total por:
   $$T_2(n) \le \left\lfloor \frac{n}{3} \right\rfloor \cdot (2n) + (n + 1) = O(n^2) \text{ pasos.}$$
   Al garantizarse la terminación sobre toda cadena $w \in \{a, b, c\}^*$ y verificar exactamente la igualdad y el orden de los tres bloques, $M_2$ es un decisor de $L_2$, luego $L_2$ es **decidible**. $\blacksquare$

### 2.5 Variante reconocedora no decididora ($M_2^{\text{loop}}$)

Construimos $M_2^{\text{loop}} = (Q_2 \cup \{q_{\text{inf}}\}, \Sigma_2, \Gamma_2, \delta_2^{\text{loop}}, q_0, B, \{q_f\})$ añadiendo a $M_2$ **cuatro transiciones**:

| Origen | Lee | Destino | Escribe | Mov. | Efecto |
| :--- | :---: | :--- | :---: | :---: | :--- |
| `q2` | `B` | `q_inf` | `B` | `L` | Si no halla una `c` antes del blanco derecho `B`, retrocede una celda. |
| `q_inf` | `Y` | `q2` | `Y` | `R` | Regresa a `q2` sobre `B` (caso `ab`, última celda marcada `Y`). |
| `q_inf` | `b` | `q2` | `b` | `R` | Regresa a `q2` sobre `B` (caso `abb`, última celda `b`). |
| `q_inf` | `Z` | `q2` | `Z` | `R` | Regresa a `q2` sobre `B` (caso `aabbc`, última celda `Z`). |

- **Mismo lenguaje reconocido ($L(M_2^{\text{loop}}) = L_2$):** En cualquier cadena $w = a^k b^k c^k \in L_2$, siempre existe una `c` sin marcar cuando la máquina entra en `q2`; por lo tanto, `q2` nunca lee `B` y las transiciones a `q_inf` nunca se ejecutan para $w \in L_2$.
- **No detención con cadenas fuera de $L_2$ (por ejemplo `w = ab` o `w = aabbc`):**
  Para `w = ab`:
  ```text
  q0 ab  ⊢  X q1 b  ⊢  XY q2 B  ⊢  X q_inf Y B  ⊢  XY q2 B  ⊢  X q_inf Y B  ⊢  ...  (bucle infinito)
  ```
  Como `q2` solo se alcanza tras escribir `Y` y avanza únicamente sobre `b` y `Z`, al leer `B` la celda anterior es necesariamente `Y`, `b` o `Z`, quedando atrapada para siempre en un ciclo de periodo 2.
- **Qué muestra AUTECH al simular `w = ab` en $M_2^{\text{loop}}$:** Tras marcar `a → X` y `b → Y`, la cabeza en `q2` llega al blanco `_` en la celda `2` y queda atrapada oscilando entre `(q2, _)` en la celda `2` y `(q_inf, Y)` en la celda `1`. Al alcanzar las 500 transiciones (`502/502` cuadros), AUTECH muestra en color ámbar **`⏱️ Simulación no concluyente`** y **`Se alcanzó el límite de 500 pasos sin observar una parada.`**, con la cinta intacta en `XY□` y el estado `q2` resaltado en el grafo:

![Simulación y Grafo en AUTECH — M2_loop con entrada ab alcanza el límite de 500 pasos (Simulación no concluyente)](../../evidencias/practica10/autech_m2_loop_simulacion.png)

---

## 3. Diferencia entre reconocer y decidir un lenguaje

Los dos pares $(M_1, M_1^{\text{loop}})$ y $(M_2, M_2^{\text{loop}})$ muestran de forma operativa por qué **reconocer** es estrictamente más débil que **decidir**:

| Aspecto | Reconocer un lenguaje ($M_1^{\text{loop}}, M_2^{\text{loop}}$) | Decidir un lenguaje ($M_1, M_2$) |
| :--- | :--- | :--- |
| **Definición formal** | $w \in L \iff M$ se detiene y acepta $w$. Si $w \notin L$, $M$ puede rechazar **o no detenerse nunca**. | $M$ **se detiene para toda $w \in \Sigma^*$**: acepta si $w \in L$ y rechaza si $w \notin L$. |
| **Respuesta negativa garantizada** | **No.** Si tras 100 o 10 000 pasos $M_1^{\text{loop}}(0)$ sigue ejecutando, un observador externo no puede saber a priori (en el caso general) si terminará más adelante o si ciclará eternamente. | **Sí.** Garantiza un veredicto definitivo (`ACEPTADA` o `RECHAZADA`) en tiempo finito acotado por $T(|w|)$. |
| **Propiedades de cerradura** | Si $L$ es solo reconocible (y no decidible), su complemento $\overline{L}$ **no es reconocible** (por el teorema de Post: $L$ es decidible $\iff$ $L$ y $\overline{L}$ son reconocibles). | La clase de lenguajes decidibles es cerrada bajo complemento, unión, intersección y concatenación (basta intercambiar aceptación y rechazo en un decisor). |
| **Relevancia práctica** | Corresponde a semi-procedimientos (p. ej., búsqueda sin cota de demostraciones o detección de errores que puede no terminar). | Corresponde a **algoritmos genuinos** que siempre terminan y devuelven una respuesta útil. |

En conclusión, aunque $L(M_1) = L(M_1^{\text{loop}}) = L_1$ y $L(M_2) = L(M_2^{\text{loop}}) = L_2$, únicamente $M_1$ y $M_2$ **deciden** sus respectivos lenguajes; $M_1^{\text{loop}}$ y $M_2^{\text{loop}}$ solo los **reconocen**.
