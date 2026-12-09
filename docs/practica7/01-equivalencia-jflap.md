# Ejercicio 1. Equivalencia entre Gramáticas Independientes del Contexto y Autómatas de Pila en JFLAP

En este documento se presenta el desarrollo paso a paso de ambas conversiones de equivalencia (**ADP → GIC** y **GIC → ADP**), la justificación formal de conservación del lenguaje, la normalización requerida por *Convert to Grammar* en **JFLAP 7.1**, las tablas de transiciones numeradas y diferenciadas por color, las derivaciones y recorridos de cadenas aceptadas, los resultados de pruebas, el **puntaje adicional** con un autómata original, las conclusiones y las referencias en formato APA 7.ª edición.

Se utiliza la numeración de la **6.ª Lista de Problemas y Ejercicios (2027-1)**:
- **Ejemplo de clase (tres modelos):** $L = \{a^n b^n \mid n \ge 0\}$.
- **ADP → GIC:** Reactivos **368** (Figura 1) y **369** (Figura 2).
- **GIC → ADP:** Reactivos **377** (FNG en BNF), **378**, **379** y **380**.
- **Puntaje adicional:** Conversión manual **ADP → GIC** de un autómata original para $L_{\text{orig}} = \{a^n b^{n+1} \mid n \ge 0\}$.

> **Convención JFLAP 7.1:** En los archivos `.jff` de JFLAP el símbolo inicial de pila por defecto es `Z` y el tope se escribe a la izquierda (`lee, desapila / apila`). En los reactivos 368 y 369 el marcador inicial $\alpha_0$ de la Lista 6 se representa como `Z` en los `.jff` de pila vacía directos y como `X` ($\equiv \alpha_0$) sobre el fondo nuevo `Z` en las copias normalizadas para *Convert to Grammar*; la suite `tests/test_practica7.py` verifica además la equivalencia exacta usando explícitamente el token `α0`.

---

## Índice de Construcciones `.jff` Generadas

| Caso / Reactivo | Dirección | Gramática `.jff` | ADP Principal `.jff` | ADP Secundario / Normalizado JFLAP `.jff` | Lenguaje |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Ejemplo de clase** | ADP → GIC → ADP | [`ejemplo_clase_anbn.jff`](../../gramaticas/practica7/ejemplo_clase_anbn.jff) | [`ejemplo_clase_gic_a_adp.jff`](../../automatas/practica7/ejemplo_clase_gic_a_adp.jff) | [`ejemplo_clase_adp_inicial.jff`](../../automatas/practica7/ejemplo_clase_adp_inicial.jff) · [`ejemplo_clase_adp_jflap_norm.jff`](../../automatas/practica7/ejemplo_clase_adp_jflap_norm.jff) | $L = \{a^n b^n \mid n \ge 0\}$ |
| **Lista 6 · Ej. 368** | ADP → GIC | [`ej368_gic_desde_adp.jff`](../../gramaticas/practica7/ej368_gic_desde_adp.jff) | [`ej368_adp_pila_vacia.jff`](../../automatas/practica7/ej368_adp_pila_vacia.jff) | [`ej368_adp_jflap_norm.jff`](../../automatas/practica7/ej368_adp_jflap_norm.jff) | $N(M_{368})$ (Figura 1) |
| **Lista 6 · Ej. 369** | ADP → GIC | [`ej369_gic_desde_adp.jff`](../../gramaticas/practica7/ej369_gic_desde_adp.jff) | [`ej369_adp_pila_vacia.jff`](../../automatas/practica7/ej369_adp_pila_vacia.jff) | [`ej369_adp_jflap_norm.jff`](../../automatas/practica7/ej369_adp_jflap_norm.jff) | $N(M_{369})$ (Figura 2) |
| **Lista 6 · Ej. 377** | GIC (FNG) → ADP | [`ej377_gic_fng.jff`](../../gramaticas/practica7/ej377_gic_fng.jff) | [`ej377_adp_fng_pila_vacia.jff`](../../automatas/practica7/ej377_adp_fng_pila_vacia.jff) | [`ej377_adp_estandar_pila_vacia.jff`](../../automatas/practica7/ej377_adp_estandar_pila_vacia.jff) | $\{a^n(b^+ \cup \{d\})c^n \mid n \ge 0\}$ |
| **Lista 6 · Ej. 378** | GIC → ADP | [`ej378_gic.jff`](../../gramaticas/practica7/ej378_gic.jff) | [`ej378_adp_pila_vacia.jff`](../../automatas/practica7/ej378_adp_pila_vacia.jff) | [`ej378_adp_estado_final.jff`](../../automatas/practica7/ej378_adp_estado_final.jff) | $\{w \overline{w}^R \mid w \in \{0,1\}^*\}$ |
| **Lista 6 · Ej. 379** | GIC → ADP | [`ej379_gic.jff`](../../gramaticas/practica7/ej379_gic.jff) | [`ej379_adp_pila_vacia.jff`](../../automatas/practica7/ej379_adp_pila_vacia.jff) | [`ej379_adp_estado_final.jff`](../../automatas/practica7/ej379_adp_estado_final.jff) | $a(a+b)^*a(a+b)^*a$ |
| **Lista 6 · Ej. 380** | GIC → ADP | [`ej380_gic.jff`](../../gramaticas/practica7/ej380_gic.jff) | [`ej380_adp_pila_vacia.jff`](../../automatas/practica7/ej380_adp_pila_vacia.jff) | [`ej380_adp_estado_final.jff`](../../automatas/practica7/ej380_adp_estado_final.jff) | $L(G_{380})$ (recursión izq.) |
| **Puntaje adicional** | ADP → GIC (orig.) | [`adp_original_anbn1.jff`](../../gramaticas/practica7/adp_original_anbn1.jff) | [`adp_original_anbn1_pila_vacia.jff`](../../automatas/practica7/adp_original_anbn1_pila_vacia.jff) | [`adp_original_anbn1_jflap_norm.jff`](../../automatas/practica7/adp_original_anbn1_jflap_norm.jff) · [`adp_original_gic_a_adp.jff`](../../automatas/practica7/adp_original_gic_a_adp.jff) | $L = \{a^n b^{n+1} \mid n \ge 0\}$ |

---

## 1. Fundamento Teórico y Justificación de Conservación del Lenguaje

La equivalencia entre las Gramáticas Independientes del Contexto (GIC) y los Autómatas de Pila (ADP) establece que un lenguaje $L$ es generado por una GIC si y sólo si es aceptado por algún ADP (Hopcroft, Motwani & Ullman, 2007; Linz, 2017; Sipser, 2012):

1. **Dirección ADP → GIC (Teorema 6.14 de Hopcroft et al., 2007):** Dado un ADP $M = (Q, \Sigma, \Gamma, \delta, q_0, Z_0)$ que acepta por pila vacía y cuyas transiciones retiran exactamente un símbolo de la cima, se construye $G = (V, \Sigma, P, S)$ con variables compuestas $[p, X, q]$ cuyo invariante semántico es:
   $$[p, X, q] \Rightarrow_G^* w \iff (p, w, X) \vdash_M^* (q, \lambda, \lambda)$$
   Es decir, $[p, X, q]$ genera exactamente las cadenas $w$ que llevan al autómata del estado $p$ al estado $q$ retirando el símbolo $X$ de la cima sin modificar nada debajo de él. Con la regla inicial $S \to [q_0, Z_0, q]$ para todo $q \in Q$, se obtiene $w \in L(G) \iff \exists q \in Q: (q_0, w, Z_0) \vdash_M^* (q, \lambda, \lambda) \iff w \in N(M)$.
2. **Normalización para *Convert to Grammar* en JFLAP 7.1 (Rodger & Finley, 2006):** JFLAP requiere que el ADP tenga un fondo de pila inicial `Z`, un **único estado final** al que se ingresa exclusivamente al retirar `Z` dejando la pila vacía, y que cada transición retire exactamente 1 símbolo y apile **0 o 2** símbolos. Cuando una transición original apila 1 símbolo (`a, X / Y`), se divide con un símbolo temporal `D` y un estado auxiliar `qa`: `a, X / DY` seguida de `λ, D / λ`, preservando exactamente el efecto neto sobre la pila y el lenguaje.
3. **Dirección GIC → ADP (Teorema 6.13 de Hopcroft et al., 2007):** Dada una GIC $G = (V, \Sigma, P, S)$, el autómata simula una **derivación izquierda** en la pila:
   - La **transición inicial** coloca $S$ sobre el fondo $Z$.
   - Cada **producción** $A \to \alpha \in P$ genera una transición $\lambda$ que sustituye $A$ en el tope por $\alpha$ (nuevo tope a la izquierda) sin consumir entrada.
   - Cada **terminal** $a \in \Sigma$ genera una transición de lectura `a, a / λ` que empareja el símbolo de la entrada con la cima.
   - La **transición de salida** retira $Z$ (`λ, Z / λ`, pila vacía) o conserva $Z$ entrando a $q_2 \in F$ (estado final).
   Por inducción sobre el número de pasos, si $S \Rightarrow_{\text{izq}}^* x \beta$ (con $x \in \Sigma^*$), el ADP alcanza $(q_1, y, \beta Z)$ desde $(q_1, xy, SZ)$, por lo que $w \in L(G) \iff w \in N(M) = L(M)$.

---

## 2. Ejemplo de Clase: Ciclo Completo en Tres Modelos ($L = \{a^n b^n \mid n \ge 0\}$)

![Ejemplo de clase — Tres modelos equivalentes con transiciones numeradas y coloreadas](../../evidencias/practica7/01_ejemplo_clase_tres_modelos.svg)

### 2.1. Paso ADP → GIC (Modelo 1 → Modelo 2)

Partimos del ADP por pila vacía $M_1 = (\{q_0, q_1\}, \{a, b\}, \{Z, A\}, \delta_1, q_0, Z)$ cuyas 6 transiciones ya retiran 1 símbolo y apilan 0 o 2 (y cuya copia normalizada JFLAP es [`ejemplo_clase_adp_jflap_norm.jff`](../../automatas/practica7/ejemplo_clase_adp_jflap_norm.jff)):

- **Regla inicial:** $S \to [q_0, Z, q_0] \mid [q_0, Z, q_1]$ (sólo $[q_0, Z, q_1]$ es generadora).

| # | Color | Transición en $M_1$ | Producciones aportadas (Teorema 6.14) | Producciones útiles conservadas |
| :---: | :---: | :--- | :--- | :--- |
| **#1** | Azul (`#2563eb`) | $\delta(q_0, a, Z) \to (q_0, AZ)$ | $[q_0,Z,q_0]\to a[q_0,A,q_0][q_0,Z,q_0]$, $[q_0,Z,q_1]\to a[q_0,A,q_0][q_0,Z,q_1]$, $[q_0,Z,q_0]\to a[q_0,A,q_1][q_1,Z,q_0]$, $[q_0,Z,q_1]\to a[q_0,A,q_1][q_1,Z,q_1]$ | $[q_0,Z,q_1] \to a[q_0,A,q_1][q_1,Z,q_1]$ |
| **#2** | Violeta (`#7c3aed`) | $\delta(q_0, a, A) \to (q_0, AA)$ | $[q_0,A,q_0]\to a[q_0,A,q_0][q_0,A,q_0]$, $[q_0,A,q_1]\to a[q_0,A,q_0][q_0,A,q_1]$, $[q_0,A,q_0]\to a[q_0,A,q_1][q_1,A,q_0]$, $[q_0,A,q_1]\to a[q_0,A,q_1][q_1,A,q_1]$ | $[q_0,A,q_1] \to a[q_0,A,q_1][q_1,A,q_1]$ |
| **#3** | Magenta (`#db2777`) | $\delta(q_0, b, A) \to (q_1, \lambda)$ | $[q_0,A,q_1] \to b$ | $[q_0,A,q_1] \to b$ |
| **#4** | Cian (`#0891b2`) | $\delta(q_1, b, A) \to (q_1, \lambda)$ | $[q_1,A,q_1] \to b$ | $[q_1,A,q_1] \to b$ |
| **#5** | Ámbar (`#d97706`) | $\delta(q_0, \lambda, Z) \to (q_1, \lambda)$ | $[q_0,Z,q_1] \to \lambda$ | $[q_0,Z,q_1] \to \lambda$ |
| **#6** | Verde (`#15803d`) | $\delta(q_1, \lambda, Z) \to (q_1, \lambda)$ | $[q_1,Z,q_1] \to \lambda$ | $[q_1,Z,q_1] \to \lambda$ |

**Simplificación sin cambiar el lenguaje (conservando $\lambda$):**
1. Eliminando variables no generadoras ($[q_0,Z,q_0]$, $[q_0,A,q_0]$, $[q_1,Z,q_0]$, $[q_1,A,q_0]$) quedan 4 variables útiles: $S \equiv [q_0,Z,q_1]$, $A \equiv [q_0,A,q_1]$, $B \equiv [q_1,Z,q_1]$ y $C \equiv [q_1,A,q_1]$, con reglas $S \to aAB \mid \lambda$, $A \to aAC \mid b$, $B \to \lambda$, $C \to b$.
2. Sustituyendo $B = \lambda$ y $C = b$: $S \to aA \mid \lambda$, $A \to aAb \mid b$. Como $L(A) = \{a^{n-1} b^n \mid n \ge 1\}$, entonces $L(aA) = \{a^n b^n \mid n \ge 1\}$ y al unir $\{\lambda\}$ se simplifica a la gramática canónica:
   $$S \to aSb \mid \lambda$$

### 2.2. Paso GIC → ADP (Modelo 2 → Modelo 3)

A partir de $S \to aSb \mid \lambda$, construimos el Modelo 3 ([`ejemplo_clase_gic_a_adp.jff`](../../automatas/practica7/ejemplo_clase_gic_a_adp.jff), aceptación por pila vacía $F = \emptyset$, $Z_0 = Z$) separando los 4 bloques con mismo número y color:

| # | Color | Bloque | Origen en $G$ | Transición en $M_3$ | Función |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **#1** | Azul (`#2563eb`) | **Transición inicial** | Símbolo inicial $S$ | $\delta(q_0, \lambda, Z) \ni (q_1, SZ)$ | Coloca $S$ sobre el fondo $Z$ sin consumir entrada. |
| **#2** | Violeta (`#7c3aed`) | **Producción $\lambda$** | $S \to aSb$ | $\delta(q_1, \lambda, S) \ni (q_1, aSb)$ | Expande $S$ en la cima por $aSb$. |
| **#3** | Magenta (`#db2777`) | **Producción $\lambda$** | $S \to \lambda$ | $\delta(q_1, \lambda, S) \ni (q_1, \lambda)$ | Aplica $S \to \lambda$ retirando $S$ de la cima. |
| **#4** | Ámbar (`#d97706`) | **Lectura terminal** | Terminal `a` | $\delta(q_1, a, a) \ni (q_1, \lambda)$ | Consume `a` de la entrada al coincidir con el tope. |
| **#5** | Ámbar (`#d97706`) | **Lectura terminal** | Terminal `b` | $\delta(q_1, b, b) \ni (q_1, \lambda)$ | Consume `b` de la entrada al coincidir con el tope. |
| **#6** | Verde (`#15803d`) | **Salida** | Fondo $Z$ (pila vacía) | $\delta(q_1, \lambda, Z) \ni (q_2, \lambda)$ | Retira $Z$ para aceptar por pila vacía en $q_2$. |

### 2.3. Pruebas en los Tres Modelos, Derivación y Recorrido de `aabb`

| Cadena $w$ | Modelo 1 (ADP inicial) | Modelo 2 (GIC $S \to aSb \mid \lambda$) | Modelo 3 (GIC → ADP) | Veredicto esperado |
| :---: | :---: | :---: | :---: | :---: |
| `λ` | **ACEPTADA** | **ACEPTADA** ($S \Rightarrow \lambda$) | **ACEPTADA** | Aceptar |
| `ab` | **ACEPTADA** | **ACEPTADA** ($S \Rightarrow aSb \Rightarrow ab$) | **ACEPTADA** | Aceptar |
| `aabb` | **ACEPTADA** | **ACEPTADA** ($S \Rightarrow aSb \Rightarrow aaSbb \Rightarrow aabb$) | **ACEPTADA** | Aceptar |
| `abab` | **RECHAZADA** | **RECHAZADA** | **RECHAZADA** | Rechazar |
| `aabbab` | **RECHAZADA** | **RECHAZADA** | **RECHAZADA** | Rechazar |

- **Derivación izquierda de `aabb` en Modelo 2:** $S \Rightarrow aSb \Rightarrow aaSbb \Rightarrow aabb$ (reglas: $S \to aSb$, $S \to aSb$, $S \to \lambda$).
- **Recorrido aceptador de `aabb` en Modelo 3 (9 transiciones):**
  $$(q_0, aabb, Z) \overset{\#1}{\vdash} (q_1, aabb, SZ) \overset{\#2}{\vdash} (q_1, aabb, aSbZ) \overset{\#4}{\vdash} (q_1, abb, SbZ) \overset{\#2}{\vdash} (q_1, abb, aSbbZ) \overset{\#4}{\vdash} (q_1, bb, SbbZ) \overset{\#3}{\vdash} (q_1, bb, bbZ) \overset{\#5}{\vdash} (q_1, b, bZ) \overset{\#5}{\vdash} (q_1, \lambda, Z) \overset{\#6}{\vdash} (q_2, \lambda, \lambda)$$

---

## 3. Lista 6 — ADP a GIC: Reactivos 368 y 369

![Lista 6 — Reactivos 368 y 369 con transiciones numeradas y coloreadas](../../evidencias/practica7/02_ej368_y_369_adp_a_gic.svg)

### 3.1. Reactivo 368 (Figura 1, aceptación por pila vacía)

- **Autómata original:** $M_{368} = (\{A, B\}, \{0, 1\}, \{\alpha_0, 0, 1\}, \delta, A, \alpha_0)$ ([`ej368_adp_pila_vacia.jff`](../../automatas/practica7/ej368_adp_pila_vacia.jff)).
- **Reglas iniciales:** $S \to [A, \alpha_0, A] \mid [A, \alpha_0, B]$.

| # | Color | Transición original en $M_{368}$ | Producciones aportadas (Teorema 6.14) | Producciones útiles |
| :---: | :---: | :--- | :--- | :--- |
| **#1** | Azul (`#2563eb`) | $\delta(A, 0, \alpha_0) \to (A, 0)$ | $[A,\alpha_0,A]\to 0[A,0,A]$, $[A,\alpha_0,B]\to 0[A,0,B]$ | $[A,\alpha_0,B] \to 0[A,0,B]$ |
| **#2** | Violeta (`#7c3aed`) | $\delta(A, 1, \alpha_0) \to (A, 1)$ | $[A,\alpha_0,A]\to 1[A,1,A]$, $[A,\alpha_0,B]\to 1[A,1,B]$ | $[A,\alpha_0,A]\to 1[A,1,A]$, $[A,\alpha_0,B]\to 1[A,1,B]$ |
| **#3** | Magenta (`#db2777`) | $\delta(A, 0, 1) \to (A, \lambda)$ | $[A,1,A] \to 0$ | $[A,1,A] \to 0$ |
| **#4** | Cian (`#0891b2`) | $\delta(A, 1, 0) \to (B, 00)$ | 4 combinaciones $[A,0,q_2]\to 1[B,0,q_1][q_1,0,q_2]$ | $[A,0,B] \to 1[B,0,B][B,0,B]$ |
| **#5** | Ámbar (`#d97706`) | $\delta(A, 0, 1) \to (B, \lambda)$ | $[A,1,B] \to 0$ | $[A,1,B] \to 0$ |
| **#6** | Verde (`#15803d`) | $\delta(B, 0, 0) \to (B, \lambda)$ | $[B,0,B] \to 0$ | $[B,0,B] \to 0$ |
| **#7** | Carmesí (`#e11d48`) | $\delta(B, 1, 1) \to (B, \lambda)$ | $[B,1,B] \to 1$ | $[B,1,B] \to 1$ |
| **#8** | Índigo (`#4f46e5`) | $\delta(B, 0, 1) \to (A, 10)$ | 4 combinaciones $[B,1,q_2]\to 0[A,1,q_1][q_1,0,q_2]$ | $[B,1,B]\to 0[A,1,A][A,0,B] \mid 0[A,1,B][B,0,B]$ |
| **#9** | Teal (`#0d9488`) | $\delta(B, 1, 0) \to (A, 01)$ | 4 combinaciones $[B,0,q_2]\to 1[A,0,q_1][q_1,1,q_2]$ | $[B,0,B] \to 1[A,0,B][B,1,B]$ |

- **Normalización para *Convert to Grammar* en JFLAP 7.1 ([`ej368_adp_jflap_norm.jff`](../../automatas/practica7/ej368_adp_jflap_norm.jff)):**
  - **Fondo nuevo y final único (auxiliares):** `qi --(λ, Z/XZ)--> A` (con `X ≡ α0`), `A --(λ, Z/λ)--> qf` y `B --(λ, Z/λ)--> qf`.
  - **Transiciones originales con push = 1 (#1 y #2):** se desdoblan en push = 2 + auxiliar pop `D`:
    - #1: `A --(0, X/D0)--> qa` (original) y `qa --(λ, D/λ)--> A` (auxiliar).
    - #2: `A --(1, X/D1)--> qa1` (original) y `qa1 --(λ, D/λ)--> A` (auxiliar).
  - Las transiciones **#3 a #9** ya cumplen `pop = 1, push ∈ {0, 2}` y permanecen intactas como núcleo original.
- **GIC simplificada en JFLAP ([`ej368_gic_desde_adp.jff`](../../gramaticas/practica7/ej368_gic_desde_adp.jff)):** con el mapeo `A≡[A,α0,A]`, `B≡[A,α0,B]`, `C≡[A,0,B]`, `D≡[A,1,A]`, `E≡[A,1,B]`, `F≡[B,0,B]`, `G≡[B,1,B]`:
  $$S \to A \mid B,\quad A \to 1D,\quad B \to 0C \mid 1E,\quad C \to 1FF,\quad D \to 0,\quad E \to 0,\quad F \to 0 \mid 1CG,\quad G \to 1 \mid 0DC \mid 0EF$$
  (Que algebraicamente equivale a $S \to 10 \mid 0C$, $C \to 1FF$, $F \to 0 \mid 1CG$, $G \to 1 \mid 00C \mid 00F$).
- **Prueba exhaustiva y traza (`0100`):** 0 discrepancias en las 127 cadenas binarias de longitud $\le 6$ entre $M_{368}$, su copia normalizada JFLAP y $G_{368}$.
  - Derivación de `0100`: $S \Rightarrow B \Rightarrow 0C \Rightarrow 01FF \Rightarrow 010F \Rightarrow 0100$.
  - Recorrido en $M_{368}$: $(A, 0100, \alpha_0) \overset{\#1}{\vdash} (A, 100, 0) \overset{\#4}{\vdash} (B, 00, 00) \overset{\#6}{\vdash} (B, 0, 0) \overset{\#6}{\vdash} (B, \lambda, \lambda)$.

### 3.2. Reactivo 369 (Figura 2, aceptación por pila vacía; comprobación con `00` y `01`)

- **Autómata original:** $M_{369} = (\{A, B\}, \{0, 1\}, \{\alpha_0, 0, 1\}, \delta, A, \alpha_0)$ ([`ej369_adp_pila_vacia.jff`](../../automatas/practica7/ej369_adp_pila_vacia.jff)).
- **Observación clave de simplificación:** En el estado $B$ ninguna transición apila $\lambda$ (sólo sustituyen 1 símbolo o apilan 2), por lo que la pila jamás puede vaciarse terminando en $B$. En consecuencia, todas las variables de la forma $[p, X, B]$ son **no generadoras** y se eliminan sin cambiar el lenguaje, quedando únicamente las 5 variables terminadas en $A$!

| # | Color | Transición original en $M_{369}$ | Producciones aportadas (total) | Producción útil conservada |
| :---: | :---: | :--- | :---: | :--- |
| **#1** | Azul (`#2563eb`) | $\delta(A, 0, \alpha_0) \to (A, 0)$ | 2 | $[A,\alpha_0,A] \to 0[A,0,A]$ |
| **#2** | Violeta (`#7c3aed`) | $\delta(A, 1, \alpha_0) \to (A, 1)$ | 2 | $[A,\alpha_0,A] \to 1[A,1,A]$ |
| **#3** | Magenta (`#db2777`) | $\delta(A, 1, 1) \to (A, \lambda)$ | 1 | $[A,1,A] \to 1$ |
| **#4** | Cian (`#0891b2`) | $\delta(A, 0, 0) \to (A, \lambda)$ | 1 | $[A,0,A] \to 0$ |
| **#5** | Ámbar (`#d97706`) | $\delta(A, 1, 0) \to (B, 00)$ | 4 | $[A,0,A] \to 1[B,0,A][A,0,A]$ |
| **#6** | Verde (`#15803d`) | $\delta(A, 0, 1) \to (B, 11)$ | 4 | $[A,1,A] \to 0[B,1,A][A,1,A]$ |
| **#7** | Carmesí (`#e11d48`) | $\delta(B, 1, 0) \to (B, 1)$ | 2 | $[B,0,A] \to 1[B,1,A]$ |
| **#8** | Índigo (`#4f46e5`) | $\delta(B, 0, 1) \to (B, 0)$ | 2 | $[B,1,A] \to 0[B,0,A]$ |
| **#9** | Teal (`#0d9488`) | $\delta(B, 1, 1) \to (A, 11)$ | 4 | $[B,1,A] \to 1[A,1,A][A,1,A]$ |
| **#10** | Púrpura (`#9333ea`) | $\delta(B, 0, 0) \to (A, 00)$ | 4 | $[B,0,A] \to 0[A,0,A][A,0,A]$ |

- **Normalización JFLAP ([`ej369_adp_jflap_norm.jff`](../../automatas/practica7/ej369_adp_jflap_norm.jff)):** se añaden `qi --(λ, Z/XZ)--> A`, `A/B --(λ, Z/λ)--> qf`, y se desdoblan las 4 transiciones de push = 1 (`#1, #2, #7, #8`) mediante el marcador temporal `D` y estados auxiliares `qa..qa3` para cumplir estrictamente `pop = 1, push ∈ {0, 2}`.
- **GIC simplificada ([`ej369_gic_desde_adp.jff`](../../gramaticas/practica7/ej369_gic_desde_adp.jff)):** con `S≡[A,α0,A]`, `A≡[A,0,A]`, `B≡[A,1,A]`, `C≡[B,0,A]`, `D≡[B,1,A]`:
  $$S \to 0A \mid 1B,\quad A \to 0 \mid 1CA,\quad B \to 1 \mid 0DB,\quad C \to 1D \mid 0AA,\quad D \to 0C \mid 1BB$$
- **Comprobación obligatoria de `00` y `01`:**
  - **`00` → ACEPTADA** en los tres modelos: derivación $S \Rightarrow 0A \Rightarrow 00$; recorrido $(A, 00, \alpha_0) \overset{\#1}{\vdash} (A, 0, 0) \overset{\#4}{\vdash} (A, \lambda, \lambda)$.
  - **`01` → RECHAZADA** en los tres modelos: en $M_{369}$, $(A, 01, \alpha_0) \overset{\#1}{\vdash} (A, 1, 0) \overset{\#5}{\vdash} (B, \lambda, 00)$ (la pila queda con `00`, no vacía); en $G_{369}$, $S \Rightarrow 0A \Rightarrow 01CA$ ya supera la longitud 2 y ninguna derivación genera `01`.
  - Comprobación exhaustiva: **0 discrepancias en las 127 cadenas binarias de longitud $\le 6$** (`00`, `11`, `010000`, `101111` aceptadas).

---

## 4. Lista 6 — GIC a ADP: Reactivos 377, 378, 379 y 380

![Lista 6 — Reactivos 377 a 380: GIC a ADP con transiciones numeradas y coloreadas](../../evidencias/practica7/03_ej377_a_380_gic_a_adp.svg)

### 4.1. Reactivo 377 (Gramática en Forma Normal de Greibach en BNF → ADP por pila vacía)

Gramática original en BNF ([`ej377_gic_fng.jff`](../../gramaticas/practica7/ej377_gic_fng.jff)):
```bnf
<S> ::= "a" <S> <B> | "b" <A> | "b" | "d"
<A> ::= "b" <A> | "b"
<B> ::= "c"
```
Lenguaje generado: $L_{377} = \{a^n b^m c^n \mid n \ge 0, m \ge 1\} \cup \{a^n d c^n \mid n \ge 0\}$.

Al estar en **Forma Normal de Greibach**, cada alternativa $X \to t\gamma$ produce directamente una transición que lee el primer terminal $t$ y reemplaza el no terminal $X$ de la cima por $\gamma$ ([`ej377_adp_fng_pila_vacia.jff`](../../automatas/practica7/ej377_adp_fng_pila_vacia.jff), más su contraparte estándar de 4 bloques [`ej377_adp_estandar_pila_vacia.jff`](../../automatas/practica7/ej377_adp_estandar_pila_vacia.jff)):

| # | Color | Bloque | Alternativa BNF | Terminal leído | Reemplazo en cima | Transición en ADP ($F = \emptyset, Z_0 = Z$) |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| **#1** | Azul (`#2563eb`) | Inicial | Símbolo inicial `<S>` | $\lambda$ | `SZ` | $\delta(q_0, \lambda, Z) \ni (q_1, SZ)$ |
| **#2** | Violeta (`#7c3aed`) | Producción FNG | `<S> ::= "a" <S> <B>` | `a` | `SB` | $\delta(q_1, a, S) \ni (q_1, SB)$ |
| **#3** | Magenta (`#db2777`) | Producción FNG | `<S> ::= "b" <A>` | `b` | `A` | $\delta(q_1, b, S) \ni (q_1, A)$ |
| **#4** | Cian (`#0891b2`) | Producción FNG | `<S> ::= "b"` | `b` | $\lambda$ | $\delta(q_1, b, S) \ni (q_1, \lambda)$ |
| **#5** | Índigo (`#4f46e5`) | Producción FNG | `<S> ::= "d"` | `d` | $\lambda$ | $\delta(q_1, d, S) \ni (q_1, \lambda)$ |
| **#6** | Teal (`#0d9488`) | Producción FNG | `<A> ::= "b" <A>` | `b` | `A` | $\delta(q_1, b, A) \ni (q_1, A)$ |
| **#7** | Púrpura (`#9333ea`) | Producción FNG | `<A> ::= "b"` | `b` | $\lambda$ | $\delta(q_1, b, A) \ni (q_1, \lambda)$ |
| **#8** | Carmesí (`#e11d48`) | Producción FNG | `<B> ::= "c"` | `c` | $\lambda$ | $\delta(q_1, c, B) \ni (q_1, \lambda)$ |
| **#9** | Verde (`#15803d`) | Salida | Fondo `Z` (pila vacía) | $\lambda$ | $\lambda$ | $\delta(q_1, \lambda, Z) \ni (q_2, \lambda)$ |

- **Derivación y recorrido de `abbc`:**
  - Derivación: $S \Rightarrow aSB \Rightarrow abAB \Rightarrow abbB \Rightarrow abbc$.
  - Recorrido: $(q_0, abbc, Z) \overset{\#1}{\vdash} (q_1, abbc, SZ) \overset{\#2}{\vdash} (q_1, bbc, SBZ) \overset{\#3}{\vdash} (q_1, bc, ABZ) \overset{\#7}{\vdash} (q_1, c, BZ) \overset{\#8}{\vdash} (q_1, \lambda, Z) \overset{\#9}{\vdash} (q_2, \lambda, \lambda)$.

### 4.2. Reactivo 378 ($S \to 0S1 \mid E,\; E \to 1E0 \mid S \mid \lambda$)

- **Archivos:** [`ej378_gic.jff`](../../gramaticas/practica7/ej378_gic.jff), [`ej378_adp_pila_vacia.jff`](../../automatas/practica7/ej378_adp_pila_vacia.jff).
- **Lenguaje:** $L_{378} = \{w\overline{w}^R \mid w \in \{0,1\}^*\}$. Presenta un ciclo unitario $S \to E \to S$ y producción $\lambda$.
- **Transiciones numeradas y coloreadas:**
  - **#1 (Azul, Inicial):** $\delta(q_0, \lambda, Z) \ni (q_1, SZ)$
  - **#2–#6 (Producciones $\lambda$):** `#2` ($S \to 0S1$): $\lambda, S/0S1$; `#3` ($S \to E$): $\lambda, S/E$; `#4` ($E \to 1E0$): $\lambda, E/1E0$; `#5` ($E \to S$): $\lambda, E/S$; `#6` ($E \to \lambda$): $\lambda, E/\lambda$.
  - **#7–#8 (Ámbar, Terminales):** `#7` `0, 0/λ`; `#8` `1, 1/λ`.
  - **#9 (Verde, Salida pila vacía):** $\delta(q_1, \lambda, Z) \ni (q_2, \lambda)$.
- **Prueba (`0101` aceptada; `0110` rechazada):**
  - Derivación de `0101`: $S \Rightarrow 0S1 \Rightarrow 0E1 \Rightarrow 01E01 \Rightarrow 0101$.
  - Recorrido: $(q_0, 0101, Z) \vdash (q_1, 0101, SZ) \vdash (q_1, 0101, 0S1Z) \vdash (q_1, 101, S1Z) \vdash (q_1, 101, E1Z) \vdash (q_1, 101, 1E01Z) \vdash (q_1, 01, E01Z) \vdash (q_1, 01, 01Z) \vdash (q_1, 1, 1Z) \vdash (q_1, \lambda, Z) \vdash (q_2, \lambda, \lambda)$.
  - **0 discrepancias en las 127 cadenas binarias de longitud $\le 6$**.

### 4.3. Reactivo 379 ($S \to aEE,\; E \to aE \mid bE \mid a$)

- **Archivos:** [`ej379_gic.jff`](../../gramaticas/practica7/ej379_gic.jff), [`ej379_adp_pila_vacia.jff`](../../automatas/practica7/ej379_adp_pila_vacia.jff).
- **Lenguaje:** $L_{379} = a(a+b)^*a(a+b)^*a$ (cadenas que inician y terminan en `a` con al menos tres `a`).
- **Transiciones numeradas y coloreadas:** `#1` (Azul, Inicial) $\lambda, Z/SZ$; `#2` ($S \to aEE$) $\lambda, S/aEE$; `#3` ($E \to aE$) $\lambda, E/aE$; `#4` ($E \to bE$) $\lambda, E/bE$; `#5` ($E \to a$) $\lambda, E/a$; `#6` (Ámbar) `a, a/λ`; `#7` (Ámbar) `b, b/λ`; `#8` (Verde, Salida) $\lambda, Z/\lambda$.
- **Derivación y recorrido de `ababa`:** $S \Rightarrow aEE \Rightarrow abEE \Rightarrow abaE \Rightarrow ababE \Rightarrow ababa$ (aceptada en 12 transiciones del ADP). **0 discrepancias en las 63 cadenas sobre $\{a,b\}$ de longitud $\le 5$**.

### 4.4. Reactivo 380 ($S \to E1 \mid S0 \mid 1S0,\; E \to 0F0 \mid 1E \mid 1,\; F \to 1 \mid 0 \mid SE$)

- **Archivos:** [`ej380_gic.jff`](../../gramaticas/practica7/ej380_gic.jff), [`ej380_adp_pila_vacia.jff`](../../automatas/practica7/ej380_adp_pila_vacia.jff).
- **Particularidad teórica:** Contiene **recursión izquierda directa** ($S \to S0$) y **recursión mutua** ($S \to E1$, $E \to 0F0$, $F \to SE$). En el ADP descendente, la transición $\lambda$ de $S \to S0$ puede apilar ceros sin consumir entrada (`S → S0 → S00 → ...`), por lo que una cadena rechazada (como `00` o `10`) provoca que la búsqueda acotada alcance su límite y devuelva **INCONCLUSO**, mientras toda cadena perteneciente al lenguaje (como `11`, `110`, `0101`, `1110`, `11100`) se acepta concluyentemente por BFS.
- **Transiciones:** `#1` Inicial ($\lambda, Z/SZ$), `#2–#10` producciones $\lambda$ (una por cada una de las 9 producciones), `#11–#12` lectura de terminales `0` y `1`, `#13` salida por pila vacía ($\lambda, Z/\lambda$).
- **Derivación y recorrido de `0101`:** $S \Rightarrow E1 \Rightarrow 0F01 \Rightarrow 0101$; recorrido en 9 transiciones hasta $(q_2, \lambda, \lambda)$.

---

## 5. Puntaje Adicional: Conversión Manual ADP → GIC de un Autómata Original

![Puntaje adicional — Autómata original a^n b^{n+1} y conversión manual a GIC](../../evidencias/practica7/04_adp_original_adicional.svg)

Para demostrar el dominio completo del procedimiento manual **ADP → GIC** con un autómata distinto del ejemplo de clase, diseñamos el ADP determinista por pila vacía $M_{\text{orig}} = (\{p, q\}, \{a, b\}, \{Z, A\}, \delta, p, Z)$ que reconoce el lenguaje no regular:
$$L_{\text{orig}} = \{a^n b^{n+1} \mid n \ge 0\} = \{b, abb, aabbb, aaabbbb, \dots\}$$
A diferencia del ejemplo de clase, $M_{\text{orig}}$ rechaza $\lambda$, `ab` y `aabb`, pues siempre exige exactamente una `b` adicional respecto al número de `a`s. Todas sus 6 transiciones ya cumplen `pop = 1, push ∈ {0, 2}`:

- **Regla inicial:** $S \to [p,Z,p] \mid [p,Z,q]$. Como ninguna transición que sale de $q$ regresa a $p$ y ninguna retira $Z$ quedándose en $p$, $[p,Z,p]$, $[p,A,p]$, $[q,Z,p]$ y $[q,A,p]$ son **no generadoras**.

| # | Color | Transición en $M_{\text{orig}}$ | Producción útil aportada | Justificación |
| :---: | :---: | :--- | :--- | :--- |
| **#1** | Azul (`#2563eb`) | $\delta(p, a, Z) \to (p, AZ)$ | $[p,Z,q] \to a[p,A,q][q,Z,q]$ | Apila $A$ sobre $Z$ al leer la primera `a`. |
| **#2** | Violeta (`#7c3aed`) | $\delta(p, a, A) \to (p, AA)$ | $[p,A,q] \to a[p,A,q][q,A,q]$ | Apila cada `a` subsecuente sobre la cima $A$. |
| **#3** | Magenta (`#db2777`) | $\delta(p, b, A) \to (q, \lambda)$ | $[p,A,q] \to b$ | Primera `b` cuando $n \ge 1$: cambia a fase de desapilado $q$. |
| **#4** | Cian (`#0891b2`) | $\delta(q, b, A) \to (q, \lambda)$ | $[q,A,q] \to b$ | Empareja cada `b` restante con un $A$ de la pila. |
| **#5** | Ámbar (`#d97706`) | $\delta(p, b, Z) \to (q, \lambda)$ | $[p,Z,q] \to b$ | Caso base $n = 0$: una sola `b` vacía $Z$. |
| **#6** | Verde (`#15803d`) | $\delta(q, b, Z) \to (q, \lambda)$ | $[q,Z,q] \to b$ | Consume la `b` adicional final retirando $Z$ y vaciando la pila. |

- **Simplificación exacta sin alterar $L$:** sustituyendo $[q,A,q] \to b$ y $[q,Z,q] \to b$ se obtiene $[p,Z,q] \to a[p,A,q]b \mid b$ y $[p,A,q] \to a[p,A,q]b \mid b$. Al tener exactamente las mismas reglas, $[p,Z,q]$ y $[p,A,q]$ colapsan en el símbolo inicial $S$:
  $$S \to aSb \mid b$$
- **Justificación de equivalencia:** por inducción en $n \ge 0$, $S \Rightarrow^n a^n S b^n \Rightarrow a^n b^{n+1}$, y en $M_{\text{orig}}$ leer $a^n$ deja pila $A^n Z$ en $p$, leer las primeras $n$ letras `b` deja pila $Z$ en $q$, y la $(n+1)$-ésima `b` retira $Z$ vaciando la pila. Verificado exhaustivamente con **0 discrepancias en las 127 cadenas sobre $\{a,b\}$ de longitud $\le 6$** entre $M_{\text{orig}}$, su copia normalizada JFLAP ([`adp_original_anbn1_jflap_norm.jff`](../../automatas/practica7/adp_original_anbn1_jflap_norm.jff)), la GIC $S \to aSb \mid b$ ([`adp_original_anbn1.jff`](../../gramaticas/practica7/adp_original_anbn1.jff)) y el ADP reconstruido ([`adp_original_gic_a_adp.jff`](../../automatas/practica7/adp_original_gic_a_adp.jff)).

---

## 6. Conclusiones

1. La correspondencia numerada y coloreada entre transiciones y producciones vuelve verificable paso a paso que cada transformación preserva el lenguaje: en **ADP → GIC** el invariante $[p, X, q]$ captura con exactitud el vaciado de $X$ entre estados, mientras que en **GIC → ADP** la pila mantiene el sufijo pendiente de una derivación izquierda.
2. Preparar copias normalizadas para JFLAP 7.1 (fondo nuevo `Z`, único estado final `qf` al retirar `Z`, y `pop = 1, push ∈ {0, 2}`) exige desdoblar únicamente las transiciones de `push = 1` (como `#1` y `#2` en el Ej. 368 y `#1, #2, #7, #8` en el Ej. 369) sin alterar en nada el lenguaje aceptado.
3. En gramáticas con recursión izquierda (como el Ej. 380 con $S \to S0$), el ADP descendente puro presenta ramas $\lambda$ infinitas en cadenas rechazadas; distinguir concluyentes de **inconclusos** evita falsos positivos o negativos de equivalencia.

---

## 7. Referencias (Formato APA 7.ª Edición)

- Hopcroft, J. E., Motwani, R., & Ullman, J. D. (2007). *Introducción a la teoría de autómatas, lenguajes y computación* (3.ª ed., ISBN 978-84-7829-088-8). Pearson Educación. *(Cap. 6, Secciones 6.2 y 6.3: Teoremas 6.11, 6.13 y 6.14).*
- Linz, P. (2017). *An introduction to formal languages and automata* (6.ª ed., ISBN 978-1-284-07724-7). Jones & Bartlett Learning. *(Cap. 7: Pushdown Automata and Context-Free Languages).*
- Rodger, S. H., & Finley, T. W. (2006). *JFLAP: An interactive formal languages and automata package* (ISBN 978-0-7637-3834-1). Jones & Bartlett Publishers.
- Sipser, M. (2012). *Introduction to the theory of computation* (3.ª ed., ISBN 978-1-133-18779-0). Cengage Learning. *(Cap. 2, Teorema 2.20: Equivalencia entre CFG y PDA).*
