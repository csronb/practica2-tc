# Ejercicio 1. Implementación de Autómatas de Pila en JFLAP (Anexo 1 y Lista 5, Ej. 345–361)

En este documento se presenta el diseño formal, la captura en formato `.jff` compatible con **JFLAP 7.1** (`<type>pda</type>`), las pruebas de pertenencia y las trazas paso a paso (cadena aceptada y cadena rechazada) para el ejemplo del **Anexo 1** y **toda la sección *Autómatas con Pila* de la 5.ª Lista de Problemas y Ejercicios (Ejercicios 345 a 361)**.

> **Convención JFLAP 7.1:** En JFLAP el símbolo inicial de pila por defecto es `Z` y la pila se escribe con el **tope a la izquierda** (en una regla `lee, desapila / apila`, el carácter más a la izquierda de `apila` queda en el tope). En los ejercicios 355 y 356 de la Lista 5 el marcador inicial $\alpha_0$ se representa mediante `Z` dentro de los `.jff` para que se ejecuten directamente en JFLAP 7.1; en la documentación y en `tests/test_practica6.py` se verifica además la equivalencia con el símbolo explícito `α0`. Cuando una operación o lectura es vacía se emplea `λ` (`<read/>`, `<pop/>`, `<push/>` en XML).

## Índice de Autómatas Generados (`.jff`)

| Ejercicio | Archivo `.jff` | Lenguaje | Criterio de aceptación | Demo aceptada | Demo rechazada |
| :--- | :--- | :--- | :--- | :---: | :---: |
| **Anexo 1 / 2** | [`anexo1_anbn.jff`](../../automatas/practica6/anexo1_anbn.jff) | `L = {a^n b^n | n ≥ 1}` | Estado final (F = {q2}) | `aabb` | `aab` |
| **Ej. 345 (y 352)** | [`ej345_0n1n.jff`](../../automatas/practica6/ej345_0n1n.jff) | `L = {0^n 1^n : n ∈ N}` | Estado final (F = {q2}) | `0011` | `00111` |
| **Ej. 346 (y 353, 354)** | [`ej346_aibjck.jff`](../../automatas/practica6/ej346_aibjck.jff) | `L = {a^i b^j c^k : i = j ó j = k}` | Estado final (F = {q3, q7}) | `aabbcc` | `aaabbc` |
| **Ej. 347** | [`ej347_doble_ceros_que_unos.jff`](../../automatas/practica6/ej347_doble_ceros_que_unos.jff) | `L = {w ∈ {0,1}* : |w|_0 = 2|w|_1}` | Estado final (F = {qf}) | `010100` | `0011` |
| **Ej. 348** | [`ej348_prefijos_ceros_ge_unos.jff`](../../automatas/practica6/ej348_prefijos_ceros_ge_unos.jff) | `L = {w ∈ {0,1}* : ∀k, |π_k|_0 ≥ |π_k|_1}` | Estado final (F = {q0}) | `001011` | `011` |
| **Ej. 349** | [`ej349_anbmcnm.jff`](../../automatas/practica6/ej349_anbmcnm.jff) | `L = {a^n b^m c^{n+m} : n, m ∈ N}` | Estado final (F = {q3}) | `aabccc` | `aabcc` |
| **Ej. 350** | [`ej350_w1w2_no_reversa.jff`](../../automatas/practica6/ej350_w1w2_no_reversa.jff) | `L = {ω1 ω2 ∈ {a,b}* : |ω1| = |ω2| ∧ ω1 ≠ ω2'}` | Estado final (F = {q3}) | `abab` | `abba` |
| **Ej. 351** | [`ej351_ab_abn_b_ban.jff`](../../automatas/practica6/ej351_ab_abn_b_ban.jff) | `L = {ab(ab)^n b(ba)^n : n ∈ N}` | Estado final (F = {q6}) | `ababbba` | `ababba` |
| **Ej. 355 (Fig. 1)** | [`ej355_pila_vacia.jff`](../../automatas/practica6/ej355_pila_vacia.jff) | `N(P) dado por Figura 1 (ω = 1011)` | Pila vacía (F = ∅) | `0110` | `1011` |
| **Ej. 355 (Equiv. R)** | [`ej355_R_estado_final.jff`](../../automatas/practica6/ej355_R_estado_final.jff) | `L(R) = N(P) de Figura 1` | Estado final (F = {F}) | `0110` | `1011` |
| **Ej. 356 (Fig. 2)** | [`ej356_pila_vacia.jff`](../../automatas/practica6/ej356_pila_vacia.jff) | `N(P) dado por Figura 2 (ω = 0010001)` | Pila vacía (F = ∅) | `0010001` | `01` |
| **Ej. 356 (Equiv. R)** | [`ej356_R_estado_final.jff`](../../automatas/practica6/ej356_R_estado_final.jff) | `L(R) = N(P) de Figura 2` | Estado final (F = {F}) | `0010001` | `01` |
| **Ej. 357** | [`ej357_anbman_pila_vacia.jff`](../../automatas/practica6/ej357_anbman_pila_vacia.jff) | `L = {a^n b^m a^n : m, n ≥ 1}` | Pila vacía (F = ∅) | `aabbaa` | `aaba` |
| **Ej. 358** | [`ej358_anb2n_pila_vacia.jff`](../../automatas/practica6/ej358_anb2n_pila_vacia.jff) | `L = {a^n b^{2n} : n ≥ 1}` | Pila vacía (F = ∅) | `aabbbb` | `aabb` |
| **Ej. 359** | [`ej359_ambmcn_pila_vacia.jff`](../../automatas/practica6/ej359_ambmcn_pila_vacia.jff) | `L = {a^m b^m c^n : m, n ≥ 1}` | Pila vacía (F = ∅) | `aabbccc` | `aabcc` |
| **Ej. 360** | [`ej360_anbman_estado_final.jff`](../../automatas/practica6/ej360_anbman_estado_final.jff) | `L = {a^n b^m a^n : m, n ≥ 1}` | Estado final (F = {q4}) | `aabbaa` | `abaa` |
| **Ej. 361(b)** | [`ej361b_ambn_pila_vacia.jff`](../../automatas/practica6/ej361b_ambn_pila_vacia.jff) | `L = {a^m b^n : n < m}` | Pila vacía (F = ∅) | `aaabb` | `aabb` |
| **Ej. 361(c)** | [`ej361c_ambn_estado_final.jff`](../../automatas/practica6/ej361c_ambn_estado_final.jff) | `L = {a^m b^n : n < m}` | Estado final (F = {q3}) | `aaabb` | `aabb` |

## Evidencias Visuales de los Autómatas de Pila

![Autómatas de Pila por Estado Final — Lista 5 (Ej. 345–351)](../../evidencias/practica6/02_lista5_estado_final_345_a_351.svg)

![Autómatas de Pila por Pila Vacía y Estado Final — Lista 5 (Ej. 355–361)](../../evidencias/practica6/03_lista5_pila_vacia_355_a_361.svg)

---

## Diseño Formal, Transiciones y Trazas Paso a Paso por Autómata

### Anexo 1: L = {a^n b^n | n ≥ 1} (`Anexo 1 / 2`)

- **Archivo JFLAP:** [`automatas/practica6/anexo1_anbn.jff`](../../automatas/practica6/anexo1_anbn.jff)
- **Lenguaje:** `L = {a^n b^n | n ≥ 1}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, Y\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q2}$
  - **Criterio de aceptación:** Estado final (F = {q2})
- **Notas de diseño:** Ejemplo base del Anexo 1 y Anexo 2 de la Práctica 6 (Z representa el fondo X).
- **Cadenas aceptadas probadas:** `ab`, `aabb`, `aaabbb`, `aaaaaaabbbbbbb`
- **Cadenas rechazadas probadas:** `λ`, `a`, `b`, `aab`, `abb`, `aba`, `ba`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `YZ` | `q0` |
| `q0` | `a` | `Y` | `YY` | `q0` |
| `q0` | `b` | `Y` | `λ` | `q1` |
| `q1` | `b` | `Y` | `λ` | `q1` |
| `q1` | `λ` | `Z` | `Z` | `q2` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aabb` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q2' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabb` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `abb` | `Y` | `YZ` | `a, Z / YZ` · push(Y) sobre Z |
| 2 | `q0` | `bb` | `Y` | `YYZ` | `a, Y / YY` · push(Y) sobre Y |
| 3 | `q1` | `b` | `Y` | `YZ` | `b, Y / λ` · pop(Y) |
| 4 | `q1` | `λ` | `Z` | `Z` | `b, Y / λ` · pop(Y) |
| 5 | `q2` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aab` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero 'q1' no es un estado de aceptación (F = {q2}).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aab` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `ab` | `Y` | `YZ` | `a, Z / YZ` · push(Y) sobre Z |
| 2 | `q0` | `b` | `Y` | `YYZ` | `a, Y / YY` · push(Y) sobre Y |
| 3 | `q1` | `λ` | `Y` | `YZ` | `b, Y / λ` · pop(Y) |

---

### Ej. 345: L = {0^n 1^n : n ∈ N} (`Ej. 345 (y 352)`)

- **Archivo JFLAP:** [`automatas/practica6/ej345_0n1n.jff`](../../automatas/practica6/ej345_0n1n.jff)
- **Lenguaje:** `L = {0^n 1^n : n ∈ N}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2\}$
  - $\Sigma = \{0, 1\}$
  - $\Gamma = \{Z, 0\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q2}$
  - **Criterio de aceptación:** Estado final (F = {q2})
- **Notas de diseño:** Incluye el caso de descripciones instantáneas del Ejercicio 352 (ω = 00111).
- **Cadenas aceptadas probadas:** `λ`, `01`, `0011`, `000111`
- **Cadenas rechazadas probadas:** `0`, `1`, `00111`, `001`, `10`, `0101`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `0` | `Z` | `0Z` | `q0` |
| `q0` | `0` | `0` | `00` | `q0` |
| `q0` | `1` | `0` | `λ` | `q1` |
| `q0` | `λ` | `Z` | `Z` | `q2` |
| `q1` | `1` | `0` | `λ` | `q1` |
| `q1` | `λ` | `Z` | `Z` | `q2` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `0011` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q2' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `0011` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `011` | `0` | `0Z` | `0, Z / 0Z` · push(0) sobre Z |
| 2 | `q0` | `11` | `0` | `00Z` | `0, 0 / 00` · push(0) sobre 0 |
| 3 | `q1` | `1` | `0` | `0Z` | `1, 0 / λ` · pop(0) |
| 4 | `q1` | `λ` | `Z` | `Z` | `1, 0 / λ` · pop(0) |
| 5 | `q2` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `00111` — Resultado: **RECHAZADA** (RECHAZADA: la rama se bloqueó en estado 'q2' con entrada pendiente '1' y pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `00111` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `0111` | `0` | `0Z` | `0, Z / 0Z` · push(0) sobre Z |
| 2 | `q0` | `111` | `0` | `00Z` | `0, 0 / 00` · push(0) sobre 0 |
| 3 | `q1` | `11` | `0` | `0Z` | `1, 0 / λ` · pop(0) |
| 4 | `q1` | `1` | `Z` | `Z` | `1, 0 / λ` · pop(0) |
| 5 | `q2` | `1` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

---

### Ej. 346: L = {a^i b^j c^k : i = j ó j = k} (`Ej. 346 (y 353, 354)`)

- **Archivo JFLAP:** [`automatas/practica6/ej346_aibjck.jff`](../../automatas/practica6/ej346_aibjck.jff)
- **Lenguaje:** `L = {a^i b^j c^k : i = j ó j = k}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3, q4, q5, q6, q7\}$
  - $\Sigma = \{a, b, c\}$
  - $\Gamma = \{Z, A, B\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q3, q7}$
  - **Criterio de aceptación:** Estado final (F = {q3, q7})
- **Notas de diseño:** PDA no determinista con dos ramas; cubre Ej. 353 (aabbcc) y Ej. 354 (aaabbc).
- **Cadenas aceptadas probadas:** `λ`, `ab`, `bc`, `aabbcc`, `aabbc`, `abbcc`, `aaa`, `ccc`
- **Cadenas rechazadas probadas:** `b`, `aaabbc`, `aabcc`, `abbc`, `ba`, `cba`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `λ` | `Z` | `Z` | `q1` |
| `q1` | `a` | `Z` | `AZ` | `q1` |
| `q1` | `a` | `A` | `AA` | `q1` |
| `q1` | `λ` | `Z` | `Z` | `q2` |
| `q1` | `λ` | `A` | `A` | `q2` |
| `q2` | `b` | `A` | `λ` | `q2` |
| `q2` | `λ` | `Z` | `Z` | `q3` |
| `q3` | `c` | `Z` | `Z` | `q3` |
| `q0` | `λ` | `Z` | `Z` | `q4` |
| `q4` | `a` | `Z` | `Z` | `q4` |
| `q4` | `λ` | `Z` | `Z` | `q5` |
| `q5` | `b` | `Z` | `BZ` | `q5` |
| `q5` | `b` | `B` | `BB` | `q5` |
| `q5` | `λ` | `Z` | `Z` | `q6` |
| `q5` | `λ` | `B` | `B` | `q6` |
| `q6` | `c` | `B` | `λ` | `q6` |
| `q6` | `λ` | `Z` | `Z` | `q7` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aabbcc` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q3' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabbcc` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `aabbcc` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |
| 2 | `q1` | `abbcc` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 3 | `q1` | `bbcc` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 4 | `q2` | `bbcc` | `A` | `AAZ` | `λ, A / A` · nop (mantiene A) |
| 5 | `q2` | `bcc` | `A` | `AZ` | `b, A / λ` · pop(A) |
| 6 | `q2` | `cc` | `Z` | `Z` | `b, A / λ` · pop(A) |
| 7 | `q3` | `cc` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |
| 8 | `q3` | `c` | `Z` | `Z` | `c, Z / Z` · nop (mantiene Z) |
| 9 | `q3` | `λ` | `Z` | `Z` | `c, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aaabbc` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero 'q6' no es un estado de aceptación (F = {q3, q7}).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aaabbc` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q4` | `aaabbc` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |
| 2 | `q4` | `aabbc` | `Z` | `Z` | `a, Z / Z` · nop (mantiene Z) |
| 3 | `q4` | `abbc` | `Z` | `Z` | `a, Z / Z` · nop (mantiene Z) |
| 4 | `q4` | `bbc` | `Z` | `Z` | `a, Z / Z` · nop (mantiene Z) |
| 5 | `q5` | `bbc` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |
| 6 | `q5` | `bc` | `B` | `BZ` | `b, Z / BZ` · push(B) sobre Z |
| 7 | `q5` | `c` | `B` | `BBZ` | `b, B / BB` · push(B) sobre B |
| 8 | `q6` | `c` | `B` | `BBZ` | `λ, B / B` · nop (mantiene B) |
| 9 | `q6` | `λ` | `B` | `BZ` | `c, B / λ` · pop(B) |

---

### Ej. 347: Doble de ceros que de unos (`Ej. 347`)

- **Archivo JFLAP:** [`automatas/practica6/ej347_doble_ceros_que_unos.jff`](../../automatas/practica6/ej347_doble_ceros_que_unos.jff)
- **Lenguaje:** `L = {w ∈ {0,1}* : |w|_0 = 2|w|_1}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, qf\}$
  - $\Sigma = \{0, 1\}$
  - $\Gamma = \{Z, C, U\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {qf}$
  - **Criterio de aceptación:** Estado final (F = {qf})
- **Notas de diseño:** Cada 0 aporta +1 (C) y cada 1 aporta -2 (UU) usando estado auxiliar q1.
- **Cadenas aceptadas probadas:** `λ`, `001`, `010`, `100`, `010100`, `110000`, `000011`
- **Cadenas rechazadas probadas:** `0`, `1`, `01`, `10`, `0001`, `0011`, `011`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `0` | `Z` | `CZ` | `q0` |
| `q0` | `0` | `C` | `CC` | `q0` |
| `q0` | `0` | `U` | `λ` | `q0` |
| `q0` | `1` | `Z` | `UUZ` | `q0` |
| `q0` | `1` | `U` | `UUU` | `q0` |
| `q0` | `1` | `C` | `λ` | `q1` |
| `q1` | `λ` | `C` | `λ` | `q0` |
| `q1` | `λ` | `Z` | `UZ` | `q0` |
| `q0` | `λ` | `Z` | `Z` | `qf` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `010100` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'qf' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `010100` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `10100` | `C` | `CZ` | `0, Z / CZ` · push(C) sobre Z |
| 2 | `q1` | `0100` | `Z` | `Z` | `1, C / λ` · pop(C) |
| 3 | `q0` | `0100` | `U` | `UZ` | `λ, Z / UZ` · push(U) sobre Z |
| 4 | `q0` | `100` | `Z` | `Z` | `0, U / λ` · pop(U) |
| 5 | `q0` | `00` | `U` | `UUZ` | `1, Z / UUZ` · push(UU) sobre Z |
| 6 | `q0` | `0` | `U` | `UZ` | `0, U / λ` · pop(U) |
| 7 | `q0` | `λ` | `Z` | `Z` | `0, U / λ` · pop(U) |
| 8 | `qf` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `0011` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero 'q0' no es un estado de aceptación (F = {qf}).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `0011` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `011` | `C` | `CZ` | `0, Z / CZ` · push(C) sobre Z |
| 2 | `q0` | `11` | `C` | `CCZ` | `0, C / CC` · push(C) sobre C |
| 3 | `q1` | `1` | `C` | `CZ` | `1, C / λ` · pop(C) |
| 4 | `q0` | `1` | `Z` | `Z` | `λ, C / λ` · pop(C) |
| 5 | `q0` | `λ` | `U` | `UUZ` | `1, Z / UUZ` · push(UU) sobre Z |

---

### Ej. 348: Prefijos con #0 ≥ #1 (`Ej. 348`)

- **Archivo JFLAP:** [`automatas/practica6/ej348_prefijos_ceros_ge_unos.jff`](../../automatas/practica6/ej348_prefijos_ceros_ge_unos.jff)
- **Lenguaje:** `L = {w ∈ {0,1}* : ∀k, |π_k|_0 ≥ |π_k|_1}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0\}$
  - $\Sigma = \{0, 1\}$
  - $\Gamma = \{Z, 0\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q0}$
  - **Criterio de aceptación:** Estado final (F = {q0})
- **Notas de diseño:** Bloquea de inmediato cualquier prefijo donde un 1 no tenga un 0 previo disponible.
- **Cadenas aceptadas probadas:** `λ`, `0`, `00`, `01`, `0011`, `0101`, `001011`
- **Cadenas rechazadas probadas:** `1`, `011`, `00111`, `10`, `010110`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `0` | `Z` | `0Z` | `q0` |
| `q0` | `0` | `0` | `00` | `q0` |
| `q0` | `1` | `0` | `λ` | `q0` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `001011` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q0' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `001011` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `01011` | `0` | `0Z` | `0, Z / 0Z` · push(0) sobre Z |
| 2 | `q0` | `1011` | `0` | `00Z` | `0, 0 / 00` · push(0) sobre 0 |
| 3 | `q0` | `011` | `0` | `0Z` | `1, 0 / λ` · pop(0) |
| 4 | `q0` | `11` | `0` | `00Z` | `0, 0 / 00` · push(0) sobre 0 |
| 5 | `q0` | `1` | `0` | `0Z` | `1, 0 / λ` · pop(0) |
| 6 | `q0` | `λ` | `Z` | `Z` | `1, 0 / λ` · pop(0) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `011` — Resultado: **RECHAZADA** (RECHAZADA: la rama se bloqueó en estado 'q0' con entrada pendiente '1' y pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `011` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `11` | `0` | `0Z` | `0, Z / 0Z` · push(0) sobre Z |
| 2 | `q0` | `1` | `Z` | `Z` | `1, 0 / λ` · pop(0) |

---

### Ej. 349: L = {a^n b^m c^{n+m} : n, m ∈ N} (`Ej. 349`)

- **Archivo JFLAP:** [`automatas/practica6/ej349_anbmcnm.jff`](../../automatas/practica6/ej349_anbmcnm.jff)
- **Lenguaje:** `L = {a^n b^m c^{n+m} : n, m ∈ N}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3\}$
  - $\Sigma = \{a, b, c\}$
  - $\Gamma = \{Z, X\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q3}$
  - **Criterio de aceptación:** Estado final (F = {q3})
- **Notas de diseño:** Apila una marca X por cada a y por cada b; desapila una X por cada c.
- **Cadenas aceptadas probadas:** `λ`, `ac`, `bc`, `abcc`, `aabccc`, `aabbcccc`
- **Cadenas rechazadas probadas:** `a`, `b`, `c`, `ab`, `abc`, `aabcc`, `bac`, `abccc`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `XZ` | `q0` |
| `q0` | `a` | `X` | `XX` | `q0` |
| `q0` | `λ` | `Z` | `Z` | `q1` |
| `q0` | `λ` | `X` | `X` | `q1` |
| `q1` | `b` | `Z` | `XZ` | `q1` |
| `q1` | `b` | `X` | `XX` | `q1` |
| `q1` | `λ` | `Z` | `Z` | `q2` |
| `q1` | `λ` | `X` | `X` | `q2` |
| `q2` | `c` | `X` | `λ` | `q2` |
| `q2` | `λ` | `Z` | `Z` | `q3` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aabccc` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q3' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabccc` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `abccc` | `X` | `XZ` | `a, Z / XZ` · push(X) sobre Z |
| 2 | `q0` | `bccc` | `X` | `XXZ` | `a, X / XX` · push(X) sobre X |
| 3 | `q1` | `bccc` | `X` | `XXZ` | `λ, X / X` · nop (mantiene X) |
| 4 | `q1` | `ccc` | `X` | `XXXZ` | `b, X / XX` · push(X) sobre X |
| 5 | `q2` | `ccc` | `X` | `XXXZ` | `λ, X / X` · nop (mantiene X) |
| 6 | `q2` | `cc` | `X` | `XXZ` | `c, X / λ` · pop(X) |
| 7 | `q2` | `c` | `X` | `XZ` | `c, X / λ` · pop(X) |
| 8 | `q2` | `λ` | `Z` | `Z` | `c, X / λ` · pop(X) |
| 9 | `q3` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aabcc` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero 'q2' no es un estado de aceptación (F = {q3}).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabcc` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `abcc` | `X` | `XZ` | `a, Z / XZ` · push(X) sobre Z |
| 2 | `q0` | `bcc` | `X` | `XXZ` | `a, X / XX` · push(X) sobre X |
| 3 | `q1` | `bcc` | `X` | `XXZ` | `λ, X / X` · nop (mantiene X) |
| 4 | `q1` | `cc` | `X` | `XXXZ` | `b, X / XX` · push(X) sobre X |
| 5 | `q2` | `cc` | `X` | `XXXZ` | `λ, X / X` · nop (mantiene X) |
| 6 | `q2` | `c` | `X` | `XXZ` | `c, X / λ` · pop(X) |
| 7 | `q2` | `λ` | `X` | `XZ` | `c, X / λ` · pop(X) |

---

### Ej. 350: L = {ω1ω2 : |ω1|=|ω2|, ω1 ≠ ω2'} (`Ej. 350`)

- **Archivo JFLAP:** [`automatas/practica6/ej350_w1w2_no_reversa.jff`](../../automatas/practica6/ej350_w1w2_no_reversa.jff)
- **Lenguaje:** `L = {ω1 ω2 ∈ {a,b}* : |ω1| = |ω2| ∧ ω1 ≠ ω2'}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, a, b\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q3}$
  - **Criterio de aceptación:** Estado final (F = {q3})
- **Notas de diseño:** No determinista: adivina el punto medio y exige al menos una discrepancia entre ω1 y ω2'.
- **Cadenas aceptadas probadas:** `ab`, `ba`, `aabb`, `abab`, `aaab`, `baba`
- **Cadenas rechazadas probadas:** `λ`, `a`, `aa`, `bb`, `abba`, `baab`, `aba`, `aaaa`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `aZ` | `q0` |
| `q0` | `b` | `Z` | `bZ` | `q0` |
| `q0` | `a` | `a` | `aa` | `q0` |
| `q0` | `a` | `b` | `ab` | `q0` |
| `q0` | `b` | `a` | `ba` | `q0` |
| `q0` | `b` | `b` | `bb` | `q0` |
| `q0` | `λ` | `a` | `a` | `q1` |
| `q0` | `λ` | `b` | `b` | `q1` |
| `q1` | `a` | `a` | `λ` | `q1` |
| `q1` | `b` | `b` | `λ` | `q1` |
| `q1` | `a` | `b` | `λ` | `q2` |
| `q1` | `b` | `a` | `λ` | `q2` |
| `q2` | `a` | `a` | `λ` | `q2` |
| `q2` | `a` | `b` | `λ` | `q2` |
| `q2` | `b` | `a` | `λ` | `q2` |
| `q2` | `b` | `b` | `λ` | `q2` |
| `q2` | `λ` | `Z` | `Z` | `q3` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `abab` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q3' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `abab` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `bab` | `a` | `aZ` | `a, Z / aZ` · push(a) sobre Z |
| 2 | `q0` | `ab` | `b` | `baZ` | `b, a / ba` · push(b) sobre a |
| 3 | `q1` | `ab` | `b` | `baZ` | `λ, b / b` · nop (mantiene b) |
| 4 | `q2` | `b` | `a` | `aZ` | `a, b / λ` · pop(b) |
| 5 | `q2` | `λ` | `Z` | `Z` | `b, a / λ` · pop(a) |
| 6 | `q3` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `abba` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero 'q1' no es un estado de aceptación (F = {q3}).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `abba` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q0` | `bba` | `a` | `aZ` | `a, Z / aZ` · push(a) sobre Z |
| 2 | `q0` | `ba` | `b` | `baZ` | `b, a / ba` · push(b) sobre a |
| 3 | `q1` | `ba` | `b` | `baZ` | `λ, b / b` · nop (mantiene b) |
| 4 | `q1` | `a` | `a` | `aZ` | `b, b / λ` · pop(b) |
| 5 | `q1` | `λ` | `Z` | `Z` | `a, a / λ` · pop(a) |

---

### Ej. 351: L = {ab(ab)^n b(ba)^n : n ∈ N} (`Ej. 351`)

- **Archivo JFLAP:** [`automatas/practica6/ej351_ab_abn_b_ban.jff`](../../automatas/practica6/ej351_ab_abn_b_ban.jff)
- **Lenguaje:** `L = {ab(ab)^n b(ba)^n : n ∈ N}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3, q4, q5, q6\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, P\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q6}$
  - **Criterio de aceptación:** Estado final (F = {q6})
- **Notas de diseño:** Lee ab obligatorio, apila P por cada bloque ab, lee b central y desapila P por cada ba.
- **Cadenas aceptadas probadas:** `abb`, `ababbba`, `abababbbaba`, `ababababbbababa`
- **Cadenas rechazadas probadas:** `λ`, `ab`, `abbb`, `ababba`, `ababbbaba`, `ababb`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `Z` | `q1` |
| `q1` | `b` | `Z` | `Z` | `q2` |
| `q2` | `a` | `Z` | `Z` | `q3` |
| `q2` | `a` | `P` | `P` | `q3` |
| `q3` | `b` | `Z` | `PZ` | `q2` |
| `q3` | `b` | `P` | `PP` | `q2` |
| `q2` | `b` | `Z` | `Z` | `q4` |
| `q2` | `b` | `P` | `P` | `q4` |
| `q4` | `b` | `P` | `P` | `q5` |
| `q5` | `a` | `P` | `λ` | `q4` |
| `q4` | `λ` | `Z` | `Z` | `q6` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `ababbba` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q6' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `ababbba` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `babbba` | `Z` | `Z` | `a, Z / Z` · nop (mantiene Z) |
| 2 | `q2` | `abbba` | `Z` | `Z` | `b, Z / Z` · nop (mantiene Z) |
| 3 | `q3` | `bbba` | `Z` | `Z` | `a, Z / Z` · nop (mantiene Z) |
| 4 | `q2` | `bba` | `P` | `PZ` | `b, Z / PZ` · push(P) sobre Z |
| 5 | `q4` | `ba` | `P` | `PZ` | `b, P / P` · nop (mantiene P) |
| 6 | `q5` | `a` | `P` | `PZ` | `b, P / P` · nop (mantiene P) |
| 7 | `q4` | `λ` | `Z` | `Z` | `a, P / λ` · pop(P) |
| 8 | `q6` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `ababba` — Resultado: **RECHAZADA** (RECHAZADA: la rama se bloqueó en estado 'q4' con entrada pendiente 'a' y pila PZ.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `ababba` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `babba` | `Z` | `Z` | `a, Z / Z` · nop (mantiene Z) |
| 2 | `q2` | `abba` | `Z` | `Z` | `b, Z / Z` · nop (mantiene Z) |
| 3 | `q3` | `bba` | `Z` | `Z` | `a, Z / Z` · nop (mantiene Z) |
| 4 | `q2` | `ba` | `P` | `PZ` | `b, Z / PZ` · push(P) sobre Z |
| 5 | `q4` | `a` | `P` | `PZ` | `b, P / P` · nop (mantiene P) |

---

### Ej. 355: Autómata P de Figura 1 (pila vacía) (`Ej. 355 (Fig. 1)`)

- **Archivo JFLAP:** [`automatas/practica6/ej355_pila_vacia.jff`](../../automatas/practica6/ej355_pila_vacia.jff)
- **Lenguaje:** `N(P) dado por Figura 1 (ω = 1011)`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{A\}$
  - $\Sigma = \{0, 1\}$
  - $\Gamma = \{Z, 0, 1\}$
  - Estado inicial: $q_0 = \text{A}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = ∅$
  - **Criterio de aceptación:** Pila vacía (F = ∅)
- **Notas de diseño:** Representa exactamente la Figura 1 de Lista 5 (Z ≡ α0). ω = 1011 queda con pila 1 (rechazada).
- **Cadenas aceptadas probadas:** `000`, `111`, `0110`, `1001`, `10111`
- **Cadenas rechazadas probadas:** `λ`, `0`, `1`, `00`, `11`, `1011`, `0100`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `A` | `0` | `Z` | `00` | `A` |
| `A` | `1` | `Z` | `11` | `A` |
| `A` | `0` | `0` | `λ` | `A` |
| `A` | `0` | `1` | `0` | `A` |
| `A` | `1` | `0` | `1` | `A` |
| `A` | `1` | `1` | `λ` | `A` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `0110` — Resultado: **ACEPTADA** (ACEPTADA por pila vacía: se consumió toda la cadena y la pila quedó vacía (λ) en el estado 'A'.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `A` | `0110` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `110` | `0` | `00` | `0, Z / 00` · replace(Z → 00) |
| 2 | `A` | `10` | `1` | `10` | `1, 0 / 1` · replace(0 → 1) |
| 3 | `A` | `0` | `0` | `0` | `1, 1 / λ` · pop(1) |
| 4 | `A` | `λ` | `λ` | `λ` | `0, 0 / λ` · pop(0) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `1011` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero la pila no quedó vacía (contenido residual: 1).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `A` | `1011` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `011` | `1` | `11` | `1, Z / 11` · replace(Z → 11) |
| 2 | `A` | `11` | `0` | `01` | `0, 1 / 0` · replace(1 → 0) |
| 3 | `A` | `1` | `1` | `11` | `1, 0 / 1` · replace(0 → 1) |
| 4 | `A` | `λ` | `1` | `1` | `1, 1 / λ` · pop(1) |

---

### Ej. 355: Autómata R equivalente (estado final) (`Ej. 355 (Equiv. R)`)

- **Archivo JFLAP:** [`automatas/practica6/ej355_R_estado_final.jff`](../../automatas/practica6/ej355_R_estado_final.jff)
- **Lenguaje:** `L(R) = N(P) de Figura 1`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{S, A, F\}$
  - $\Sigma = \{0, 1\}$
  - $\Gamma = \{Z, X, 0, 1\}$
  - Estado inicial: $q_0 = \text{S}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {F}$
  - **Criterio de aceptación:** Estado final (F = {F})
- **Notas de diseño:** Construcción estándar N(P) → L(R) usando fondo protegido Z y marcador X ≡ α0.
- **Cadenas aceptadas probadas:** `000`, `111`, `0110`, `1001`, `10111`
- **Cadenas rechazadas probadas:** `λ`, `0`, `1`, `00`, `11`, `1011`, `0100`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `S` | `λ` | `Z` | `XZ` | `A` |
| `A` | `0` | `X` | `00` | `A` |
| `A` | `1` | `X` | `11` | `A` |
| `A` | `0` | `0` | `λ` | `A` |
| `A` | `0` | `1` | `0` | `A` |
| `A` | `1` | `0` | `1` | `A` |
| `A` | `1` | `1` | `λ` | `A` |
| `A` | `λ` | `Z` | `Z` | `F` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `0110` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'F' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `S` | `0110` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `0110` | `X` | `XZ` | `λ, Z / XZ` · push(X) sobre Z |
| 2 | `A` | `110` | `0` | `00Z` | `0, X / 00` · replace(X → 00) |
| 3 | `A` | `10` | `1` | `10Z` | `1, 0 / 1` · replace(0 → 1) |
| 4 | `A` | `0` | `0` | `0Z` | `1, 1 / λ` · pop(1) |
| 5 | `A` | `λ` | `Z` | `Z` | `0, 0 / λ` · pop(0) |
| 6 | `F` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `1011` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero 'A' no es un estado de aceptación (F = {F}).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `S` | `1011` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `1011` | `X` | `XZ` | `λ, Z / XZ` · push(X) sobre Z |
| 2 | `A` | `011` | `1` | `11Z` | `1, X / 11` · replace(X → 11) |
| 3 | `A` | `11` | `0` | `01Z` | `0, 1 / 0` · replace(1 → 0) |
| 4 | `A` | `1` | `1` | `11Z` | `1, 0 / 1` · replace(0 → 1) |
| 5 | `A` | `λ` | `1` | `1Z` | `1, 1 / λ` · pop(1) |

---

### Ej. 356: Autómata P de Figura 2 (pila vacía) (`Ej. 356 (Fig. 2)`)

- **Archivo JFLAP:** [`automatas/practica6/ej356_pila_vacia.jff`](../../automatas/practica6/ej356_pila_vacia.jff)
- **Lenguaje:** `N(P) dado por Figura 2 (ω = 0010001)`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{A, B\}$
  - $\Sigma = \{0, 1\}$
  - $\Gamma = \{Z, 0, 1\}$
  - Estado inicial: $q_0 = \text{A}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = ∅$
  - **Criterio de aceptación:** Pila vacía (F = ∅)
- **Notas de diseño:** Representa exactamente la Figura 2 de Lista 5 (Z ≡ α0). ω = 0010001 es aceptada por pila vacía.
- **Cadenas aceptadas probadas:** `00`, `11`, `10`, `0010`, `0010001`
- **Cadenas rechazadas probadas:** `λ`, `0`, `1`, `01`, `111`, `0001`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `A` | `0` | `Z` | `0` | `A` |
| `A` | `1` | `Z` | `1` | `A` |
| `A` | `0` | `0` | `λ` | `A` |
| `A` | `0` | `0` | `11` | `A` |
| `A` | `1` | `1` | `λ` | `A` |
| `A` | `1` | `1` | `00` | `B` |
| `A` | `0` | `1` | `λ` | `B` |
| `B` | `1` | `1` | `11` | `B` |
| `B` | `0` | `0` | `1` | `B` |
| `B` | `0` | `0` | `00` | `A` |
| `B` | `0` | `1` | `λ` | `A` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `0010001` — Resultado: **ACEPTADA** (ACEPTADA por pila vacía: se consumió toda la cadena y la pila quedó vacía (λ) en el estado 'A'.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `A` | `0010001` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `010001` | `0` | `0` | `0, Z / 0` · replace(Z → 0) |
| 2 | `A` | `10001` | `1` | `11` | `0, 0 / 11` · replace(0 → 11) |
| 3 | `B` | `0001` | `0` | `001` | `1, 1 / 00` · replace(1 → 00) |
| 4 | `B` | `001` | `1` | `101` | `0, 0 / 1` · replace(0 → 1) |
| 5 | `A` | `01` | `0` | `01` | `0, 1 / λ` · pop(1) |
| 6 | `A` | `1` | `1` | `1` | `0, 0 / λ` · pop(0) |
| 7 | `A` | `λ` | `λ` | `λ` | `1, 1 / λ` · pop(1) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `01` — Resultado: **RECHAZADA** (RECHAZADA: la rama se bloqueó en estado 'A' con entrada pendiente '1' y pila 0.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `A` | `01` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `1` | `0` | `0` | `0, Z / 0` · replace(Z → 0) |

---

### Ej. 356: Autómata R equivalente (estado final) (`Ej. 356 (Equiv. R)`)

- **Archivo JFLAP:** [`automatas/practica6/ej356_R_estado_final.jff`](../../automatas/practica6/ej356_R_estado_final.jff)
- **Lenguaje:** `L(R) = N(P) de Figura 2`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{S, A, B, F\}$
  - $\Sigma = \{0, 1\}$
  - $\Gamma = \{Z, X, 0, 1\}$
  - Estado inicial: $q_0 = \text{S}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {F}$
  - **Criterio de aceptación:** Estado final (F = {F})
- **Notas de diseño:** Construcción estándar N(P) → L(R) usando fondo protegido Z y marcador X ≡ α0.
- **Cadenas aceptadas probadas:** `00`, `11`, `10`, `0010`, `0010001`
- **Cadenas rechazadas probadas:** `λ`, `0`, `1`, `01`, `111`, `0001`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `S` | `λ` | `Z` | `XZ` | `A` |
| `A` | `0` | `X` | `0` | `A` |
| `A` | `1` | `X` | `1` | `A` |
| `A` | `0` | `0` | `λ` | `A` |
| `A` | `0` | `0` | `11` | `A` |
| `A` | `1` | `1` | `λ` | `A` |
| `A` | `1` | `1` | `00` | `B` |
| `A` | `0` | `1` | `λ` | `B` |
| `B` | `1` | `1` | `11` | `B` |
| `B` | `0` | `0` | `1` | `B` |
| `B` | `0` | `0` | `00` | `A` |
| `B` | `0` | `1` | `λ` | `A` |
| `A` | `λ` | `Z` | `Z` | `F` |
| `B` | `λ` | `Z` | `Z` | `F` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `0010001` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'F' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `S` | `0010001` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `0010001` | `X` | `XZ` | `λ, Z / XZ` · push(X) sobre Z |
| 2 | `A` | `010001` | `0` | `0Z` | `0, X / 0` · replace(X → 0) |
| 3 | `A` | `10001` | `1` | `11Z` | `0, 0 / 11` · replace(0 → 11) |
| 4 | `B` | `0001` | `0` | `001Z` | `1, 1 / 00` · replace(1 → 00) |
| 5 | `B` | `001` | `1` | `101Z` | `0, 0 / 1` · replace(0 → 1) |
| 6 | `A` | `01` | `0` | `01Z` | `0, 1 / λ` · pop(1) |
| 7 | `A` | `1` | `1` | `1Z` | `0, 0 / λ` · pop(0) |
| 8 | `A` | `λ` | `Z` | `Z` | `1, 1 / λ` · pop(1) |
| 9 | `F` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `01` — Resultado: **RECHAZADA** (RECHAZADA: la rama se bloqueó en estado 'A' con entrada pendiente '1' y pila 0Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `S` | `01` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `A` | `01` | `X` | `XZ` | `λ, Z / XZ` · push(X) sobre Z |
| 2 | `A` | `1` | `0` | `0Z` | `0, X / 0` · replace(X → 0) |

---

### Ej. 357: L = {a^n b^m a^n : m, n ≥ 1} (pila vacía) (`Ej. 357`)

- **Archivo JFLAP:** [`automatas/practica6/ej357_anbman_pila_vacia.jff`](../../automatas/practica6/ej357_anbman_pila_vacia.jff)
- **Lenguaje:** `L = {a^n b^m a^n : m, n ≥ 1}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, A\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = ∅$
  - **Criterio de aceptación:** Pila vacía (F = ∅)
- **Notas de diseño:** Aceptación por pila vacía vaciando Z mediante λ al completar los a finales.
- **Cadenas aceptadas probadas:** `aba`, `abba`, `aabaa`, `aabbaa`, `aaabaaa`
- **Cadenas rechazadas probadas:** `λ`, `aa`, `b`, `ab`, `ba`, `aaba`, `abaa`, `ababa`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `AZ` | `q1` |
| `q1` | `a` | `A` | `AA` | `q1` |
| `q1` | `b` | `A` | `A` | `q2` |
| `q2` | `b` | `A` | `A` | `q2` |
| `q2` | `a` | `A` | `λ` | `q3` |
| `q3` | `a` | `A` | `λ` | `q3` |
| `q3` | `λ` | `Z` | `λ` | `q3` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aabbaa` — Resultado: **ACEPTADA** (ACEPTADA por pila vacía: se consumió toda la cadena y la pila quedó vacía (λ) en el estado 'q3'.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabbaa` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abbaa` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `bbaa` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q2` | `baa` | `A` | `AAZ` | `b, A / A` · nop (mantiene A) |
| 4 | `q2` | `aa` | `A` | `AAZ` | `b, A / A` · nop (mantiene A) |
| 5 | `q3` | `a` | `A` | `AZ` | `a, A / λ` · pop(A) |
| 6 | `q3` | `λ` | `Z` | `Z` | `a, A / λ` · pop(A) |
| 7 | `q3` | `λ` | `λ` | `λ` | `λ, Z / λ` · pop(Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aaba` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero la pila no quedó vacía (contenido residual: AZ).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aaba` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `aba` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `ba` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q2` | `a` | `A` | `AAZ` | `b, A / A` · nop (mantiene A) |
| 4 | `q3` | `λ` | `A` | `AZ` | `a, A / λ` · pop(A) |

---

### Ej. 358: L = {a^n b^{2n} : n ≥ 1} (pila vacía) (`Ej. 358`)

- **Archivo JFLAP:** [`automatas/practica6/ej358_anb2n_pila_vacia.jff`](../../automatas/practica6/ej358_anb2n_pila_vacia.jff)
- **Lenguaje:** `L = {a^n b^{2n} : n ≥ 1}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, A\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = ∅$
  - **Criterio de aceptación:** Pila vacía (F = ∅)
- **Notas de diseño:** Apila dos A por cada a y desapila una A por cada b; vacía Z al terminar.
- **Cadenas aceptadas probadas:** `abb`, `aabbbb`, `aaabbbbbb`
- **Cadenas rechazadas probadas:** `λ`, `a`, `b`, `ab`, `aabb`, `abbb`, `aabbb`, `bba`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `AAZ` | `q1` |
| `q1` | `a` | `A` | `AAA` | `q1` |
| `q1` | `b` | `A` | `λ` | `q2` |
| `q2` | `b` | `A` | `λ` | `q2` |
| `q2` | `λ` | `Z` | `λ` | `q2` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aabbbb` — Resultado: **ACEPTADA** (ACEPTADA por pila vacía: se consumió toda la cadena y la pila quedó vacía (λ) en el estado 'q2'.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabbbb` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abbbb` | `A` | `AAZ` | `a, Z / AAZ` · push(AA) sobre Z |
| 2 | `q1` | `bbbb` | `A` | `AAAAZ` | `a, A / AAA` · push(AA) sobre A |
| 3 | `q2` | `bbb` | `A` | `AAAZ` | `b, A / λ` · pop(A) |
| 4 | `q2` | `bb` | `A` | `AAZ` | `b, A / λ` · pop(A) |
| 5 | `q2` | `b` | `A` | `AZ` | `b, A / λ` · pop(A) |
| 6 | `q2` | `λ` | `Z` | `Z` | `b, A / λ` · pop(A) |
| 7 | `q2` | `λ` | `λ` | `λ` | `λ, Z / λ` · pop(Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aabb` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero la pila no quedó vacía (contenido residual: AAZ).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabb` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abb` | `A` | `AAZ` | `a, Z / AAZ` · push(AA) sobre Z |
| 2 | `q1` | `bb` | `A` | `AAAAZ` | `a, A / AAA` · push(AA) sobre A |
| 3 | `q2` | `b` | `A` | `AAAZ` | `b, A / λ` · pop(A) |
| 4 | `q2` | `λ` | `A` | `AAZ` | `b, A / λ` · pop(A) |

---

### Ej. 359: L = {a^m b^m c^n : m, n ≥ 1} (pila vacía) (`Ej. 359`)

- **Archivo JFLAP:** [`automatas/practica6/ej359_ambmcn_pila_vacia.jff`](../../automatas/practica6/ej359_ambmcn_pila_vacia.jff)
- **Lenguaje:** `L = {a^m b^m c^n : m, n ≥ 1}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3\}$
  - $\Sigma = \{a, b, c\}$
  - $\Gamma = \{Z, A\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = ∅$
  - **Criterio de aceptación:** Pila vacía (F = ∅)
- **Notas de diseño:** Empareja a^m con b^m y exige al menos una c antes de vaciar Z.
- **Cadenas aceptadas probadas:** `abc`, `abcc`, `aabbc`, `aabbccc`
- **Cadenas rechazadas probadas:** `λ`, `ab`, `bc`, `ac`, `aabcc`, `abbc`, `abca`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `AZ` | `q1` |
| `q1` | `a` | `A` | `AA` | `q1` |
| `q1` | `b` | `A` | `λ` | `q2` |
| `q2` | `b` | `A` | `λ` | `q2` |
| `q2` | `c` | `Z` | `Z` | `q3` |
| `q3` | `c` | `Z` | `Z` | `q3` |
| `q3` | `λ` | `Z` | `λ` | `q3` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aabbccc` — Resultado: **ACEPTADA** (ACEPTADA por pila vacía: se consumió toda la cadena y la pila quedó vacía (λ) en el estado 'q3'.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabbccc` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abbccc` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `bbccc` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q2` | `bccc` | `A` | `AZ` | `b, A / λ` · pop(A) |
| 4 | `q2` | `ccc` | `Z` | `Z` | `b, A / λ` · pop(A) |
| 5 | `q3` | `cc` | `Z` | `Z` | `c, Z / Z` · nop (mantiene Z) |
| 6 | `q3` | `c` | `Z` | `Z` | `c, Z / Z` · nop (mantiene Z) |
| 7 | `q3` | `λ` | `Z` | `Z` | `c, Z / Z` · nop (mantiene Z) |
| 8 | `q3` | `λ` | `λ` | `λ` | `λ, Z / λ` · pop(Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aabcc` — Resultado: **RECHAZADA** (RECHAZADA: la rama se bloqueó en estado 'q2' con entrada pendiente 'cc' y pila AZ.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabcc` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abcc` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `bcc` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q2` | `cc` | `A` | `AZ` | `b, A / λ` · pop(A) |

---

### Ej. 360: L = {a^n b^m a^n : m, n ≥ 1} (estado final) (`Ej. 360`)

- **Archivo JFLAP:** [`automatas/practica6/ej360_anbman_estado_final.jff`](../../automatas/practica6/ej360_anbman_estado_final.jff)
- **Lenguaje:** `L = {a^n b^m a^n : m, n ≥ 1}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3, q4\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, A\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q4}$
  - **Criterio de aceptación:** Estado final (F = {q4})
- **Notas de diseño:** Versión por estado final equivalente al Ejercicio 357.
- **Cadenas aceptadas probadas:** `aba`, `abba`, `aabaa`, `aabbaa`, `aaabaaa`
- **Cadenas rechazadas probadas:** `λ`, `aa`, `b`, `ab`, `ba`, `aaba`, `abaa`, `ababa`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `AZ` | `q1` |
| `q1` | `a` | `A` | `AA` | `q1` |
| `q1` | `b` | `A` | `A` | `q2` |
| `q2` | `b` | `A` | `A` | `q2` |
| `q2` | `a` | `A` | `λ` | `q3` |
| `q3` | `a` | `A` | `λ` | `q3` |
| `q3` | `λ` | `Z` | `Z` | `q4` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aabbaa` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q4' con pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabbaa` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abbaa` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `bbaa` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q2` | `baa` | `A` | `AAZ` | `b, A / A` · nop (mantiene A) |
| 4 | `q2` | `aa` | `A` | `AAZ` | `b, A / A` · nop (mantiene A) |
| 5 | `q3` | `a` | `A` | `AZ` | `a, A / λ` · pop(A) |
| 6 | `q3` | `λ` | `Z` | `Z` | `a, A / λ` · pop(A) |
| 7 | `q4` | `λ` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `abaa` — Resultado: **RECHAZADA** (RECHAZADA: la rama se bloqueó en estado 'q4' con entrada pendiente 'a' y pila Z.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `abaa` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `baa` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q2` | `aa` | `A` | `AZ` | `b, A / A` · nop (mantiene A) |
| 3 | `q3` | `a` | `Z` | `Z` | `a, A / λ` · pop(A) |
| 4 | `q4` | `a` | `Z` | `Z` | `λ, Z / Z` · nop (mantiene Z) |

---

### Ej. 361(b): L = {a^m b^n : n < m} (pila vacía) (`Ej. 361(b)`)

- **Archivo JFLAP:** [`automatas/practica6/ej361b_ambn_pila_vacia.jff`](../../automatas/practica6/ej361b_ambn_pila_vacia.jff)
- **Lenguaje:** `L = {a^m b^n : n < m}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, A\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = ∅$
  - **Criterio de aceptación:** Pila vacía (F = ∅)
- **Notas de diseño:** Exige al menos una A remanente en pila antes de pasar a q3 y vaciar la pila.
- **Cadenas aceptadas probadas:** `a`, `aa`, `aab`, `aaab`, `aaabb`, `aaaabbb`
- **Cadenas rechazadas probadas:** `λ`, `b`, `ab`, `aabb`, `abb`, `aabbb`, `aba`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `AZ` | `q1` |
| `q1` | `a` | `A` | `AA` | `q1` |
| `q1` | `b` | `A` | `λ` | `q2` |
| `q2` | `b` | `A` | `λ` | `q2` |
| `q1` | `λ` | `A` | `λ` | `q3` |
| `q2` | `λ` | `A` | `λ` | `q3` |
| `q3` | `λ` | `A` | `λ` | `q3` |
| `q3` | `λ` | `Z` | `λ` | `q3` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aaabb` — Resultado: **ACEPTADA** (ACEPTADA por pila vacía: se consumió toda la cadena y la pila quedó vacía (λ) en el estado 'q3'.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aaabb` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `aabb` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `abb` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q1` | `bb` | `A` | `AAAZ` | `a, A / AA` · push(A) sobre A |
| 4 | `q2` | `b` | `A` | `AAZ` | `b, A / λ` · pop(A) |
| 5 | `q2` | `λ` | `A` | `AZ` | `b, A / λ` · pop(A) |
| 6 | `q3` | `λ` | `Z` | `Z` | `λ, A / λ` · pop(A) |
| 7 | `q3` | `λ` | `λ` | `λ` | `λ, Z / λ` · pop(Z) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aabb` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero la pila no quedó vacía (contenido residual: Z).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabb` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abb` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `bb` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q2` | `b` | `A` | `AZ` | `b, A / λ` · pop(A) |
| 4 | `q2` | `λ` | `Z` | `Z` | `b, A / λ` · pop(A) |

---

### Ej. 361(c): L = {a^m b^n : n < m} (estado final) (`Ej. 361(c)`)

- **Archivo JFLAP:** [`automatas/practica6/ej361c_ambn_estado_final.jff`](../../automatas/practica6/ej361c_ambn_estado_final.jff)
- **Lenguaje:** `L = {a^m b^n : n < m}`
- **Definición formal:** $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0, F)$ con:
  - $Q = \{q0, q1, q2, q3\}$
  - $\Sigma = \{a, b\}$
  - $\Gamma = \{Z, A\}$
  - Estado inicial: $q_0 = \text{q0}$, símbolo inicial de pila: $Z_0 = \text{Z}$
  - Estados finales: $F = {q3}$
  - **Criterio de aceptación:** Estado final (F = {q3})
- **Notas de diseño:** Versión por estado final equivalente a 361(a) y 361(b).
- **Cadenas aceptadas probadas:** `a`, `aa`, `aab`, `aaab`, `aaabb`, `aaaabbb`
- **Cadenas rechazadas probadas:** `λ`, `b`, `ab`, `aabb`, `abb`, `aabbb`, `aba`

#### Transiciones en JFLAP (`origen -> destino: lee, desapila / apila`)

| Origen | Lee | Desapila (tope) | Apila | Destino |
| :---: | :---: | :---: | :---: | :---: |
| `q0` | `a` | `Z` | `AZ` | `q1` |
| `q1` | `a` | `A` | `AA` | `q1` |
| `q1` | `b` | `A` | `λ` | `q2` |
| `q2` | `b` | `A` | `λ` | `q2` |
| `q1` | `λ` | `A` | `A` | `q3` |
| `q2` | `λ` | `A` | `A` | `q3` |

#### Procesamiento paso a paso — Cadena aceptada

Cadena probada: `aaabb` — Resultado: **ACEPTADA** (ACEPTADA por estado final: se consumió toda la cadena y se alcanzó el estado de aceptación 'q3' con pila AZ.)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aaabb` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `aabb` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `abb` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q1` | `bb` | `A` | `AAAZ` | `a, A / AA` · push(A) sobre A |
| 4 | `q2` | `b` | `A` | `AAZ` | `b, A / λ` · pop(A) |
| 5 | `q2` | `λ` | `A` | `AZ` | `b, A / λ` · pop(A) |
| 6 | `q3` | `λ` | `A` | `AZ` | `λ, A / A` · nop (mantiene A) |

#### Procesamiento paso a paso — Cadena rechazada

Cadena probada: `aabb` — Resultado: **RECHAZADA** (RECHAZADA: se consumió toda la cadena pero 'q2' no es un estado de aceptación (F = {q3}).)

| Paso | Estado | Entrada pendiente | Tope | Pila (tope←izq) | Transición y operación |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 0 | `q0` | `aabb` | `Z` | `Z` | `Inicio` · Configuración inicial |
| 1 | `q1` | `abb` | `A` | `AZ` | `a, Z / AZ` · push(A) sobre Z |
| 2 | `q1` | `bb` | `A` | `AAZ` | `a, A / AA` · push(A) sobre A |
| 3 | `q2` | `b` | `A` | `AZ` | `b, A / λ` · pop(A) |
| 4 | `q2` | `λ` | `Z` | `Z` | `b, A / λ` · pop(A) |

---

## Resumen de Descripciones Instantáneas (Ejercicios 352 a 356) y GIC del Ejercicio 361(a)

### Ejercicio 352 — Autómata del Ej. 345 con $\omega = 00111$
- **Secuencia de descripciones instantáneas:** `(q0, 00111, Z) ⊢ (q0, 0111, 0Z) ⊢ (q0, 111, 00Z) ⊢ (q1, 11, 0Z) ⊢ (q1, 1, Z) ⊢ (q2, 1, Z)`
- **Conclusión:** **Rechazada**. Al leer el tercer `1` la pila ya solo contiene el fondo `Z`, por lo que no existe transición aplicable y queda entrada pendiente (`1`).

### Ejercicio 353 — Autómata del Ej. 346 con $\omega = aabbcc$
- Como $i = j = 2$ y además $j = k = 2$, el autómata no determinista acepta por **ambas ramas**:
  - **Rama aceptadora 1 (estado final `q3`):** `(q0, aabbcc, Z) ⊢ (q1, aabbcc, Z) ⊢ (q1, abbcc, AZ) ⊢ (q1, bbcc, AAZ) ⊢ (q2, bbcc, AAZ) ⊢ (q2, bcc, AZ) ⊢ (q2, cc, Z) ⊢ (q3, cc, Z) ⊢ (q3, c, Z) ⊢ (q3, λ, Z)`
  - **Rama aceptadora 2 (estado final `q7`):** `(q0, aabbcc, Z) ⊢ (q4, aabbcc, Z) ⊢ (q4, abbcc, Z) ⊢ (q4, bbcc, Z) ⊢ (q5, bbcc, Z) ⊢ (q5, bcc, BZ) ⊢ (q5, cc, BBZ) ⊢ (q6, cc, BBZ) ⊢ (q6, c, BZ) ⊢ (q6, λ, Z) ⊢ (q7, λ, Z)`

### Ejercicio 354 — Autómata del Ej. 346 con $\omega = aaabbc$
- **Mejor recorrido explorado:** `(q0, aaabbc, Z) ⊢ (q4, aaabbc, Z) ⊢ (q4, aabbc, Z) ⊢ (q4, abbc, Z) ⊢ (q4, bbc, Z) ⊢ (q5, bbc, Z) ⊢ (q5, bc, BZ) ⊢ (q5, c, BBZ) ⊢ (q6, c, BBZ) ⊢ (q6, λ, BZ)`
- **Conclusión:** **Rechazada** en todas las ramas ($i = 3 \neq j = 2$ y $j = 2 \neq k = 1$): ninguna configuración logra consumir la cadena completa y alcanzar $q_3$ o $q_7$.

### Ejercicio 355 — Autómata $P$ (Figura 1, pila vacía) con $\omega = 1011$
- **Secuencia de descripciones instantáneas (con $Z \equiv \alpha_0$):** `(A, 1011, Z) ⊢ (A, 011, 11) ⊢ (A, 11, 01) ⊢ (A, 1, 11) ⊢ (A, λ, 1)`
- **Conclusión:** **Rechazada** por pila vacía, ya que al agotar la entrada `1011` permanece el símbolo `1` en la pila. El autómata equivalente por estado final $R$ se encuentra en [`ej355_R_estado_final.jff`](../../automatas/practica6/ej355_R_estado_final.jff) y fue verificado exhaustivamente como equivalente a $P$ en todas las cadenas binarias hasta longitud 6.

### Ejercicio 356 — Autómata $P$ (Figura 2, pila vacía) con $\omega = 0010001$
- **Secuencia de descripciones instantáneas aceptadora (con $Z \equiv \alpha_0$):** `(A, 0010001, Z) ⊢ (A, 010001, 0) ⊢ (A, 10001, 11) ⊢ (B, 0001, 001) ⊢ (B, 001, 101) ⊢ (A, 01, 01) ⊢ (A, 1, 1) ⊢ (A, λ, λ)`
- **Conclusión:** **Aceptada por pila vacía** tras 7 transiciones mediante la rama no determinista `A → A → A → B → B → A → A → A`. El autómata equivalente por estado final $R$ está en [`ej356_R_estado_final.jff`](../../automatas/practica6/ej356_R_estado_final.jff) y coincide con $P$ en todas las cadenas binarias hasta longitud 6.

### Ejercicio 361(a) — Gramática Independiente del Contexto para $L = \{a^m b^n : n < m\}$
- **Archivo JFLAP:** [`gramaticas/practica6/ej361a_ambn_gic.jff`](../../gramaticas/practica6/ej361a_ambn_gic.jff)
- **Definición formal:** $G = (\{S, A\}, \{a, b\}, P, S)$ con producciones:
  - `S -> aSb | aA` ; `A -> aA | λ`
- **Razonamiento:** Cada aplicación de $S \to aSb$ genera un par balanceado de `a` y `b`; al aplicar $S \to aA$ se garantiza al menos una `a` estrictamente adicional ($m \ge n + 1$), y $A \to aA \mid \lambda$ permite agregar cero o más `a` extra. La equivalencia triple entre la GIC 361(a), el PDA por pila vacía 361(b) y el PDA por estado final 361(c) se verifica exhaustivamente en [`tests/test_practica6.py`](../../tests/test_practica6.py).

![Simulación no determinista y pila vacía — Ejercicios 353 a 356](../../evidencias/practica6/04_simulacion_no_determinista_y_pila.svg)
