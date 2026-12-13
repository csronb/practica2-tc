# Ejercicio 1. Implementación de Máquinas de Turing en JFLAP (Lista 7 — 2027-1)

En este documento se presenta el diseño, análisis formal, tablas de transición $\delta$, pruebas con casos límite, sucesiones de descripciones instantáneas ($X_1 \cdots X_{i-1}\, q\, X_i \cdots X_n$), análisis de detención (recursividad vs. enumerabilidad recursiva) y archivos `.jff` de las **16 Máquinas de Turing** de la **7.ª Lista de Problemas y Ejercicios (2027-1)**: **14 máquinas de una cinta (ejercicios 393 a 406)** y **2 máquinas multicinta (ejercicios 407 y 408)**.

Se sigue estrictamente la notación de Hopcroft, Motwani y Ullman (2007, cap. 8): $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$, con $B \in \Gamma \setminus \Sigma$ y la cabeza iniciando sobre el primer símbolo de la entrada (posición `0`). En los archivos `.jff` de JFLAP 7.1 el blanco $B$ se representa como `□` (`<read/>` / `<write/>` vacíos). En las tablas de transición, `→` marca el estado inicial y `*` el estado de aceptación.

## Estrategia general para eliminar el movimiento `S` usando únicamente `L` y `R`

JFLAP admite el movimiento estacionario `S`, utilizado en los ejercicios 396, 397, 398, 399, 400, 401, 405, 407 y 408. En el modelo estándar de Hopcroft, Motwani y Ullman (donde $D \in \{L, R\}$), toda transición $\delta(p, a) = (q, b, S)$ se simula exactamente con movimientos $\{L, R\}$ mediante dos reglas equivalentes:

1. **Caso general (estado $q$ con transiciones salientes):** se agrega un estado auxiliar $q_{\text{aux}}$ tal que $\delta(p, a) = (q_{\text{aux}}, b, R)$ y $\delta(q_{\text{aux}}, X) = (q, X, L)$ para todo $X \in \Gamma$. La cabeza avanza una celda a la derecha y regresa sin alterar el símbolo leído, quedando exactamente sobre la celda original.
2. **Caso de parada ($q \in F$ sin transiciones salientes):** en las máquinas de una cinta 396–401 y 405, todas las transiciones con `S` entran directamente al estado final de parada `qf`. Reemplazar `S` por `R` (o `L`) produce exactamente el mismo contenido final en la cinta y el mismo veredicto de aceptación sin agregar estados.

En el software interactivo (`MaquinaTuring.eliminar_movimientos_s()`), esta conversión está implementada y verificada automáticamente en `tests/test_practica8.py`.

---

## Índice de las 16 Máquinas de Turing (`.jff`)

| Ej. | Archivo `.jff` | Cintas | Tipo | ¿Siempre se detiene? | Clasificación |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **393** | [`ej393_igual_0s_1s.jff`](../../automatas/practica8/ej393_igual_0s_1s.jff) | 1 | Lenguaje | Sí | Recursivo (decidible) |
| **394** | [`ej394_n0s_n1_1s.jff`](../../automatas/practica8/ej394_n0s_n1_1s.jff) | 1 | Lenguaje | Sí | Recursivo (decidible) |
| **395** | [`ej395_anbncn.jff`](../../automatas/practica8/ej395_anbncn.jff) | 1 | Lenguaje | Sí | Recursivo (decidible, sensible al contexto) |
| **396** | [`ej396_binario_mas_100.jff`](../../automatas/practica8/ej396_binario_mas_100.jff) | 1 | Funcion | Sí | Función total computable (siempre se detiene) |
| **397** | [`ej397_binario_mas_11.jff`](../../automatas/practica8/ej397_binario_mas_11.jff) | 1 | Funcion | Sí | Función total computable (siempre se detiene) |
| **398** | [`ej398_ww_reversa.jff`](../../automatas/practica8/ej398_ww_reversa.jff) | 1 | Funcion | Sí | Función total computable (siempre se detiene) |
| **399** | [`ej399_unario_a_binario.jff`](../../automatas/practica8/ej399_unario_a_binario.jff) | 1 | Funcion | Sí | Función total computable (siempre se detiene) |
| **400** | [`ej400_invertir_cadena.jff`](../../automatas/practica8/ej400_invertir_cadena.jff) | 1 | Funcion | Sí | Función total computable (siempre se detiene) |
| **401** | [`ej401_residuo_mod3.jff`](../../automatas/practica8/ej401_residuo_mod3.jff) | 1 | Funcion | Sí | Función total computable (siempre se detiene) |
| **402** | [`ej402_generadora_a2i.jff`](../../automatas/practica8/ej402_generadora_a2i.jff) | 1 | Generadora | No | Enumerador no terminante (el lenguaje enumerado es regular/recursivo) |
| **403** | [`ej403_generadora_binarias_lex.jff`](../../automatas/practica8/ej403_generadora_binarias_lex.jff) | 1 | Generadora | No | Enumerador no terminante (enumera {0, 1}* en orden canónico) |
| **404** | [`ej404_analisis_quintuplas.jff`](../../automatas/practica8/ej404_analisis_quintuplas.jff) | 1 | Funcion | Sí | Función total computable (siempre se detiene en |w|+1 pasos) |
| **405** | [`ej405_suma_unaria.jff`](../../automatas/practica8/ej405_suma_unaria.jff) | 1 | Funcion | Sí | Función computable que siempre se detiene (rechaza entradas sin 0) |
| **406** | [`ej406_parentesis_balanceados.jff`](../../automatas/practica8/ej406_parentesis_balanceados.jff) | 1 | Lenguaje | Sí | Recursivo (decidible, libre de contexto) |
| **407** | [`ej407_multicinta_multiplicacion_unaria.jff`](../../automatas/practica8/ej407_multicinta_multiplicacion_unaria.jff) | 3 | Funcion | Sí | Función computable en MT de 3 cintas (siempre se detiene; rechaza entradas mal formadas) |
| **408** | [`ej408_multicinta_aibai.jff`](../../automatas/practica8/ej408_multicinta_aibai.jff) | 2 | Lenguaje | Sí | Recursivo (decidible en tiempo lineal O(n) con 2 cintas) |

## Diagramas generados por el motor del simulador (Lienzo Práctica 5)

![Ejercicios 393 a 395 — Lenguajes](../../evidencias/practica8/01_ej393_a_395_lenguajes.svg)

![Ejercicios 396 a 401 — Funciones](../../evidencias/practica8/02_ej396_a_401_funciones.svg)

![Ejercicios 402 a 406 — Generadoras, análisis y paréntesis](../../evidencias/practica8/03_ej402_a_406_generadoras_y_balanceo.svg)

![Ejercicios 407 y 408 — Máquinas multicinta](../../evidencias/practica8/04_ej407_y_408_multicinta.svg)

---

## Parte 1. Máquinas de Turing de una cinta (Ejercicios 393 a 406)

### Ej. 393 — Binarios con igual cantidad de 0's y 1's

- **Archivo JFLAP:** [`automatas/practica8/ej393_igual_0s_1s.jff`](../../automatas/practica8/ej393_igual_0s_1s.jff)
- **Idea del procedimiento:** Empareja cada 0 con un 1 marcando ambos con X: desde q0 marca el primer símbolo no marcado (si es 0 va a q1 a buscar un 1; si es 1 va a q2 a buscar un 0), al encontrar su pareja la marca con X y regresa en q3 hasta el blanco izquierdo B para reiniciar en q0. Si q0 recorre toda la cinta viendo solo X hasta B, acepta en qf.
- **Tupla formal:** $M_{393} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, qf}$
  - $\Sigma = {0, 1}$
  - $\Gamma = {0, 1, X, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Recursivo (decidible).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `X` | `B` |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | `(q1, X, R)` | `(q2, X, R)` | `(q0, X, R)` | `(qf, B, R)` |
| `q1` | `(q1, 0, R)` | `(q3, X, L)` | `(q1, X, R)` | — |
| `q2` | `(q3, X, L)` | `(q2, 1, R)` | `(q2, X, R)` | — |
| `q3` | `(q3, 0, L)` | `(q3, 1, L)` | `(q3, X, L)` | `(q0, B, R)` |
| * `qf` | — | — | — | — |

#### Pruebas verificadas (≥ 5 aceptadas y ≥ 5 rechazadas, incluidos casos límite)

| # | Cadena de entrada | Resultado JFLAP / Simulador | Pasos | Estado final | Cinta final |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `λ` (vacía) | **ACEPTADA** | 1 | `qf` | `B` (vacía) |
| 2 | `01` | **ACEPTADA** | 7 | `qf` | `XX` |
| 3 | `10` | **ACEPTADA** | 7 | `qf` | `XX` |
| 4 | `0110` | **ACEPTADA** | 17 | `qf` | `XXXX` |
| 5 | `110010` | **ACEPTADA** | 33 | `qf` | `XXXXXX` |
| 6 | `0` | **RECHAZADA** | 1 | `q1` | `X` |
| 7 | `1` | **RECHAZADA** | 1 | `q2` | `X` |
| 8 | `011` | **RECHAZADA** | 7 | `q2` | `XXX` |
| 9 | `001` | **RECHAZADA** | 9 | `q1` | `XXX` |
| 10 | `10101` | **RECHAZADA** | 17 | `q2` | `XXXXX` |

#### Descripciones instantáneas — Cadena aceptada (`0110`)

```text
q0 0110
⊢ X q1 110
⊢ q3 XX10
⊢ q3 BXX10
⊢ q0 XX10
⊢ X q0 X10
⊢ XX q0 10
⊢ XXX q2 0
⊢ XX q3 XX
⊢ X q3 XXX
⊢ q3 XXXX
⊢ q3 BXXXX
⊢ q0 XXXX
⊢ X q0 XXX
⊢ XX q0 XX
⊢ XXX q0 X
⊢ XXXX q0 B
⊢ XXXXB qf B
```
*Resultado:* **`ACEPTADA`** en **17** pasos (estado final `qf`, cinta final `XXXX`).

#### Descripciones instantáneas — Cadena rechazada (`011`)

```text
q0 011
⊢ X q1 11
⊢ q3 XX1
⊢ q3 BXX1
⊢ q0 XX1
⊢ X q0 X1
⊢ XX q0 1
⊢ XXX q2 B
```
*Resultado:* **`RECHAZADA`** en **7** pasos (estado final `q2`, cinta final `XXX`).

### Ej. 394 — Binarios con n 0's y n+1 1's (n ∈ ℕ)

- **Archivo JFLAP:** [`automatas/practica8/ej394_n0s_n1_1s.jff`](../../automatas/practica8/ej394_n0s_n1_1s.jff)
- **Idea del procedimiento:** En qi busca y marca primero un 1 excedente con X (si no hay ningún 1, rechaza). Luego rebobina en qr hasta el blanco izquierdo y cede el control a q0 para ejecutar el emparejamiento exacto de igual número de 0's y 1's del ejercicio 393.
- **Tupla formal:** $M_{394} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {qi, qr, q0, q1, q2, q3, qf}$
  - $\Sigma = {0, 1}$
  - $\Gamma = {0, 1, X, B}$
  - $q_0 = \text{qi}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Recursivo (decidible).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `X` | `B` |
| :--- | :---: | :---: | :---: | :---: |
| → `qi` | `(qi, 0, R)` | `(qr, X, L)` | — | — |
| `qr` | `(qr, 0, L)` | `(qr, 1, L)` | `(qr, X, L)` | `(q0, B, R)` |
| `q0` | `(q1, X, R)` | `(q2, X, R)` | `(q0, X, R)` | `(qf, B, R)` |
| `q1` | `(q1, 0, R)` | `(q3, X, L)` | `(q1, X, R)` | — |
| `q2` | `(q3, X, L)` | `(q2, 1, R)` | `(q2, X, R)` | — |
| `q3` | `(q3, 0, L)` | `(q3, 1, L)` | `(q3, X, L)` | `(q0, B, R)` |
| * `qf` | — | — | — | — |

#### Pruebas verificadas (≥ 5 aceptadas y ≥ 5 rechazadas, incluidos casos límite)

| # | Cadena de entrada | Resultado JFLAP / Simulador | Pasos | Estado final | Cinta final |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `1` | **ACEPTADA** | 4 | `qf` | `X` |
| 2 | `101` | **ACEPTADA** | 12 | `qf` | `XXX` |
| 3 | `011` | **ACEPTADA** | 14 | `qf` | `XXX` |
| 4 | `110` | **ACEPTADA** | 12 | `qf` | `XXX` |
| 5 | `01011` | **ACEPTADA** | 28 | `qf` | `XXXXX` |
| 6 | `λ` (vacía) | **RECHAZADA** | 0 | `qi` | `B` (vacía) |
| 7 | `0` | **RECHAZADA** | 1 | `qi` | `0` |
| 8 | `01` | **RECHAZADA** | 6 | `q1` | `XX` |
| 9 | `11` | **RECHAZADA** | 4 | `q2` | `XX` |
| 10 | `0011` | **RECHAZADA** | 18 | `q1` | `XXXX` |

#### Descripciones instantáneas — Cadena aceptada (`101`)

```text
qi 101
⊢ qr BX01
⊢ q0 X01
⊢ X q0 01
⊢ XX q1 1
⊢ X q3 XX
⊢ q3 XXX
⊢ q3 BXXX
⊢ q0 XXX
⊢ X q0 XX
⊢ XX q0 X
⊢ XXX q0 B
⊢ XXXB qf B
```
*Resultado:* **`ACEPTADA`** en **12** pasos (estado final `qf`, cinta final `XXX`).

#### Descripciones instantáneas — Cadena rechazada (`01`)

```text
qi 01
⊢ 0 qi 1
⊢ qr 0X
⊢ qr B0X
⊢ q0 0X
⊢ X q1 X
⊢ XX q1 B
```
*Resultado:* **`RECHAZADA`** en **6** pasos (estado final `q1`, cinta final `XX`).

### Ej. 395 — Lenguaje {aⁿbⁿcⁿ | n ∈ ℕ}

- **Archivo JFLAP:** [`automatas/practica8/ej395_anbncn.jff`](../../automatas/practica8/ej395_anbncn.jff)
- **Idea del procedimiento:** En cada ciclo marca una 'a' con X (q0), avanza saltando 'a' y Y para marcar una 'b' con Y (q1), avanza saltando 'b' y Z para marcar una 'c' con Z (q2) y retrocede en q3 hasta la última X. Al terminar las 'a's, q4 y q5 verifican que solo queden Y's seguidas de Z's hasta B y aceptan en qf (también acepta λ para n = 0).
- **Tupla formal:** $M_{395} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, q4, q5, qf}$
  - $\Sigma = {a, b, c}$
  - $\Gamma = {a, b, c, X, Y, Z, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Recursivo (decidible, sensible al contexto).

#### Tabla de transición $\delta$

| Estado | `a` | `b` | `c` | `X` | `Y` | `Z` | `B` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| → `q0` | `(q1, X, R)` | — | — | — | `(q4, Y, R)` | — | `(qf, B, R)` |
| `q1` | `(q1, a, R)` | `(q2, Y, R)` | — | — | `(q1, Y, R)` | — | — |
| `q2` | — | `(q2, b, R)` | `(q3, Z, L)` | — | — | `(q2, Z, R)` | — |
| `q3` | `(q3, a, L)` | `(q3, b, L)` | — | `(q0, X, R)` | `(q3, Y, L)` | `(q3, Z, L)` | — |
| `q4` | — | — | — | — | `(q4, Y, R)` | `(q5, Z, R)` | — |
| `q5` | — | — | — | — | — | `(q5, Z, R)` | `(qf, B, R)` |
| * `qf` | — | — | — | — | — | — | — |

#### Pruebas verificadas (≥ 5 aceptadas y ≥ 5 rechazadas, incluidos casos límite)

| # | Cadena de entrada | Resultado JFLAP / Simulador | Pasos | Estado final | Cinta final |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `λ` (vacía) | **ACEPTADA** | 1 | `qf` | `B` (vacía) |
| 2 | `abc` | **ACEPTADA** | 8 | `qf` | `XYZ` |
| 3 | `aabbcc` | **ACEPTADA** | 23 | `qf` | `XXYYZZ` |
| 4 | `aaabbbccc` | **ACEPTADA** | 46 | `qf` | `XXXYYYZZZ` |
| 5 | `aaaabbbbcccc` | **ACEPTADA** | 77 | `qf` | `XXXXYYYYZZZZ` |
| 6 | `a` | **RECHAZADA** | 1 | `q1` | `X` |
| 7 | `ab` | **RECHAZADA** | 2 | `q2` | `XY` |
| 8 | `aabbc` | **RECHAZADA** | 13 | `q2` | `XXYYZ` |
| 9 | `abbcc` | **RECHAZADA** | 8 | `q4` | `XYbZc` |
| 10 | `abcabc` | **RECHAZADA** | 7 | `q5` | `XYZabc` |

#### Descripciones instantáneas — Cadena aceptada (`aabbcc`)

```text
q0 aabbcc
⊢ X q1 abbcc
⊢ Xa q1 bbcc
⊢ XaY q2 bcc
⊢ XaYb q2 cc
⊢ XaY q3 bZc
⊢ Xa q3 YbZc
⊢ X q3 aYbZc
⊢ q3 XaYbZc
⊢ X q0 aYbZc
⊢ XX q1 YbZc
⊢ XXY q1 bZc
⊢ XXYY q2 Zc
⊢ XXYYZ q2 c
⊢ XXYY q3 ZZ
⊢ XXY q3 YZZ
⊢ XX q3 YYZZ
⊢ X q3 XYYZZ
⊢ XX q0 YYZZ
⊢ XXY q4 YZZ
⊢ XXYY q4 ZZ
⊢ XXYYZ q5 Z
⊢ XXYYZZ q5 B
⊢ XXYYZZB qf B
```
*Resultado:* **`ACEPTADA`** en **23** pasos (estado final `qf`, cinta final `XXYYZZ`).

#### Descripciones instantáneas — Cadena rechazada (`aabbc`)

```text
q0 aabbc
⊢ X q1 abbc
⊢ Xa q1 bbc
⊢ XaY q2 bc
⊢ XaYb q2 c
⊢ XaY q3 bZ
⊢ Xa q3 YbZ
⊢ X q3 aYbZ
⊢ q3 XaYbZ
⊢ X q0 aYbZ
⊢ XX q1 YbZ
⊢ XXY q1 bZ
⊢ XXYY q2 Z
⊢ XXYYZ q2 B
```
*Resultado:* **`RECHAZADA`** en **13** pasos (estado final `q2`, cinta final `XXYYZ`).

### Ej. 396 — Función binaria n + 100₂ (n + 4)

- **Archivo JFLAP:** [`automatas/practica8/ej396_binario_mas_100.jff`](../../automatas/practica8/ej396_binario_mas_100.jff)
- **Idea del procedimiento:** Recorre el número hasta el blanco derecho (q0), retrocede omitiendo los bits 2⁰ (q1) y 2¹ (q2, rellenando con 0 si la entrada tiene un solo bit) y suma 1 con acarreo hacia la izquierda desde la posición 2² en q3, expandiendo la cinta a la izquierda si el acarreo alcanza el blanco izquierdo.
- **Tupla formal:** $M_{396} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, qf}$
  - $\Sigma = {0, 1}$
  - $\Gamma = {0, 1, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S únicamente al entrar al estado final sin salidas qf desde q3. Para obtener el mismo efecto usando solo L y R basta sustituir S por R (o en general introducir un estado auxiliar q_aux que mueva R y regrese L leyendo cualquier X ∈ Γ).
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función total computable (siempre se detiene).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `B` |
| :--- | :---: | :---: | :---: |
| → `q0` | `(q0, 0, R)` | `(q0, 1, R)` | `(q1, B, L)` |
| `q1` | `(q2, 0, L)` | `(q2, 1, L)` | — |
| `q2` | `(q3, 0, L)` | `(q3, 1, L)` | `(q3, 0, L)` |
| `q3` | `(qf, 1, S)` | `(q3, 0, L)` | `(qf, 1, S)` |
| * `qf` | — | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `0` | `100` | **ACEPTADA** | 5 | `qf` |
| 2 | `1` | `101` | **ACEPTADA** | 5 | `qf` |
| 3 | `10` | `110` | **ACEPTADA** | 6 | `qf` |
| 4 | `1101` | `10001` | **ACEPTADA** | 10 | `qf` |
| 5 | `1111` | `10011` | **ACEPTADA** | 10 | `qf` |
| 6 | `λ` (vacía) *(mal formada)* | `B` (vacía) | **RECHAZADA** | 1 | `q1` |

#### Descripciones instantáneas — Entrada válida (`1101`)

```text
q0 1101
⊢ 1 q0 101
⊢ 11 q0 01
⊢ 110 q0 1
⊢ 1101 q0 B
⊢ 110 q1 1
⊢ 11 q2 01
⊢ 1 q3 101
⊢ q3 1001
⊢ q3 B0001
⊢ qf 10001
```
*Resultado:* **`ACEPTADA`** en **10** pasos (estado final `qf`, cinta final `10001`).

#### Descripciones instantáneas — Entrada rechazada / mal formada (`λ` (vacía))

```text
q0 B
⊢ q1 B
```
*Resultado:* **`RECHAZADA`** en **1** pasos (estado final `q1`, cinta final `B` (vacía)).

### Ej. 397 — Función binaria n + 11₂ (n + 3)

- **Archivo JFLAP:** [`automatas/practica8/ej397_binario_mas_11.jff`](../../automatas/practica8/ej397_binario_mas_11.jff)
- **Idea del procedimiento:** Avanza al extremo derecho (q0) y suma 11₂ de derecha a izquierda: suma 1 al bit 2⁰ en q1 (sin acarreo pasa a q2; con acarreo pasa a q3), suma el segundo 1 en el bit 2¹ y finalmente propaga el acarreo hacia la izquierda en q4 hasta escribir 1 en un 0 o en el blanco izquierdo B.
- **Tupla formal:** $M_{397} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, q4, qf}$
  - $\Sigma = {0, 1}$
  - $\Gamma = {0, 1, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S únicamente al entrar al estado final sin salidas qf desde q2 y q4. Puede reemplazarse por R sin cambiar la cinta resultante, o mediante el patrón general R seguido de L con estado auxiliar q_aux.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función total computable (siempre se detiene).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `B` |
| :--- | :---: | :---: | :---: |
| → `q0` | `(q0, 0, R)` | `(q0, 1, R)` | `(q1, B, L)` |
| `q1` | `(q2, 1, L)` | `(q3, 0, L)` | — |
| `q2` | `(qf, 1, S)` | `(q4, 0, L)` | `(qf, 1, S)` |
| `q3` | `(q4, 0, L)` | `(q4, 1, L)` | `(q4, 0, L)` |
| `q4` | `(qf, 1, S)` | `(q4, 0, L)` | `(qf, 1, S)` |
| * `qf` | — | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `0` | `11` | **ACEPTADA** | 4 | `qf` |
| 2 | `1` | `100` | **ACEPTADA** | 5 | `qf` |
| 3 | `10` | `101` | **ACEPTADA** | 6 | `qf` |
| 4 | `101` | `1000` | **ACEPTADA** | 8 | `qf` |
| 5 | `111` | `1010` | **ACEPTADA** | 8 | `qf` |
| 6 | `λ` (vacía) *(mal formada)* | `B` (vacía) | **RECHAZADA** | 1 | `q1` |

#### Descripciones instantáneas — Entrada válida (`101`)

```text
q0 101
⊢ 1 q0 01
⊢ 10 q0 1
⊢ 101 q0 B
⊢ 10 q1 1
⊢ 1 q3 00
⊢ q4 100
⊢ q4 B000
⊢ qf 1000
```
*Resultado:* **`ACEPTADA`** en **8** pasos (estado final `qf`, cinta final `1000`).

#### Descripciones instantáneas — Entrada rechazada / mal formada (`λ` (vacía))

```text
q0 B
⊢ q1 B
```
*Resultado:* **`RECHAZADA`** en **1** pasos (estado final `q1`, cinta final `B` (vacía)).

### Ej. 398 — Función w ↦ w w' (palíndromo espejo)

- **Archivo JFLAP:** [`automatas/practica8/ej398_ww_reversa.jff`](../../automatas/practica8/ej398_ww_reversa.jff)
- **Idea del procedimiento:** Va al final derecho de w (q0) y recorre de derecha a izquierda en q1 marcando 0→X y 1→Y; cada bit marcado se transporta al primer blanco derecho (q2 escribe 0, q3 escribe 1) y regresa en q4. Al llegar al blanco izquierdo, q5 restaura X→0 y Y→1 dejando ww'.
- **Tupla formal:** $M_{398} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, q4, q5, qf}$
  - $\Sigma = {0, 1}$
  - $\Gamma = {0, 1, X, Y, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S únicamente al entrar al estado final sin salidas qf desde q5. Sustituirlo por R (o aplicar el estado auxiliar R→L) mantiene idéntica la cinta de salida.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función total computable (siempre se detiene).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `X` | `Y` | `B` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| → `q0` | `(q0, 0, R)` | `(q0, 1, R)` | — | — | `(q1, B, L)` |
| `q1` | `(q2, X, R)` | `(q3, Y, R)` | `(q1, X, L)` | `(q1, Y, L)` | `(q5, B, R)` |
| `q2` | `(q2, 0, R)` | `(q2, 1, R)` | `(q2, X, R)` | `(q2, Y, R)` | `(q4, 0, L)` |
| `q3` | `(q3, 0, R)` | `(q3, 1, R)` | `(q3, X, R)` | `(q3, Y, R)` | `(q4, 1, L)` |
| `q4` | `(q4, 0, L)` | `(q4, 1, L)` | `(q1, X, L)` | `(q1, Y, L)` | — |
| `q5` | `(qf, 0, S)` | `(qf, 1, S)` | `(q5, 0, R)` | `(q5, 1, R)` | `(qf, B, S)` |
| * `qf` | — | — | — | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `λ` (vacía) | `B` (vacía) | **ACEPTADA** | 3 | `qf` |
| 2 | `0` | `00` | **ACEPTADA** | 8 | `qf` |
| 3 | `1` | `11` | **ACEPTADA** | 8 | `qf` |
| 4 | `011` | `011110` | **ACEPTADA** | 30 | `qf` |
| 5 | `1010` | `10100101` | **ACEPTADA** | 47 | `qf` |

#### Descripciones instantáneas — Entrada válida (`011`)

```text
q0 011
⊢ 0 q0 11
⊢ 01 q0 1
⊢ 011 q0 B
⊢ 01 q1 1
⊢ 01Y q3 B
⊢ 01 q4 Y1
⊢ 0 q1 1Y1
⊢ 0Y q3 Y1
⊢ 0YY q3 1
⊢ 0YY1 q3 B
⊢ 0YY q4 11
⊢ 0Y q4 Y11
⊢ 0 q1 YY11
⊢ q1 0YY11
⊢ X q2 YY11
⊢ XY q2 Y11
⊢ XYY q2 11
⊢ XYY1 q2 1
⊢ XYY11 q2 B
⊢ XYY1 q4 10
⊢ XYY q4 110
⊢ XY q4 Y110
⊢ X q1 YY110
⊢ q1 XYY110
⊢ q1 BXYY110
⊢ q5 XYY110
⊢ 0 q5 YY110
⊢ 01 q5 Y110
⊢ 011 q5 110
⊢ 011 qf 110
```
*Resultado:* **`ACEPTADA`** en **30** pasos (estado final `qf`, cinta final `011110`).

### Ej. 399 — Conversión de notación unaria a binaria

- **Archivo JFLAP:** [`automatas/practica8/ej399_unario_a_binario.jff`](../../automatas/practica8/ej399_unario_a_binario.jff)
- **Idea del procedimiento:** Si la entrada es vacía escribe 0 y acepta. En caso contrario inicializa un contador binario `0#` a la izquierda del número unario (q0–q2); en cada iteración borra el último 1 derecho (q3–q4), regresa hasta `#` (q5) e incrementa en 1 el contador binario (q6–q7, expandiendo la cinta a la izquierda en cada acarreo). Al quedar sin 1's borra `#`.
- **Tupla formal:** $M_{399} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, q4, q5, q6, q7, qf}$
  - $\Sigma = {1}$
  - $\Gamma = {0, 1, #, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S solo en δ(q0, B) = (qf, 0, S) para la entrada vacía (0 unario). Como qf no tiene transiciones salientes, sustituir S por R (o usar un estado auxiliar R→L) produce el mismo resultado.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función total computable (siempre se detiene).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `#` | `B` |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | — | `(q1, 1, L)` | — | `(qf, 0, S)` |
| `q1` | — | — | — | `(q2, #, L)` |
| `q2` | — | — | — | `(q3, 0, R)` |
| `q3` | — | `(q3, 1, R)` | `(q3, #, R)` | `(q4, B, L)` |
| `q4` | — | `(q5, B, L)` | `(qf, B, L)` | — |
| `q5` | — | `(q5, 1, L)` | `(q6, #, L)` | — |
| `q6` | `(q7, 1, R)` | `(q6, 0, L)` | — | `(q7, 1, R)` |
| `q7` | `(q7, 0, R)` | `(q7, 1, R)` | `(q3, #, R)` | — |
| * `qf` | — | — | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `λ` (vacía) | `0` | **ACEPTADA** | 1 | `qf` |
| 2 | `1` | `1` | **ACEPTADA** | 12 | `qf` |
| 3 | `11` | `10` | **ACEPTADA** | 22 | `qf` |
| 4 | `11111` | `101` | **ACEPTADA** | 62 | `qf` |
| 5 | `11111111` | `1000` | **ACEPTADA** | 124 | `qf` |

#### Descripciones instantáneas — Entrada válida (`111`)

```text
q0 111
⊢ q1 B111
⊢ q2 B#111
⊢ 0 q3 #111
⊢ 0# q3 111
⊢ 0#1 q3 11
⊢ 0#11 q3 1
⊢ 0#111 q3 B
⊢ 0#11 q4 1
⊢ 0#1 q5 1
⊢ 0# q5 11
⊢ 0 q5 #11
⊢ q6 0#11
⊢ 1 q7 #11
⊢ 1# q3 11
⊢ 1#1 q3 1
⊢ 1#11 q3 B
⊢ 1#1 q4 1
⊢ 1# q5 1
⊢ 1 q5 #1
⊢ q6 1#1
⊢ q6 B0#1
⊢ 1 q7 0#1
⊢ 10 q7 #1
⊢ 10# q3 1
⊢ 10#1 q3 B
⊢ 10# q4 1
⊢ 10 q5 #
⊢ 1 q6 0#
⊢ 11 q7 #
⊢ 11# q3 B
⊢ 11 q4 #
⊢ 1 qf 1
```
*Resultado:* **`ACEPTADA`** en **32** pasos (estado final `qf`, cinta final `11`).

### Ej. 400 — Función inversión w ↦ wᴿ sobre {a, b}*

- **Archivo JFLAP:** [`automatas/practica8/ej400_invertir_cadena.jff`](../../automatas/practica8/ej400_invertir_cadena.jff)
- **Idea del procedimiento:** Lleva la cabeza al extremo derecho de w (q0), recorre de derecha a izquierda en q1 marcando cada símbolo con X y copiándolo al extremo derecho (q2 copia 'a', q3 copia 'b') para regresar en q4. Al alcanzar el blanco izquierdo, q5 borra todas las marcas X dejando únicamente la cadena invertida wᴿ.
- **Tupla formal:** $M_{400} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, q4, q5, qf}$
  - $\Sigma = {a, b}$
  - $\Gamma = {a, b, X, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S únicamente al entrar al estado final sin salidas qf desde q5. Sustituirlo por R (o aplicar el patrón auxiliar R→L) produce exactamente la misma cinta final.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función total computable (siempre se detiene).

#### Tabla de transición $\delta$

| Estado | `a` | `b` | `X` | `B` |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | `(q0, a, R)` | `(q0, b, R)` | — | `(q1, B, L)` |
| `q1` | `(q2, X, R)` | `(q3, X, R)` | `(q1, X, L)` | `(q5, B, R)` |
| `q2` | `(q2, a, R)` | `(q2, b, R)` | `(q2, X, R)` | `(q4, a, L)` |
| `q3` | `(q3, a, R)` | `(q3, b, R)` | `(q3, X, R)` | `(q4, b, L)` |
| `q4` | `(q4, a, L)` | `(q4, b, L)` | `(q1, X, L)` | — |
| `q5` | `(qf, a, S)` | `(qf, b, S)` | `(q5, B, R)` | `(qf, B, S)` |
| * `qf` | — | — | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `λ` (vacía) | `B` (vacía) | **ACEPTADA** | 3 | `qf` |
| 2 | `a` | `a` | **ACEPTADA** | 8 | `qf` |
| 3 | `ab` | `ba` | **ACEPTADA** | 17 | `qf` |
| 4 | `abb` | `bba` | **ACEPTADA** | 30 | `qf` |
| 5 | `aabba` | `abbaa` | **ACEPTADA** | 68 | `qf` |

#### Descripciones instantáneas — Entrada válida (`abb`)

```text
q0 abb
⊢ a q0 bb
⊢ ab q0 b
⊢ abb q0 B
⊢ ab q1 b
⊢ abX q3 B
⊢ ab q4 Xb
⊢ a q1 bXb
⊢ aX q3 Xb
⊢ aXX q3 b
⊢ aXXb q3 B
⊢ aXX q4 bb
⊢ aX q4 Xbb
⊢ a q1 XXbb
⊢ q1 aXXbb
⊢ X q2 XXbb
⊢ XX q2 Xbb
⊢ XXX q2 bb
⊢ XXXb q2 b
⊢ XXXbb q2 B
⊢ XXXb q4 ba
⊢ XXX q4 bba
⊢ XX q4 Xbba
⊢ X q1 XXbba
⊢ q1 XXXbba
⊢ q1 BXXXbba
⊢ q5 XXXbba
⊢ q5 XXbba
⊢ q5 Xbba
⊢ q5 bba
⊢ qf bba
```
*Resultado:* **`ACEPTADA`** en **30** pasos (estado final `qf`, cinta final `bba`).

### Ej. 401 — Residuo n mod 3 en notación unaria

- **Archivo JFLAP:** [`automatas/practica8/ej401_residuo_mod3.jff`](../../automatas/practica8/ej401_residuo_mod3.jff)
- **Idea del procedimiento:** Borra los 1's de izquierda a derecha rotando cíclicamente por q0 (residuo 0), q1 (residuo 1) y q2 (residuo 2). Al encontrar B, escribe 0, 1 o 2 unos (usando q3 para el segundo 1) y acepta en qf.
- **Tupla formal:** $M_{401} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, qf}$
  - $\Sigma = {1}$
  - $\Gamma = {1, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S únicamente al entrar al estado final sin salidas qf desde q0, q1 y q3. Cambiar S por R (o usar un estado auxiliar R→L) preserva íntegramente el residuo.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función total computable (siempre se detiene).

#### Tabla de transición $\delta$

| Estado | `1` | `B` |
| :--- | :---: | :---: |
| → `q0` | `(q1, B, R)` | `(qf, B, S)` |
| `q1` | `(q2, B, R)` | `(qf, 1, S)` |
| `q2` | `(q0, B, R)` | `(q3, 1, R)` |
| `q3` | — | `(qf, 1, S)` |
| * `qf` | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `1` | `1` | **ACEPTADA** | 2 | `qf` |
| 2 | `11` | `11` | **ACEPTADA** | 4 | `qf` |
| 3 | `111` | `B` (vacía) | **ACEPTADA** | 4 | `qf` |
| 4 | `1111` | `1` | **ACEPTADA** | 5 | `qf` |
| 5 | `11111` | `11` | **ACEPTADA** | 7 | `qf` |
| 6 | `111111` | `B` (vacía) | **ACEPTADA** | 7 | `qf` |

#### Descripciones instantáneas — Entrada válida (`11111`)

```text
q0 11111
⊢ q1 1111
⊢ q2 111
⊢ q0 11
⊢ q1 1
⊢ q2 B
⊢ 1 q3 B
⊢ 1 qf 1
```
*Resultado:* **`ACEPTADA`** en **7** pasos (estado final `qf`, cinta final `11`).

### Ej. 402 — Generadora de L = {a²ⁱ | i ≥ 1}

- **Archivo JFLAP:** [`automatas/practica8/ej402_generadora_a2i.jff`](../../automatas/practica8/ej402_generadora_a2i.jff)
- **Idea del procedimiento:** Parte de cinta vacía escribiendo `#aa#` (q0–q3). Luego entra en un ciclo infinito que copia el bloque anterior tras el último `#` (q4–q6), restaura X→a (q7) y añade `aa#` (q8→q2→q3), produciendo `#aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#...`.
- **Tupla formal:** $M_{402} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, q4, q5, q6, q7, q8}$
  - $\Sigma = ∅$
  - $\Gamma = {a, X, #, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = ∅$
- **Uso del movimiento `S`:** No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.
- **Detención y jerarquía:** **No se detiene (ciclo enumerador infinito).** Enumerador no terminante (el lenguaje enumerado es regular/recursivo).

#### Tabla de transición $\delta$

| Estado | `a` | `X` | `#` | `B` |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | — | — | — | `(q1, #, R)` |
| `q1` | — | — | — | `(q2, a, R)` |
| `q2` | — | — | — | `(q3, a, R)` |
| `q3` | — | — | — | `(q4, #, L)` |
| `q4` | `(q5, X, R)` | `(q4, X, L)` | `(q7, #, R)` | — |
| `q5` | `(q5, a, R)` | `(q5, X, R)` | `(q5, #, R)` | `(q6, a, L)` |
| `q6` | `(q6, a, L)` | — | `(q4, #, L)` | — |
| `q7` | — | `(q7, a, R)` | `(q8, #, R)` | — |
| `q8` | `(q8, a, R)` | — | — | `(q2, a, R)` |

#### Cinta tras 650 pasos (primeras 5 cadenas generadas)

- **Estado del simulador al límite de 650 pasos:** **`INCONCLUSO`** (la máquina continúa generando indefinidamente).
- **Contenido de la cinta:** `#aa#aaaa#aaaaaa#aaaaaaaa#aaaaaaaaaa#aaaaaaaaXXXX#aaa`
- **Primeras 5 cadenas completas emitidas:** `aa`, `aaaa`, `aaaaaa`, `aaaaaaaa`, `aaaaaaaaaa`

#### Sucesión inicial de descripciones instantáneas (primeros 24 pasos desde cinta vacía)

```text
q0 B
⊢ # q1 B
⊢ #a q2 B
⊢ #aa q3 B
⊢ #a q4 a#
⊢ #aX q5 #
⊢ #aX# q5 B
⊢ #aX q6 #a
⊢ #a q4 X#a
⊢ # q4 aX#a
⊢ #X q5 X#a
⊢ #XX q5 #a
⊢ #XX# q5 a
⊢ #XX#a q5 B
⊢ #XX# q6 aa
⊢ #XX q6 #aa
⊢ #X q4 X#aa
⊢ # q4 XX#aa
⊢ q4 #XX#aa
⊢ # q7 XX#aa
⊢ #a q7 X#aa
⊢ #aa q7 #aa
⊢ #aa# q8 aa
⊢ #aa#a q8 a
⊢ #aa#aa q8 B
```
*Resultado:* **`INCONCLUSO`** en **24** pasos (estado final `q8`, cinta final `#aa#aa`).

### Ej. 403 — Generadora de {0, 1}* en orden longitud-lexicográfico

- **Archivo JFLAP:** [`automatas/practica8/ej403_generadora_binarias_lex.jff`](../../automatas/practica8/ej403_generadora_binarias_lex.jff)
- **Idea del procedimiento:** Parte de cinta vacía escribiendo `##0#` (donde `##` representa λ). En ciclo infinito copia la última palabra tras `#` (q4–q10) y le suma 1 binario (q11–q13); si todos los bits eran 1 (el acarreo alcanza `#`), q12 agrega un 0 adicional antes de cerrar con `#` (ej. `11` → `000`), generando `##0#1#00#01#10#11#000#...`.
- **Tupla formal:** $M_{403} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, q3, q4, q5, q6, q7, q8, q8b, q9, q10, q11, q12, q13}$
  - $\Sigma = ∅$
  - $\Gamma = {0, 1, X, Y, #, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = ∅$
- **Uso del movimiento `S`:** No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.
- **Detención y jerarquía:** **No se detiene (ciclo enumerador infinito).** Enumerador no terminante (enumera {0, 1}* en orden canónico).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `X` | `Y` | `#` | `B` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| → `q0` | — | — | — | — | — | `(q1, #, R)` |
| `q1` | — | — | — | — | — | `(q2, #, R)` |
| `q2` | — | — | — | — | — | `(q3, 0, R)` |
| `q3` | — | — | — | — | — | `(q4, #, L)` |
| `q4` | `(q4, 0, L)` | `(q4, 1, L)` | — | — | `(q5, #, R)` | — |
| `q5` | `(q6, X, R)` | `(q7, Y, R)` | `(q5, X, R)` | `(q5, Y, R)` | `(q9, #, L)` | — |
| `q6` | `(q6, 0, R)` | `(q6, 1, R)` | — | — | `(q6, #, R)` | `(q8, 0, L)` |
| `q7` | `(q7, 0, R)` | `(q7, 1, R)` | — | — | `(q7, #, R)` | `(q8, 1, L)` |
| `q8` | `(q8, 0, L)` | `(q8, 1, L)` | — | — | `(q8b, #, L)` | — |
| `q8b` | `(q8b, 0, L)` | `(q8b, 1, L)` | `(q5, X, R)` | `(q5, Y, R)` | — | — |
| `q9` | — | — | `(q9, 0, L)` | `(q9, 1, L)` | `(q10, #, R)` | — |
| `q10` | `(q10, 0, R)` | `(q10, 1, R)` | — | — | `(q10, #, R)` | `(q11, B, L)` |
| `q11` | `(q13, 1, R)` | `(q11, 0, L)` | — | — | `(q12, #, R)` | — |
| `q12` | `(q12, 0, R)` | — | — | — | — | `(q13, 0, R)` |
| `q13` | `(q13, 0, R)` | `(q13, 1, R)` | — | — | — | `(q4, #, L)` |

#### Cinta tras 650 pasos (primeras 5 cadenas generadas)

- **Estado del simulador al límite de 650 pasos:** **`INCONCLUSO`** (la máquina continúa generando indefinidamente).
- **Contenido de la cinta:** `##0#1#00#01#10#11#000#001#010#011#100#101#110#111#0000#XXX1#000`
- **Primeras 5 cadenas completas emitidas:** `λ`, `0`, `1`, `00`, `01`

#### Sucesión inicial de descripciones instantáneas (primeros 24 pasos desde cinta vacía)

```text
q0 B
⊢ # q1 B
⊢ ## q2 B
⊢ ##0 q3 B
⊢ ## q4 0#
⊢ # q4 #0#
⊢ ## q5 0#
⊢ ##X q6 #
⊢ ##X# q6 B
⊢ ##X q8 #0
⊢ ## q8b X#0
⊢ ##X q5 #0
⊢ ## q9 X#0
⊢ # q9 #0#0
⊢ ## q10 0#0
⊢ ##0 q10 #0
⊢ ##0# q10 0
⊢ ##0#0 q10 B
⊢ ##0# q11 0
⊢ ##0#1 q13 B
⊢ ##0# q4 1#
⊢ ##0 q4 #1#
⊢ ##0# q5 1#
⊢ ##0#Y q7 #
⊢ ##0#Y# q7 B
```
*Resultado:* **`INCONCLUSO`** en **24** pasos (estado final `q7`, cinta final `##0#Y#`).

### Ej. 404 — Análisis de quíntuplas (borra 1's de ocurrencia impar)

- **Archivo JFLAP:** [`automatas/practica8/ej404_analisis_quintuplas.jff`](../../automatas/practica8/ej404_analisis_quintuplas.jff)
- **Idea del procedimiento:** Recorre la cadena binaria siempre hacia la derecha hasta leer B y detenerse en q2. Los 0's se conservan sin alterar el estado; q0 y q1 alternan según la paridad de los 1's vistos: en q0 (1.º, 3.º, 5.º uno) sustituye el 1 por 0 y pasa a q1; en q1 (2.º, 4.º, 6.º uno) conserva el 1 y vuelve a q0.
- **Tupla formal:** $M_{404} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2}$
  - $\Sigma = {0, 1}$
  - $\Gamma = {0, 1, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {q2}$
- **Uso del movimiento `S`:** No utiliza el movimiento S; todas sus transiciones usan únicamente R.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función total computable (siempre se detiene en |w|+1 pasos).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `B` |
| :--- | :---: | :---: | :---: |
| → `q0` | `(q0, 0, R)` | `(q1, 0, R)` | `(q2, B, R)` |
| `q1` | `(q1, 0, R)` | `(q0, 1, R)` | `(q2, B, R)` |
| * `q2` | — | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `λ` (vacía) | `B` (vacía) | **ACEPTADA** | 1 | `q2` |
| 2 | `000` | `000` | **ACEPTADA** | 4 | `q2` |
| 3 | `1` | `0` | **ACEPTADA** | 2 | `q2` |
| 4 | `1111` | `0101` | **ACEPTADA** | 5 | `q2` |
| 5 | `101101` | `001001` | **ACEPTADA** | 7 | `q2` |

#### Descripciones instantáneas — Entrada válida (`101101`)

```text
q0 101101
⊢ 0 q1 01101
⊢ 00 q1 1101
⊢ 001 q0 101
⊢ 0010 q1 01
⊢ 00100 q1 1
⊢ 001001 q0 B
⊢ 001001B q2 B
```
*Resultado:* **`ACEPTADA`** en **7** pasos (estado final `q2`, cinta final `001001`).

### Ej. 405 — Suma unaria 1ⁿ01ᵐ ↦ 1ⁿ⁺ᵐ

- **Archivo JFLAP:** [`automatas/practica8/ej405_suma_unaria.jff`](../../automatas/practica8/ej405_suma_unaria.jff)
- **Idea del procedimiento:** Con formato de entrada 1ⁿ01ᵐ, recorre el primer bloque de unos en q0, reemplaza el separador 0 por 1 para concatenar ambos bloques y avanza hasta el blanco derecho en q1; finalmente retrocede en q2 y borra el último 1 para dejar exactamente 1ⁿ⁺ᵐ.
- **Tupla formal:** $M_{405} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, qf}$
  - $\Sigma = {0, 1}$
  - $\Gamma = {0, 1, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S únicamente en δ(q2, 1) = (qf, B, S). Como qf no tiene transiciones salientes, reemplazar S por R (o usar un estado auxiliar R→L) deja exactamente la misma salida.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función computable que siempre se detiene (rechaza entradas sin 0).

#### Tabla de transición $\delta$

| Estado | `0` | `1` | `B` |
| :--- | :---: | :---: | :---: |
| → `q0` | `(q1, 1, R)` | `(q0, 1, R)` | — |
| `q1` | — | `(q1, 1, R)` | `(q2, B, L)` |
| `q2` | — | `(qf, B, S)` | — |
| * `qf` | — | — | — |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta después | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `0` | `B` (vacía) | **ACEPTADA** | 3 | `qf` |
| 2 | `10` | `1` | **ACEPTADA** | 4 | `qf` |
| 3 | `01` | `1` | **ACEPTADA** | 4 | `qf` |
| 4 | `110111` | `11111` | **ACEPTADA** | 8 | `qf` |
| 5 | `111011` | `11111` | **ACEPTADA** | 8 | `qf` |
| 6 | `λ` (vacía) *(mal formada)* | `B` (vacía) | **RECHAZADA** | 0 | `q0` |
| 7 | `111` *(mal formada)* | `111` | **RECHAZADA** | 3 | `q0` |
| 8 | `10101` *(mal formada)* | `11101` | **RECHAZADA** | 3 | `q1` |

#### Descripciones instantáneas — Entrada válida (`110111`)

```text
q0 110111
⊢ 1 q0 10111
⊢ 11 q0 0111
⊢ 111 q1 111
⊢ 1111 q1 11
⊢ 11111 q1 1
⊢ 111111 q1 B
⊢ 11111 q2 1
⊢ 11111 qf B
```
*Resultado:* **`ACEPTADA`** en **8** pasos (estado final `qf`, cinta final `11111`).

#### Descripciones instantáneas — Entrada rechazada / mal formada (`111`)

```text
q0 111
⊢ 1 q0 11
⊢ 11 q0 1
⊢ 111 q0 B
```
*Resultado:* **`RECHAZADA`** en **3** pasos (estado final `q0`, cinta final `111`).

### Ej. 406 — Paréntesis balanceados sobre {(, )}

- **Archivo JFLAP:** [`automatas/practica8/ej406_parentesis_balanceados.jff`](../../automatas/practica8/ej406_parentesis_balanceados.jff)
- **Idea del procedimiento:** En q0 avanza buscando el primer paréntesis de cierre `)`, lo marca con X y retrocede en q1 saltando marcas X hasta emparejar el `(` más cercano (marcándolo con X y volviendo a q0). Si q1 alcanza B sin hallar `(`, rechaza. Al terminar los `)`, q2 retrocede comprobando que solo queden marcas X hasta B y acepta en qf.
- **Tupla formal:** $M_{406} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ donde:
  - $Q = {q0, q1, q2, qf}$
  - $\Sigma = {(, )}$
  - $\Gamma = {(, ), X, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** No utiliza el movimiento S; todas sus transiciones usan únicamente L y R.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Recursivo (decidible, libre de contexto).

#### Tabla de transición $\delta$

| Estado | `(` | `)` | `X` | `B` |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | `(q0, (, R)` | `(q1, X, L)` | `(q0, X, R)` | `(q2, B, L)` |
| `q1` | `(q0, X, R)` | — | `(q1, X, L)` | — |
| `q2` | — | — | `(q2, X, L)` | `(qf, B, R)` |
| * `qf` | — | — | — | — |

#### Pruebas verificadas (≥ 5 aceptadas y ≥ 5 rechazadas, incluidos casos límite)

| # | Cadena de entrada | Resultado JFLAP / Simulador | Pasos | Estado final | Cinta final |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `λ` (vacía) | **ACEPTADA** | 2 | `qf` | `B` (vacía) |
| 2 | `()` | **ACEPTADA** | 8 | `qf` | `XX` |
| 3 | `(())` | **ACEPTADA** | 18 | `qf` | `XXXX` |
| 4 | `()()` | **ACEPTADA** | 14 | `qf` | `XXXX` |
| 5 | `()((()))` | **ACEPTADA** | 38 | `qf` | `XXXXXXXX` |
| 6 | `(` | **RECHAZADA** | 2 | `q2` | `(` |
| 7 | `)` | **RECHAZADA** | 1 | `q1` | `X` |
| 8 | `(()` | **RECHAZADA** | 8 | `q2` | `(XX` |
| 9 | `())` | **RECHAZADA** | 7 | `q1` | `XXX` |
| 10 | `)(` | **RECHAZADA** | 1 | `q1` | `X(` |

#### Descripciones instantáneas — Cadena aceptada (`()((()))`)

```text
q0 ()((()))
⊢ ( q0 )((()))
⊢ q1 (X((()))
⊢ X q0 X((()))
⊢ XX q0 ((()))
⊢ XX( q0 (()))
⊢ XX(( q0 ()))
⊢ XX((( q0 )))
⊢ XX(( q1 (X))
⊢ XX((X q0 X))
⊢ XX((XX q0 ))
⊢ XX((X q1 XX)
⊢ XX(( q1 XXX)
⊢ XX( q1 (XXX)
⊢ XX(X q0 XXX)
⊢ XX(XX q0 XX)
⊢ XX(XXX q0 X)
⊢ XX(XXXX q0 )
⊢ XX(XXX q1 XX
⊢ XX(XX q1 XXX
⊢ XX(X q1 XXXX
⊢ XX( q1 XXXXX
⊢ XX q1 (XXXXX
⊢ XXX q0 XXXXX
⊢ XXXX q0 XXXX
⊢ XXXXX q0 XXX
⊢ XXXXXX q0 XX
⊢ XXXXXXX q0 X
⊢ XXXXXXXX q0 B
⊢ XXXXXXX q2 X
⊢ XXXXXX q2 XX
⊢ XXXXX q2 XXX
⊢ XXXX q2 XXXX
⊢ XXX q2 XXXXX
⊢ XX q2 XXXXXX
⊢ X q2 XXXXXXX
⊢ q2 XXXXXXXX
⊢ q2 BXXXXXXXX
⊢ qf XXXXXXXX
```
*Resultado:* **`ACEPTADA`** en **38** pasos (estado final `qf`, cinta final `XXXXXXXX`).

#### Descripciones instantáneas — Cadena rechazada (`(()`)

```text
q0 (()
⊢ ( q0 ()
⊢ (( q0 )
⊢ ( q1 (X
⊢ (X q0 X
⊢ (XX q0 B
⊢ (X q2 X
⊢ ( q2 XX
⊢ q2 (XX
```
*Resultado:* **`RECHAZADA`** en **8** pasos (estado final `q2`, cinta final `(XX`).

---

## Parte 2. Máquinas de Turing Multicinta (Ejercicios 407 y 408)

### Ej. 407 — Multicinta (3 cintas): Multiplicación unaria 1ⁿ*1ᵐ

- **Archivo JFLAP:** [`automatas/practica8/ej407_multicinta_multiplicacion_unaria.jff`](../../automatas/practica8/ej407_multicinta_multiplicacion_unaria.jff)
- **Idea del procedimiento:** MT de 3 cintas con entrada `1ⁿ*1ᵐ` en C1. En q0 valida `1ⁿ` hasta leer un único `*`; en q1 valida `1ᵐ` y lo copia en C2 (rechaza si falta o sobra `*`). En q2 rebobina C1 y C2 al inicio; luego (q3–q5), por cada 1 de `1ⁿ` en C1, copia C2 completo en C3 (acumulador del producto `1ⁿ·ᵐ`). Al leer `*` en C1 (o si C2 está vacía), acepta en qf.
- **Tupla formal:** $M_{407} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ (3 cintas) donde:
  - $Q = {q0, q1, q2, q3, q4, q5, qf}$
  - $\Sigma = {1, *}$
  - $\Gamma = {1, *, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {qf}$
- **Uso del movimiento `S`:** Usa S en las cintas que permanecen estacionarias mientras otra cabeza se desplaza. Para eliminar S en cada cinta estacionaria k basta dividir la transición en dos pasos mediante un estado auxiliar que mueva la cabeza k en R y enseguida en L sin modificar el símbolo leído.
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Función computable en MT de 3 cintas (siempre se detiene; rechaza entradas mal formadas).

#### Tabla de transición $\delta$

| Estado | Lectura (C1, C2, C3) | Escritura (C1, C2, C3) | Mov. (C1, C2, C3) | Estado sig. |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | `(1, B, B)` | `(1, B, B)` | `(R, S, S)` | `q0` |
| → `q0` | `(*, B, B)` | `(*, B, B)` | `(R, S, S)` | `q1` |
| `q1` | `(1, B, B)` | `(1, 1, B)` | `(R, R, S)` | `q1` |
| `q1` | `(B, B, B)` | `(B, B, B)` | `(L, L, S)` | `q2` |
| `q2` | `(1, 1, B)` | `(1, 1, B)` | `(L, L, S)` | `q2` |
| `q2` | `(*, 1, B)` | `(*, 1, B)` | `(L, L, S)` | `q2` |
| `q2` | `(1, B, B)` | `(1, B, B)` | `(L, S, S)` | `q2` |
| `q2` | `(*, B, B)` | `(*, B, B)` | `(L, S, S)` | `q2` |
| `q2` | `(B, 1, B)` | `(B, 1, B)` | `(S, L, S)` | `q2` |
| `q2` | `(B, B, B)` | `(B, B, B)` | `(R, R, S)` | `q3` |
| `q3` | `(1, 1, B)` | `(1, 1, B)` | `(R, S, S)` | `q4` |
| `q3` | `(1, B, B)` | `(1, B, B)` | `(S, S, S)` | * `qf` |
| `q3` | `(*, 1, B)` | `(*, 1, B)` | `(S, S, S)` | * `qf` |
| `q3` | `(*, B, B)` | `(*, B, B)` | `(S, S, S)` | * `qf` |
| `q4` | `(1, 1, B)` | `(1, 1, 1)` | `(S, R, R)` | `q4` |
| `q4` | `(*, 1, B)` | `(*, 1, 1)` | `(S, R, R)` | `q4` |
| `q4` | `(1, B, B)` | `(1, B, B)` | `(S, L, S)` | `q5` |
| `q4` | `(*, B, B)` | `(*, B, B)` | `(S, L, S)` | `q5` |
| `q5` | `(1, 1, B)` | `(1, 1, B)` | `(S, L, S)` | `q5` |
| `q5` | `(*, 1, B)` | `(*, 1, B)` | `(S, L, S)` | `q5` |
| `q5` | `(1, B, B)` | `(1, B, B)` | `(S, R, S)` | `q3` |
| `q5` | `(*, B, B)` | `(*, B, B)` | `(S, R, S)` | `q3` |

#### Pruebas verificadas (cinta antes y después de ≥ 5 entradas)

| # | Cinta antes (entrada) | Cinta 3 final (producto) | Resultado | Pasos | Estado final |
| :---: | :--- | :--- | :---: | :---: | :---: |
| 1 | `*` | `B` (vacía) | **ACEPTADA** | 5 | `qf` |
| 2 | `*111` | `B` (vacía) | **ACEPTADA** | 11 | `qf` |
| 3 | `11*` | `B` (vacía) | **ACEPTADA** | 9 | `qf` |
| 4 | `1*1` | `1` | **ACEPTADA** | 14 | `qf` |
| 5 | `11*111` | `111111` | **ACEPTADA** | 33 | `qf` |
| 6 | `111*11` | `111111` | **ACEPTADA** | 36 | `qf` |
| 7 | `λ` (vacía) *(mal formada)* | `B` (vacía) | **RECHAZADA** | 0 | `q0` |
| 8 | `111` *(mal formada)* | `B` (vacía) | **RECHAZADA** | 3 | `q0` |
| 9 | `11*1*1` *(mal formada)* | `B` (vacía) | **RECHAZADA** | 4 | `q1` |
| 10 | `**` *(mal formada)* | `B` (vacía) | **RECHAZADA** | 1 | `q1` |
| 11 | `*1*` *(mal formada)* | `B` (vacía) | **RECHAZADA** | 2 | `q1` |

#### Descripciones instantáneas — Entrada válida (`11*111`)

```text
C1: q0 11*111 | C2: q0 B | C3: q0 B
⊢ C1: 1 q0 1*111 | C2: q0 B | C3: q0 B
⊢ C1: 11 q0 *111 | C2: q0 B | C3: q0 B
⊢ C1: 11* q1 111 | C2: q1 B | C3: q1 B
⊢ C1: 11*1 q1 11 | C2: 1 q1 B | C3: q1 B
⊢ C1: 11*11 q1 1 | C2: 11 q1 B | C3: q1 B
⊢ C1: 11*111 q1 B | C2: 111 q1 B | C3: q1 B
⊢ C1: 11*11 q2 1 | C2: 11 q2 1 | C3: q2 B
⊢ C1: 11*1 q2 11 | C2: 1 q2 11 | C3: q2 B
⊢ C1: 11* q2 111 | C2: q2 111 | C3: q2 B
⊢ C1: 11 q2 *111 | C2: q2 B111 | C3: q2 B
⊢ C1: 1 q2 1*111 | C2: q2 B111 | C3: q2 B
⊢ C1: q2 11*111 | C2: q2 B111 | C3: q2 B
⊢ C1: q2 B11*111 | C2: q2 B111 | C3: q2 B
⊢ C1: q3 11*111 | C2: q3 111 | C3: q3 B
⊢ C1: 1 q4 1*111 | C2: q4 111 | C3: q4 B
⊢ C1: 1 q4 1*111 | C2: 1 q4 11 | C3: 1 q4 B
⊢ C1: 1 q4 1*111 | C2: 11 q4 1 | C3: 11 q4 B
⊢ C1: 1 q4 1*111 | C2: 111 q4 B | C3: 111 q4 B
⊢ C1: 1 q5 1*111 | C2: 11 q5 1 | C3: 111 q5 B
⊢ C1: 1 q5 1*111 | C2: 1 q5 11 | C3: 111 q5 B
⊢ C1: 1 q5 1*111 | C2: q5 111 | C3: 111 q5 B
⊢ C1: 1 q5 1*111 | C2: q5 B111 | C3: 111 q5 B
⊢ C1: 1 q3 1*111 | C2: q3 111 | C3: 111 q3 B
⊢ C1: 11 q4 *111 | C2: q4 111 | C3: 111 q4 B
⊢ C1: 11 q4 *111 | C2: 1 q4 11 | C3: 1111 q4 B
⊢ C1: 11 q4 *111 | C2: 11 q4 1 | C3: 11111 q4 B
⊢ C1: 11 q4 *111 | C2: 111 q4 B | C3: 111111 q4 B
⊢ C1: 11 q5 *111 | C2: 11 q5 1 | C3: 111111 q5 B
⊢ C1: 11 q5 *111 | C2: 1 q5 11 | C3: 111111 q5 B
⊢ C1: 11 q5 *111 | C2: q5 111 | C3: 111111 q5 B
⊢ C1: 11 q5 *111 | C2: q5 B111 | C3: 111111 q5 B
⊢ C1: 11 q3 *111 | C2: q3 111 | C3: 111111 q3 B
⊢ C1: 11 qf *111 | C2: qf 111 | C3: 111111 qf B
```
*Resultado:* **`ACEPTADA`** en **33** pasos (estado final `qf`, cinta final `111111`).

#### Descripciones instantáneas — Entrada rechazada / mal formada (`11*1*1`)

```text
C1: q0 11*1*1 | C2: q0 B | C3: q0 B
⊢ C1: 1 q0 1*1*1 | C2: q0 B | C3: q0 B
⊢ C1: 11 q0 *1*1 | C2: q0 B | C3: q0 B
⊢ C1: 11* q1 1*1 | C2: q1 B | C3: q1 B
⊢ C1: 11*1 q1 *1 | C2: 1 q1 B | C3: q1 B
```
*Resultado:* **`RECHAZADA`** en **4** pasos (estado final `q1`, cinta final `B` (vacía)).

### Ej. 408 — Multicinta (2 cintas): {aⁱ b aⁱ | i ≥ 0}

- **Archivo JFLAP:** [`automatas/practica8/ej408_multicinta_aibai.jff`](../../automatas/practica8/ej408_multicinta_aibai.jff)
- **Idea del procedimiento:** MT de 2 cintas. En q0 copia en C2 todas las 'a' previas a 'b' de C1. Al leer 'b' en C1, avanza C1 a la derecha, retrocede C2 una celda a la izquierda y pasa a q1. En q1 compara cada 'a' posterior a 'b' en C1 con cada 'a' almacenada en C2 (de derecha a izquierda) y acepta en q2 solo si ambas cintas leen B simultáneamente.
- **Tupla formal:** $M_{408} = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ (2 cintas) donde:
  - $Q = {q0, q1, q2}$
  - $\Sigma = {a, b}$
  - $\Gamma = {a, b, B}$
  - $q_0 = \text{q0}$, $B = \text{B}$ ($B \in \Gamma \setminus \Sigma$)
  - $F = {q2}$
- **Uso del movimiento `S`:** Usa (S, S) solo al entrar al estado final sin salidas q2. Puede reemplazarse por (R, R) sin alterar la decisión ni el lenguaje reconocido (o mediante estado auxiliar R→L).
- **Detención y jerarquía:** **Sí se detiene con toda entrada.** Recursivo (decidible en tiempo lineal O(n) con 2 cintas).

#### Tabla de transición $\delta$

| Estado | Lectura (C1, C2) | Escritura (C1, C2) | Mov. (C1, C2) | Estado sig. |
| :--- | :---: | :---: | :---: | :---: |
| → `q0` | `(a, B)` | `(a, a)` | `(R, R)` | `q0` |
| → `q0` | `(b, B)` | `(b, B)` | `(R, L)` | `q1` |
| `q1` | `(a, a)` | `(a, a)` | `(R, L)` | `q1` |
| `q1` | `(B, B)` | `(B, B)` | `(S, S)` | * `q2` |

#### Pruebas verificadas (≥ 5 aceptadas y ≥ 5 rechazadas, incluidos casos límite)

| # | Cadena de entrada | Resultado JFLAP / Simulador | Pasos | Estado final | Cinta final |
| :---: | :--- | :---: | :---: | :---: | :--- |
| 1 | `b` | **ACEPTADA** | 2 | `q2` | `b` |
| 2 | `aba` | **ACEPTADA** | 4 | `q2` | `aba` |
| 3 | `aabaa` | **ACEPTADA** | 6 | `q2` | `aabaa` |
| 4 | `aaabaaa` | **ACEPTADA** | 8 | `q2` | `aaabaaa` |
| 5 | `aaaabaaaa` | **ACEPTADA** | 10 | `q2` | `aaaabaaaa` |
| 6 | `λ` (vacía) | **RECHAZADA** | 0 | `q0` | `B` (vacía) |
| 7 | `a` | **RECHAZADA** | 1 | `q0` | `a` |
| 8 | `ab` | **RECHAZADA** | 2 | `q1` | `ab` |
| 9 | `aabaaa` | **RECHAZADA** | 5 | `q1` | `aabaaa` |
| 10 | `aaaba` | **RECHAZADA** | 5 | `q1` | `aaaba` |
| 11 | `abab` | **RECHAZADA** | 3 | `q1` | `abab` |

#### Descripciones instantáneas — Cadena aceptada (`aabaa`)

```text
C1: q0 aabaa | C2: q0 B
⊢ C1: a q0 abaa | C2: a q0 B
⊢ C1: aa q0 baa | C2: aa q0 B
⊢ C1: aab q1 aa | C2: a q1 a
⊢ C1: aaba q1 a | C2: q1 aa
⊢ C1: aabaa q1 B | C2: q1 Baa
⊢ C1: aabaa q2 B | C2: q2 Baa
```
*Resultado:* **`ACEPTADA`** en **6** pasos (estado final `q2`, cinta final `aabaa`).

#### Descripciones instantáneas — Cadena rechazada (`aabaaa`)

```text
C1: q0 aabaaa | C2: q0 B
⊢ C1: a q0 abaaa | C2: a q0 B
⊢ C1: aa q0 baaa | C2: aa q0 B
⊢ C1: aab q1 aaa | C2: a q1 a
⊢ C1: aaba q1 aa | C2: q1 aa
⊢ C1: aabaa q1 a | C2: q1 Baa
```
*Resultado:* **`RECHAZADA`** en **5** pasos (estado final `q1`, cinta final `aabaaa`).

---

## Conclusiones del Ejercicio 1

1. **Decidibilidad y recursividad:** Las 5 máquinas reconocedoras de lenguajes (393, 394, 395, 406 y 408) se detienen en un número finito de pasos para **toda** cadena de entrada (tanto aceptadas como rechazadas), por lo que los lenguajes que reconocen no solo son recursivamente enumerables, sino **recursivos (decidibles)**.
2. **Cómputo de funciones y expansión bilateral:** Las máquinas transductoras (396–401, 404, 405 y 407) muestran cómo el desplazamiento hacia la izquierda en propagaciones de acarreo (Ej. 396 `0 → 100`, Ej. 399 `11111 → 101`) requiere que la cinta crezca dinámicamente en ambas direcciones.
3. **Enumeradores no terminantes:** Los ejercicios 402 y 403 ilustran la diferencia esencial entre una máquina que decide y un enumerador que nunca se detiene: el límite de pasos permite inspeccionar sus primeras cadenas y reportar `INCONCLUSO` en lugar de un falso rechazo.
4. **Ventaja de las máquinas multicinta:** En los ejercicios 407 (3 cintas) y 408 (2 cintas), disponer de cintas auxiliares reduce drásticamente el número de estados y simplifica la lógica de multiplicación y comparación lineal $O(n)$, conservando exactamente el mismo poder computacional que una MT de una cinta (Hopcroft et al., 2007, teorema 8.9).

## Referencias (Formato APA 7.ª edición)

- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed., cap. 8). Pearson Educación.
- Linz, P. (2017). *An introduction to formal languages and automata* (6.ª ed.). Jones & Bartlett Learning.
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package*. Jones & Bartlett Publishers.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed.). Cengage Learning.
- Turing, A. M. (1936). On computable numbers, with an application to the Entscheidungsproblem. *Proceedings of the London Mathematical Society*, *s2-42*(1), 230–265. https://doi.org/10.1112/plms/s2-42.1.230
