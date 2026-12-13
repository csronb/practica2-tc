# Práctica 9 · Ejercicio 2: Máquina de Turing Universal en JFLAP 7.1 y 18 Simulaciones

**Teoría de la Computación · ESCOM — IPN**

---

## 1. Comparativa de las dos MTU en JFLAP 7.1 y elección del punto de partida

Se descargaron, inspeccionaron y ejecutaron directamente en **JFLAP 7.1** (`JFLAP7.1.jar`, clase `automata.turing.TMSimulator`) las dos implementaciones de MTU propuestas en el enunciado y analizadas en las diapositivas 196–226 de la Unidad III:

1. **`lyhng/universal-tm`** (`src/main.jff`, basada en el proyecto CS 154 de SJSU, Yazdankhah, 2018): https://github.com/lyhng/universal-tm
2. **`rcopstein/universal-turing-machine`** (`Universal Turing Machine.jff`, Copstein y Melo, 2016): https://github.com/rcopstein/universal-turing-machine

### 1.1 Limitaciones identificadas en ambas implementaciones

| Criterio | `lyhng/universal-tm` (CS 154 · 1 cinta, 10 bloques) | `rcopstein/universal-turing-machine` (4 cintas, 35 estados) |
| :--- | :--- | :--- |
| **Apertura directa en JFLAP 7.1** | **Funciona de forma nativa** con `File → Open…` (desmarcando *Accept by Halting*, diap. 210). | **Falla en JFLAP 7.1** con `ClassCastException: TuringMachine cannot be cast to TuringMachineBuildingBlocks` porque mezcla `<tapes>4</tapes>` con etiquetas `<block>` y `<Machine0/>…<Machine34/>`. Requiere convertir `<block>` → `<state>` y eliminar `<tag>` y `<MachineX/>` ([`copstein_melo_jflap71.jff`](../../automatas/practica9/copstein_melo_jflap71.jff)). |
| **Codificación de estados finales $F$** | **Completa.** Sección explícita tras `F` verificada por el bloque `final`, que escribe `A` o `R`. | **Ausente.** No codifica $F$; acepta si y sólo si la cinta de datos (Cinta 2) llega al blanco tras aplicar una transición. |
| **Codificación del símbolo blanco $B$** | **Completa** (`□ = 1`). Soporta transiciones sobre blanco, entrada vacía $\lambda$ y crecimiento dinámico bilateral de la cinta. | **Ausente.** No representa el blanco, por lo que no puede leer/escribir blancos, procesar $\lambda$ ni expandir la cinta más allá de $|w|$. |
| **Aceptación con entrada pendiente** | **Correcta** (diap. 209): si $M$ se detiene en $q \in F$ aún quedando símbolos en la cinta, la MTU responde `A`. | **Incorrecta:** si quedan símbolos sin leer en la Cinta 2 al llegar a un estado final sin transiciones, la MTU rechaza. |
| **Movimiento estacionario `S`** | No incluido en el archivo original (sólo `L = 1`, `R = 11`). **Fácilmente extensible en `move_head.jff` agregando 1 estado (`q25`) para `S = 111`.** | No incluido (`L = 0`, `R = 00`). |

---

### 1.2 Cotejo experimental de Copstein–Melo vs. MT ordinaria (Diapositiva 225) y ajustes necesarios

Utilizando nuestra copia compatible con JFLAP 7.1 ([`automatas/practica9/copstein_melo_jflap71.jff`](../../automatas/practica9/copstein_melo_jflap71.jff)) y el Ejemplo 2 del informe de Copstein y Melo ($\delta(q_1, 0) = (q_2, 0, R)$, $\delta(q_2, 0) = (q_2, 0, R)$, $\delta(q_2, 1) = (q_3, 1, R)$, $F = \{q_3\}$), se reprodujeron exactamente las cuatro corridas de la **diapositiva 225** tanto en `JFLAP7.1.jar` como en nuestro ejecutor multicinta `src/utm.py`:

| Entrada $w$ | MT ordinaria ($F=\{q_3\}$) | MTU Copstein–Melo (4 cintas, JFLAP 7.1) | ¿Coinciden? | Causa exacta de la discrepancia |
| :---: | :--- | :--- | :---: | :--- |
| `0001` | **Acepta** en `q3` (4 pasos) | **Acepta** en `F5` (525 pasos) | Sí | Llega a `q3` justo al agotar la Cinta 2. |
| `1` | **Rechaza** en `q1` (0 pasos) | **Rechaza** en `C6` (160 pasos) | Sí | No existe regla para `(q1, 1)` y aún no agota la Cinta 2. |
| `0101` | **Acepta** en `q3` (2 pasos, queda `01`) | **Rechaza** en `C6` (419 pasos) | **NO** | La MT ordinaria acepta al entrar en `q3 ∈ F` (reconoce $0^+1\{0,1\}^*$). Copstein–Melo exige agotar toda la Cinta 2: intenta buscar transición para `(q3, 0)`, no la encuentra y se detiene en `C6` sin aceptar. |
| `0000` | **Rechaza** en `q2` (4 pasos) | **Acepta** en `F5` (477 pasos) | **NO** | La MT ordinaria termina en `q2 ∉ F`. Copstein–Melo **no verifica $F$**: al consumir el último `0` y ver blanco en la Cinta 2, salta directamente al estado final `F5` aceptando erróneamente. |

![Cotejo Copstein–Melo 4 cintas — Diapositiva 225](../../evidencias/practica9/05_jflap_copstein_discrepancias_diap225.png)

#### Ajustes documentados para que ambas ejecuciones coincidan

1. **Ajuste estructural del archivo `.jff` para JFLAP 7.1:** reemplazar `<block>` por `<state>`, eliminar etiquetas `<tag>` y los 35 contenedores vacíos `<Machine0/>…<Machine34/>`, de modo que `TMTransducer` abra la máquina de 4 cintas sin lanzar `ClassCastException`.
2. **Ajuste en la máquina ordinaria $M$ para reconocer estrictamente $0^+1$ (y no $0^+1\{0,1\}^*$):** añadir un estado final $q_4$ con la transición $\delta(q_3, B) = (q_4, B, S)$ (o $R$) y fijar $F = \{q_4\}$, comprobando explícitamente que existe un blanco inmediatamente después del primer `1`. Así, `0101` es rechazada también por la MT ordinaria.
3. **Ajuste en el modelo de MTU (razón de elección):** para corregir el falso positivo de `0000` y permitir leer el blanco $B$ tras el `1`, una MTU **debe** codificar explícitamente tanto el símbolo blanco $B$ como el conjunto de estados de aceptación $F$ (con una fase final que compare el estado actual contra $F$). Dado que `lyhng/universal-tm` ya implementa ambas características en JFLAP 7.1, **se eligió `lyhng/universal-tm` como punto de partida** y se extendió para soportar nativamente el movimiento `S`.

Verificación en `tests/test_practica9.py::test_copstein_melo_4_cintas_diapositiva_225_y_ajuste`: al ejecutar la máquina corregida $0^+1$ sobre nuestra MTU extendida ([`mtu_universal_jflap71.jff`](../../automatas/practica9/mtu_universal_jflap71.jff)), los cuatro casos coinciden al 100 %: `0001` → **Acepta**, `1` → **Rechaza**, `0101` → **Rechaza**, `0000` → **Rechaza**.

---

### 1.3 Solución al reto del movimiento `S` (*Stay*)

Siguiendo la pista del profesor (*«revisen cómo representar el movimiento S, que deja la cabeza en la misma celda»*), se documentan e implementan **dos mecanismos complementarios**:

1. **Extensión nativa en la MTU de JFLAP 7.1 (`S = 111`) — implementada en [`mtu_universal_jflap71.jff`](../../automatas/practica9/mtu_universal_jflap71.jff):**
   En el bloque `move_head.jff` original de `lyhng/universal-tm`, el estado `q0` lee el primer `1` del campo de dirección y pasa a `q1`: si sigue `D`/`N`/`F`, es `1` (`L`) y va a `q17`; si sigue otro `1`, asumía inmediatamente `R` pasando a `q2`. Para admitir `S = 111` **sin romper compatibilidad con ninguna cadena existente (`L = 1`, `R = 11`)**, se introdujo un único estado auxiliar **`q25`** y cinco transiciones:
   - `q1 --[1 ; 1, R]--> q25` (reemplaza `q1 --[1 ; 1, L]--> q2`)
   - `q25 --[D ; D, L]--> q2`, `q25 --[N ; N, L]--> q2`, `q25 --[F ; F, L]--> q2` (dirección era `11 = R`, mueve `h` a la derecha)
   - `q25 --[1 ; 1, S]--> q4` (dirección es `111 = S`, termina `move_head` inmediatamente en el estado final `q4` **sin desplazar la marca `h`**, entregando el control a `reset` que restaura las marcas y deja la cabeza de $M$ exactamente en la misma celda).
   Con esta modificación mínima (de 130/295 a **131 estados internos y 299 transiciones**), cualquier máquina de clase que use `S` —incluso en medio de una corrida para releer el símbolo recién escrito— se codifica y ejecuta directamente en JFLAP 7.1.
2. **Eliminación equivalente de `S` a solo `L`/`R` (alternativa para una MTU sin modificar):**
   Como ya se implementó en `MaquinaTuring.eliminar_movimientos_s()` (Práctica 8), toda transición $\delta(p, a) = (q, b, S)$ puede sustituirse por $(p, a) \to (q_{\text{aux}}, b, R)$ seguida de $(q_{\text{aux}}, X) \to (q, X, L)$ para cada $X \in \Gamma$ (o directamente por $R$ si $q$ carece de transiciones salientes).

---

## 2. Esquema formal de codificación $\langle M, w \rangle$

El esquema adoptado es consistente, unívoco y reproducible (extensión directa del formato CS 154 de las diapositivas 198–202):

$$\langle M, w \rangle = \underbrace{\text{cod}(w)}_{\text{entrada}} \; \underbrace{D\,\text{cod}(r_1)\,D\,\text{cod}(r_2)\cdots D\,\text{cod}(r_m)}_{\text{transiciones } \delta} \; \underbrace{F\,\text{cod}(F)}_{\text{aceptación}}$$

- **Alfabeto de codificación:** $\{0, 1, D, F\}$.
- **Estados $Q = \{q_0, q_1, \dots, q_{k-1}\}$:** en unario de unos; el estado inicial $q_0$ siempre recibe `1`, los demás `11`, `111`, …, $1^k$.
- **Símbolos de cinta $\Gamma = \{B, \sigma_1, \dots, \sigma_{s-1}\}$:** en unario de unos; el símbolo blanco $B$ (`□`) siempre recibe `1`, los símbolos de $\Sigma$ y auxiliares de $\Gamma$ reciben `11`, `111`, …, $1^s$.
- **Movimientos:** `L → 1`, `R → 11`, `S → 111`.
- **Separación de campos dentro de cada regla:** cada transición $\delta(p, a) = (q, b, d)$ abre con la marca **`D`** seguida de cinco campos en unario separados por **`0`**:
  $$\text{D}\;\underbrace{1^{\text{id}(p)}}_{\text{origen}}\,0\,\underbrace{1^{\text{id}(a)}}_{\text{lee}}\,0\,\underbrace{1^{\text{id}(q)}}_{\text{destino}}\,0\,\underbrace{1^{\text{id}(b)}}_{\text{escribe}}\,0\,\underbrace{1^{\text{id}(d)}}_{\text{mov}}$$
- **Separación entre transiciones:** cada nueva regla inicia directamente con `D` (sin `0` al final de la regla anterior); el orden de las reglas es irrelevante.
- **Estados de aceptación $F$:** la marca **`F`** separa las reglas de la lista de códigos unarios de los estados finales separados por `0` (si $F = \emptyset$, tras `F` no se escribe nada).
- **Separación entre la entrada $w$ y la máquina $M$:** la entrada $w$ va al inicio de la cinta, **antes de la primera `D`**, con cada símbolo codificado en unario y separado por `0`. Si $w = \lambda$, la cadena comienza directamente con la primera `D`.
- **Veredicto final:** al detenerse en `accept` o `reject`, la MTU deja escrita bajo la cabeza la letra **`A`** (si $M$ acepta $w$) o **`R`** (si $M$ rechaza $w$).

---

## 3. Cómo la MTU lee $\langle M, w \rangle$ y simula $M$ paso a paso

La MTU [`automatas/practica9/mtu_universal_jflap71.jff`](../../automatas/practica9/mtu_universal_jflap71.jff) organiza una única cinta en **tres áreas lógicas** equivalentes a la arquitectura de tres cintas de Hopcroft–Motwani–Ullman (§9.2.3) y Kelley (§4.5, diap. 207):

1. **Área de datos (antes de la primera `D`):** cinta simulada de $M$, con la marca `h` inmediatamente delante del símbolo que apunta la cabeza de $M$.
2. **Área de programa (entre la primera `D` y `C`):** tabla de reglas `D…` y lista de finales `F…`.
3. **Área de estado actual (tras `C`, al extremo derecho):** estado vigente de $M$ en unario (`C1` inicialmente).

### Ciclo de los 10 bloques (*Building Blocks*)

1. **`init` (8 estados / 16 transiciones):** antepone la marca `h` al inicio de la cinta simulada (insertando un blanco `1` si $w = \lambda$) y escribe `C1` al final (estado inicial $q_0 = 1$). Pasa a `find_state` al leer `D` (o directo a `final` si lee `F`).
2. **`find_state` (18 / 55):** compara el campo 1 (estado origen) de cada regla `D` contra el estado guardado tras `C`, tachando temporalmente con `X`. Las reglas cuyo estado origen coincide conservan `D`; las descartadas se marcan con `N`. Pasa a `find_input` en `h`.
3. **`find_input` (19 / 59):** compara la celda inmediatamente posterior a `h` (tachando con `y`/`Y`) contra el campo 2 (símbolo leído) de cada regla que conservó `D`. Si exactamente una regla coincide, conserva `D` y pasa a `write_state`; si ninguna coincide, todas quedan en `N`, la cabeza llega a `F` y transfiere el control a `final`.
4. **`write_state` (8 / 14):** copia el campo 3 (estado destino, marcándolo con `S`) detrás de `C`, actualizando el estado actual de $M$.
5. **`write_tape` (31 / 60):** reemplaza el símbolo simulado tras `h` por el campo 4 (símbolo a escribir, marcándolo con `w`), desplazando el resto de la cinta si cambia la longitud unaria del símbolo.
6. **`move_head` (26 / 44 — extendido con `q25`):** lee el campo 5: si es `1` (`L`), mueve `h` una celda simulada a la izquierda (insertando un blanco `1` si rebasa el extremo izquierdo); si es `11` (`R`), mueve `h` a la derecha (insertando `1` si llega a `D`/`N`); si es `111` (`S`), deja `h` en la misma celda y concluye en `q4`.
7. **`reset` (4 / 14):** recorre desde `F` hasta el inicio restaurando `X, Y, S, w → 1` y `N → D`, y vuelve a la primera `D` para iniciar el siguiente paso de $M$.
8. **`final` (17 / 37):** cuando $M$ se detiene (no hubo regla aplicable), compara el estado tras `C` con cada código tras `F` (marcando con `z` y cambiando `F → f`). Si coincide con alguno escribe **`A`** y salta a **`accept`**; si no, escribe **`R`** y salta a **`reject`**.

### Ejecución paso a paso en JFLAP 7.1 (Diapositivas 210–224)

En JFLAP 7.1: *Preferences → Turing Machine Preferences* → desmarcar **«Accept by Halting»** y mantener activas las otras tres opciones. Con `Input → Step by BuildingBlock`, el ejemplo CS 154 (`w = ab`, 49 símbolos) avanza exactamente **28 bloques** (4 658 transiciones atómicas en la MTU extendida) hasta `accept` con `A` bajo la cabeza, y Hopcroft $0^n1^n$ con `00111` concluye en `reject` con `R` (76 017 transiciones):

![MTU JFLAP 7.1 — Diagrama de 10 bloques y verificación CS 154 / Hopcroft](../../evidencias/practica9/01_jflap_mtu_bloques_y_verificacion.png)

---

## 4. Pruebas de la MTU con 3 Máquinas de Turing distintas (18 simulaciones)

Todas las máquinas se guardaron en formato `.jff` dentro de [`automatas/practica9/`](../../automatas/practica9/), se detienen con **toda entrada** (son decisores totales) y las 18 codificaciones completas $\langle M, w \rangle$ se encuentran listas para copiar y ejecutar en [`automatas/practica9/codificaciones_18_casos.txt`](../../automatas/practica9/codificaciones_18_casos.txt). Todas las corridas fueron verificadas con coincidencia de pasos exacta entre **`JFLAP7.1.jar` (`TMSimulator`)**, nuestro simulador `src/utm.py` y el simulador directo de la Práctica 8 (`src/turing.py`).

---

### 4.1 Máquina 1 (`M1`): Reconocedor de formato — Palíndromos sobre $\{a, b\}$

- **Archivo `.jff`:** [`automatas/practica9/m1_palindromos.jff`](../../automatas/practica9/m1_palindromos.jff)
- **Lenguaje:** $L_1 = \{ w \in \{a, b\}^* \mid w = w^R \}$ (incluye $\lambda$).

#### (a) Descripción formal y tabla de transiciones $\delta$

$$M_1 = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$$

- $Q = \{q_0, q_1, q_2, q_3, q_4, q_5, q_6\}$, $q_0$ inicial, $F = \{q_6\}$
- $\Sigma = \{a, b\}$, $\Gamma = \{B, a, b\}$, blanco $B$

| Estado | `B` | `a` | `b` | Función del estado |
| :--- | :---: | :---: | :---: | :--- |
| → **`q0`** | `(q6, B, S)` | `(q1, B, R)` | `(q2, B, R)` | Borra el primer símbolo o acepta si ya no quedan símbolos. |
| **`q1`** | `(q3, B, L)` | `(q1, a, R)` | `(q1, b, R)` | Recorre a la derecha buscando el último símbolo (esperando `a`). |
| **`q2`** | `(q4, B, L)` | `(q2, a, R)` | `(q2, b, R)` | Recorre a la derecha buscando el último símbolo (esperando `b`). |
| **`q3`** | `(q6, B, S)` | `(q5, B, L)` | — | Empareja `a` final (o acepta si era símbolo central único); rechaza si lee `b`. |
| **`q4`** | `(q6, B, S)` | — | `(q5, B, L)` | Empareja `b` final (o acepta si era símbolo central único); rechaza si lee `a`. |
| **`q5`** | `(q0, B, R)` | `(q5, a, L)` | `(q5, b, L)` | Regresa al blanco izquierdo para la siguiente iteración. |
| * **`q6`** | — | — | — | Estado de aceptación. |

#### (b) Codificación $\langle M_1 \rangle$ (297 símbolos)

- **Estados:** `q0→1`, `q1→11`, `q2→111`, `q3→1111`, `q4→11111`, `q5→111111`, `q6→1111111`
- **Símbolos $\Gamma$:** `B→1`, `a→11`, `b→111` · **Movimientos:** `L→1`, `R→11`, `S→111`

```text
D101101101011D10111011101011D10101111111010111D11011011011011D1101110110111011D1101011110101D1110110111011011D111011101110111011D111010111110101D111101101111110101D11110101111111010111D11111011101111110101D111110101111111010111D111111011011111101101D11111101110111111011101D111111010101011F1111111
```

#### (c) Tabla de las 6 simulaciones de `M1` (Casos 01–06)

*(En la columna $\langle M_1, w \rangle$ se abrevia `<M1>` por el código de 297 símbolos anterior; las cadenas completas están en [`codificaciones_18_casos.txt`](../../automatas/practica9/codificaciones_18_casos.txt).)*

| # | Entrada $w$ | Codificación $\langle M_1, w \rangle$ | Long. | Esperado | Directa $M_1(w)$ | MTU JFLAP 7.1 (pasos / bloques) | Output |
| :-: | :---: | :--- | :-: | :---: | :--- | :--- | :-: |
| 01 | `λ` | `<M1>` | 297 | **Acepta** | Acepta (`q6`, 1 p) | **Acepta** (13 615 p / 10 blks) | `A` |
| 02 | `aba` | `110111011` + `<M1>` | 306 | **Acepta** | Acepta (`q6`, 10 p) | **Acepta** (81 074 p / 64 blks) | `A` |
| 03 | `abba` | `1101110111011` + `<M1>` | 310 | **Acepta** | Acepta (`q6`, 15 p) | **Acepta** (125 303 p / 94 blks) | `A` |
| 04 | `ab` | `110111` + `<M1>` | 303 | **Rechaza** | Rechaza (`q3`, 3 p) | **Rechaza** (25 632 p / 22 blks) | `R` |
| 05 | `aab` | `110110111` + `<M1>` | 306 | **Rechaza** | Rechaza (`q3`, 4 p) | **Rechaza** (32 050 p / 28 blks) | `R` |
| 06 | `abbb` | `11011101110111` + `<M1>` | 311 | **Rechaza** | Rechaza (`q3`, 5 p) | **Rechaza** (40 272 p / 34 blks) | `R` |

#### (d) Captura de JFLAP 7.1 (`M1`: corrida aceptada `aba` y rechazada `ab`)

![JFLAP 7.1 — M1 Palíndromos](../../evidencias/practica9/02_jflap_m1_palindromos_corridas.png)

---

### 4.2 Máquina 2 (`M2`): Lenguaje regular sencillo — $0^*1^*$ (ejercita movimiento `S = 111`)

- **Archivo `.jff`:** [`automatas/practica9/m2_lenguaje_regular_0star1star.jff`](../../automatas/practica9/m2_lenguaje_regular_0star1star.jff)
- **Lenguaje:** $L_2 = \{ 0^m 1^n \mid m \ge 0,\; n \ge 0 \}$.

#### (a) Descripción formal y tabla de transiciones $\delta$

$$M_2 = (\{q_0, q_1, q_2\}, \{0, 1\}, \{B, 0, 1\}, \delta, q_0, B, \{q_2\})$$

| Estado | `B` | `0` | `1` | Función del estado |
| :--- | :---: | :---: | :---: | :--- |
| → **`q0`** | `(q2, B, S)` | `(q0, 0, R)` | `(q1, 1, R)` | Consume bloque inicial de `0`s; al ver `1` pasa a `q1`; en `B` acepta con `S`. |
| **`q1`** | `(q2, B, S)` | — | `(q1, 1, R)` | Consume bloque de `1`s; si aparece un `0` se detiene y rechaza; en `B` acepta con `S`. |
| * **`q2`** | — | — | — | Estado de aceptación. |

#### (b) Codificación $\langle M_2 \rangle$ (79 símbolos)

- **Estados:** `q0→1`, `q1→11`, `q2→111`
- **Símbolos $\Gamma$:** `B→1`, `0→11`, `1→111` · **Movimientos:** `L→1`, `R→11`, `S→111`

```text
D101101011011D101110110111011D1010111010111D1101110110111011D11010111010111F111
```

#### (c) Tabla de las 6 simulaciones de `M2` (Casos 07–12)

| # | Entrada $w$ | Codificación $\langle M_2, w \rangle$ | Long. | Esperado | Directa $M_2(w)$ | MTU JFLAP 7.1 (pasos / bloques) | Output |
| :-: | :---: | :--- | :-: | :---: | :--- | :--- | :-: |
| 07 | `λ` | `D101101011011D101110110111011D1010111010111D1101110110111011D11010111010111F111` | 79 | **Acepta** | Acepta (`q2`, 1 p) | **Acepta** (2 391 p / 10 blks) | `A` |
| 08 | `001` | `110110111` + `<M2>` | 88 | **Acepta** | Acepta (`q2`, 4 p) | **Acepta** (7 427 p / 28 blks) | `A` |
| 09 | `0011` | `1101101110111` + `<M2>` | 92 | **Acepta** | Acepta (`q2`, 5 p) | **Acepta** (9 876 p / 34 blks) | `A` |
| 10 | `10` | `111011` + `<M2>` | 85 | **Rechaza** | Rechaza (`q1`, 1 p) | **Rechaza** (3 227 p / 10 blks) | `R` |
| 11 | `010` | `110111011` + `<M2>` | 88 | **Rechaza** | Rechaza (`q1`, 2 p) | **Rechaza** (4 790 p / 16 blks) | `R` |
| 12 | `1101` | `11101110110111` + `<M2>` | 93 | **Rechaza** | Rechaza (`q1`, 2 p) | **Rechaza** (5 810 p / 16 blks) | `R` |

#### (d) Captura de JFLAP 7.1 (`M2`: corrida aceptada `0011` y rechazada `010`)

![JFLAP 7.1 — M2 Lenguaje regular 0*1*](../../evidencias/practica9/03_jflap_m2_0star1star_corridas.png)

---

### 4.3 Máquina 3 (`M3`): Operación aritmética simple — Suma en binario (`x+y`)

- **Archivo `.jff`:** [`automatas/practica9/m3_suma_binaria.jff`](../../automatas/practica9/m3_suma_binaria.jff)
- **Función calculada:** dada una entrada bien formada $x\text{+}y$ con $x, y \in \{0, 1\}^+$, deja en la cinta la representación binaria de $\text{val}(x) + \text{val}(y)$ (incluyendo expansión hacia la izquierda por acarreo, p. ej. `1+1 → 10`) y acepta en `q9`. Cualquier entrada mal formada (`+1`, `1+`, `1+0+1`, `λ`, `10`, etc.) se rechaza deteniéndose en la fase de validación (`q0`–`q3`).

#### (a) Descripción formal y tabla de transiciones $\delta$

$$M_3 = (\{q_0, q_1, \dots, q_9\}, \{0, 1, +\}, \{B, 0, 1, +\}, \delta, q_0, B, \{q_9\})$$

| Estado | `B` | `0` | `1` | `+` | Función del estado |
| :--- | :---: | :---: | :---: | :---: | :--- |
| → **`q0`** | — | `(q1, 0, R)` | `(q1, 1, R)` | — | Exige al menos un bit en $x$. |
| **`q1`** | — | `(q1, 0, R)` | `(q1, 1, R)` | `(q2, +, R)` | Recorre $x$ hasta el operador `+`. |
| **`q2`** | — | `(q3, 0, R)` | `(q3, 1, R)` | — | Exige al menos un bit en $y$. |
| **`q3`** | `(q4, B, L)` | `(q3, 0, R)` | `(q3, 1, R)` | — | Recorre $y$ hasta el blanco final (rechaza segundo `+`). |
| **`q4`** | — | `(q4, 1, L)` | `(q5, 0, L)` | `(q8, B, R)` | Decrementa $y$ en binario; si llega a `+`, $y=0$ y pasa a limpiar. |
| **`q5`** | — | `(q5, 0, L)` | `(q5, 1, L)` | `(q6, +, L)` | Retrocede hasta el separador `+`. |
| **`q6`** | `(q7, 1, R)` | `(q7, 1, R)` | `(q6, 0, L)` | — | Incrementa $x$ en binario propagando acarreo (incluso a blanco izquierdo). |
| **`q7`** | `(q4, B, L)` | `(q7, 0, R)` | `(q7, 1, R)` | `(q7, +, R)` | Regresa al bit menos significativo de $y$. |
| **`q8`** | `(q9, B, S)` | — | `(q8, B, R)` | — | Borra los unos residuales de $y=0$ y acepta en `q9` con `S`. |
| * **`q9`** | — | — | — | — | Estado de aceptación (cinta contiene $x+y$ en binario). |

#### (b) Codificación $\langle M_3 \rangle$ (574 símbolos)

- **Estados:** `q0→1`, `q1→11`, …, `q9→1111111111`
- **Símbolos $\Gamma$:** `B→1`, `0→11`, `1→111`, `+→1111` · **Movimientos:** `L→1`, `R→11`, `S→111`

```text
D1011011011011D101110110111011D11011011011011D1101110110111011D1101111011101111011D11101101111011011D1110111011110111011D111101101111011011D11110111011110111011D1111010111110101D11111011011111011101D111110111011111101101D1111101111011111111101011D111111011011111101101D11111101110111111011101D11111101111011111110111101D111111101110111111101101D11111110110111111110111011D1111111010111111110111011D11111111011011111111011011D1111111101110111111110111011D111111110111101111111101111011D11111111010111110101D1111111110111011111111101011D1111111110101111111111010111F1111111111
```

#### (c) Tabla de las 6 simulaciones de `M3` (Casos 13–18)

| # | Entrada $w$ | Codificación $\langle M_3, w \rangle$ | Long. | Esperado | Directa $M_3(w)$ | Cinta final (Directa / MTU) | MTU JFLAP 7.1 (pasos / bloques) | Output |
| :-: | :---: | :--- | :-: | :---: | :--- | :---: | :--- | :-: |
| 13 | `1+0` | `11101111011` + `<M3>` | 585 | **Acepta** | Acepta (`q9`, 8 p) | `1` / `1` | **Acepta** (155 145 p / 52 blks) | `A` |
| 14 | `1+1` | `111011110111` + `<M3>` | 586 | **Acepta** | Acepta (`q9`, 16 p) | `10` / `10` | **Acepta** (331 429 p / 100 blks) | `A` |
| 15 | `10+1` | `111011011110111` + `<M3>` | 589 | **Acepta** | Acepta (`q9`, 15 p) | `11` / `11` | **Acepta** (300 441 p / 94 blks) | `A` |
| 16 | `+1` | `11110111` + `<M3>` | 582 | **Rechaza** | Rechaza (`q0`, 0 p) | `+1` / `+1` | **Rechaza** (9 999 p / 4 blks) | `R` |
| 17 | `1+` | `11101111` + `<M3>` | 582 | **Rechaza** | Rechaza (`q2`, 2 p) | `1+` / `1+` | **Rechaza** (36 437 p / 16 blks) | `R` |
| 18 | `1+0+1` | `11101111011011110111` + `<M3>` | 594 | **Rechaza** | Rechaza (`q3`, 3 p) | `1+0+1` / `1+0+1` | **Rechaza** (57 098 p / 22 blks) | `R` |

#### (d) Captura de JFLAP 7.1 (`M3`: corrida aceptada `1+1 → 10` y rechazada `1+`)

![JFLAP 7.1 — M3 Suma en binario](../../evidencias/practica9/04_jflap_m3_suma_binaria_corridas.png)
