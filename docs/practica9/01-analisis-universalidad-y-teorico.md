# Práctica 9 · Ejercicio 1 y Ejercicio Teórico: Universalidad y Decidibilidad en AFD

**Teoría de la Computación · ESCOM — IPN**

---

## 1. Análisis de implementaciones existentes (MT que simulan AFD)

Se inspeccionaron directamente los dos repositorios de referencia indicados en el enunciado:

1. **`dankolesnikov/DFAtoTuringMachine`** — Danil Kolesnikov (San José State University, CS 154, 2017): https://github.com/dankolesnikov/DFAtoTuringMachine
2. **`HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA`** — HaiTrieuNg: https://github.com/HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA

### 1.1 Representación del AFD, de su entrada y procesamiento en la cinta

Ambos proyectos implementan una **Máquina de Turing de una sola cinta con bloques (*Building Blocks*) en JFLAP** (modo *Transducer*) que recibe en su cinta la pareja codificada $\langle D, w \rangle$ donde $D = (Q, \Sigma, \delta, q_0, F)$ es un AFD y $w \in \Sigma^*$ es la cadena a evaluar. Ambos siguen un esquema de codificación unaria casi idéntico (originado en el proyecto de otoño 2017 de CS 154 en SJSU):

| Aspecto | `dankolesnikov/DFAtoTuringMachine` | `HaiTrieuNg/Turing-Machine-TM-that-simulates-DFA` |
| :--- | :--- | :--- |
| **Codificación de estados $Q$** | Unario de unos (`1`, `11`, `111`, …); el estado inicial $q_0$ siempre es `1`. | Unario de unos (`q0 → 1`, `q1 → 11`, `q2 → 111`, …); $q_0$ siempre es `1`. |
| **Codificación del alfabeto $\Sigma$** | Unario de unos (`1`, `11`, …) según orden arbitrario; no se incluye blanco. | Unario de unos (`a → 1`, `b → 11`, `c → 111`, …); no incluye blanco ni símbolos de trabajo. |
| **Codificación de $w$** | Prefijo antes de la primera `D`, símbolos separados por `0` (ej. `bba` → `1101101`). | Prefijo antes de la primera `D`, símbolos separados por `0`; permite `w = λ` dejando vacío el tramo previo a `D`. |
| **Codificación de transiciones $\delta$** | Cada regla $\delta(q_i, a) = q_j$ se codifica con **3 campos**: `D <origen> 0 <símbolo> 0 <destino>` (ej. `D101101`). | Mismo formato de **3 campos**: `D <estado_actual> 0 <símbolo_leído> 0 <estado_siguiente>` (sin orden obligatorio). |
| **Estados de aceptación $F$** | Tras la marca `F`, códigos de estados finales separados por `0` (ej. `F1011`). | Tras la marca `F`, códigos separados por `0`; admite $F = \emptyset$ dejando la marca `F` vacía. |
| **Arquitectura en JFLAP** | Máquina de 1 cinta en `FinalRelease.jff` ensamblada a partir de ~20 sub-bloques (`blocks/block1.jff` … `block13c.jff`). El propio `README.md` advierte que contiene errores y no valida el formato de entrada. | Máquina de 1 cinta en `block_machine_new.jff` / `output_new.jff` con conjuntos de pruebas `Accept_input.txt`, `Accept_input_not_inorder.txt`, `Reject_input.txt` y `MoreTests.txt`. |
| **Ciclo de procesamiento** | 1) Toma el primer símbolo no consumido de $w$ (de izquierda a derecha) y lo tacha; 2) Busca entre las reglas `D` la que coincide con el estado actual (almacenado al final de la cinta) y el símbolo leído; 3) Reemplaza el estado actual por el destino; 4) Al agotar completamente $w$, compara el estado actual contra los códigos tras `F` y escribe `A` (acepta) o `R` (rechaza). | Mismo ciclo: consume secuencialmente cada símbolo de $w$ de izquierda a derecha, localiza la transición `D` coincidente con `(estado_actual, símbolo)` sin modificar $w$ salvo tacharlo, actualiza el estado actual y, **únicamente al agotar toda la entrada $w$**, verifica si el estado actual pertenece a `F` para escribir `A` o `R`. |

Ejemplo concreto documentado en `dankolesnikov/DFAtoTuringMachine` para $L = \{b^n a^m \mid n \ge 0,\; m \in \{0, 1\}\}$ con $w = \text{bba}$:

```text
1101101 D 101101 D 101011 D 110110111 D 11010111 D 1110110111 D 111010111 F 1011
```

Obsérvese que cada regla `D` **carece por completo** de campo *símbolo a escribir* y de campo *dirección de movimiento* (`L`/`R`/`S`), porque un AFD nunca escribe sobre la cinta ni retrocede la cabeza lectora.

---

### 1.2 ¿Qué hace que una máquina sea universal?

Una máquina de Turing $U$ es **universal** (Turing, 1936; Sipser, 2012, §4.2; Hopcroft, Motwani y Ullman, 2007, §9.2.3) cuando cumple simultáneamente dos propiedades fundamentales:

1. **Programabilidad mediante entrada codificada (no comportamiento fijo):** $U$ no tiene codificada en sus transiciones la lógica de un problema específico $L_0$, sino que recibe en su cinta la descripción finita $\langle M, w \rangle$ de **otra máquina arbitraria $M$** junto con su entrada $w$. Sus transiciones implementan un *intérprete general* que lee las reglas de $M$ como datos y actualiza la configuración simulada de $M$.
2. **Completitud del modelo simulado (clase completa de las MT):** El dominio de descripciones $\langle M \rangle$ que $U$ es capaz de interpretar y emular fielmente abarca **cualquier Máquina de Turing arbitraria $M$** (con cinta de lectura/escritura ilimitada, desplazamiento bidireccional de la cabeza y potencialmente sin garantía de detención), cumpliendo exactamente:
   - $U(\langle M, w \rangle)$ **acepta** si y sólo si $M(w)$ acepta;
   - $U(\langle M, w \rangle)$ **rechaza** si y sólo si $M(w)$ rechaza;
   - $U(\langle M, w \rangle)$ **no se detiene** si y sólo si $M(w)$ no se detiene.

En consecuencia, el lenguaje aceptado por una MTU es el lenguaje universal $L_u = A_{\text{TM}} = \{\langle M, w \rangle \mid M \text{ es una MT y } M \text{ acepta } w\}$, que es **recursivamente enumerable (RE) pero no recursivo**.

---

### 1.3 ¿Pueden considerarse máquinas de Turing universales?

**Conclusión explícita: NO.** Ninguna de las dos implementaciones (`DFAtoTuringMachine` ni `Turing-Machine-TM-that-simulates-DFA`) es una Máquina de Turing Universal.

Aunque **sí reciben la descripción de otra máquina como entrada** (es decir, no tienen fijo un único AFD en sus transiciones, por lo que actúan como un *simulador universal restringido a AFD* que decide el lenguaje $A_{\text{DFA}} = \{\langle D, w \rangle \mid D \text{ es un AFD y } D \text{ acepta } w\}$), **incumplen el requisito esencial de universalidad computacional**, ya que el modelo que emulan está estrictamente limitado a autómatas finitos deterministas:

| Criterio de comparación | MT simuladoras de AFD (`dankolesnikov`, `HaiTrieuNg`) | Máquina de Turing Universal (MTU) |
| :--- | :--- | :--- |
| **Descripción aceptada como entrada** | Sólo $\langle D, w \rangle$ donde $D$ es un AFD (reglas de 3 campos: `origen, lee, destino`). | Cualquier $\langle M, w \rangle$ donde $M$ es una MT arbitraria (reglas de 5 campos: `origen, lee, destino, escribe, movimiento`). |
| **Escritura en la cinta simulada** | **Imposible.** Sólo tachan el símbolo leído de $w$ para avanzar al siguiente. | **Completa.** Sobrescriben la celda bajo la cabeza con cualquier símbolo de $\Gamma$ (incluido el blanco $B$). |
| **Movimiento de cabeza simulada** | **Unidireccional (sólo derecha).** Consumen $w$ una sola vez de izquierda a derecha. | **Bidireccional (`L`, `R` y opcionalmente `S`).** Pueden releer celdas previas y expandir la cinta dinámicamente a ambos lados. |
| **Criterio de aceptación** | Exige agotar toda la entrada $w$ y terminar en $q \in F$. | Acepta en cuanto $M$ entra/se detiene en un estado $q \in F$, sin requerir haber leído toda la entrada (Hopcroft et al., 2007, §8.2.5). |
| **Clase de lenguajes simulables** | Únicamente lenguajes **regulares** (Tipo 3 en la jerarquía de Chomsky). No pueden simular ni siquiera $0^n 1^n$ o palíndromos. | Todos los lenguajes **recursivamente enumerables** (Tipo 0), incluyendo lenguajes libres de contexto, sensibles al contexto y funciones computables. |
| **Lenguaje que deciden / reconocen** | Deciden $A_{\text{DFA}}$, que es **recursivo** (siempre se detienen). | Reconocen $A_{\text{TM}} = L_u$, que es **recursivamente enumerable pero indecidible** (no siempre se detienen). |

En síntesis, ambas máquinas son **decisores para $A_{\text{DFA}}$**, no Máquinas de Turing Universales. Confundir la simulación parametrizada de un modelo finito (AFD) con la universalidad de Turing equivale a confundir el poder de cómputo de los lenguajes regulares con el de los procedimientos efectivos generales.

---

## 2. Ejercicio teórico (Ejercicio 461 de la Lista 8)

### Enunciado

> Demuestre que el lenguaje
> $$L = \{ \langle M, x \rangle \mid M \text{ es un AFD y } M \text{ se detiene al procesar } x \}$$
> es **recursivo** (decidible). Describa un algoritmo que, dada la pareja $\langle M, x \rangle$, siempre termine y responda **sí** o **no**, y argumente por qué se detiene.

### Teorema

El lenguaje $L = \{ \langle M, x \rangle \mid M \text{ es un AFD y } M \text{ se detiene al procesar } x \}$ es **recursivo** (es decir, existe una Máquina de Turing decisora $D$ tal que $L(D) = L$ y $D$ se detiene en un número finito de pasos para toda entrada $z \in \Sigma_{\text{cod}}^*$).

### Demostración constructiva

Considérese un esquema estándar de codificación finita $\langle M, x \rangle$ para parejas formadas por la especificación de un autómata finito determinista $M = (Q, \Sigma, \delta, q_0, F)$ y una cadena $x = a_1 a_2 \cdots a_n \in \Sigma^*$ de longitud $n = |x| \ge 0$.

#### Paso 1. Descripción del algoritmo decisor $D$

Ante cualquier cadena de entrada arbitraria $z$:

1. **Verificación sintáctica y estructural de $\langle M, x \rangle$:**
   $D$ analiza $z$ para comprobar si tiene la forma válida $\langle M, x \rangle$ y si $M = (Q, \Sigma, \delta, q_0, F)$ satisface la definición formal de AFD:
   - $Q$ es un conjunto finito no vacío de estados y $\Sigma$ es un alfabeto finito no vacío;
   - $q_0 \in Q$ y $F \subseteq Q$;
   - La tabla de transiciones $\delta$ define a lo sumo un estado destino $\delta(q, a) \in Q$ para cada par $(q, a) \in Q \times \Sigma$ (determinismo estricto, sin transiciones $\lambda$ y, si se exige AFD completo, exactamente un destino por par);
   - Todos los símbolos de la cadena $x$ pertenecen a $\Sigma$.
   - Si cualquiera de estas condiciones falla, $D$ **rechaza y se detiene**.

2. **Simulación acotada de $M$ sobre $x$:**
   Si $\langle M, x \rangle$ es una codificación válida de un AFD y una entrada $x = a_1 a_2 \cdots a_n$:
   - Inicializa el estado simulado $q \leftarrow q_0$ y el índice de lectura $i \leftarrow 1$.
   - Mientras $i \le n$:
     - Busca la transición $\delta(q, a_i)$ en la descripción de $M$.
     - Si $\delta(q, a_i)$ no está definida (en el convenio de AFD con función parcial), $M$ se detiene inmediatamente por bloqueo: salir del ciclo.
     - En caso contrario, actualiza $q \leftarrow \delta(q, a_i)$ e incrementa $i \leftarrow i + 1$.
   - Al concluir el ciclo, $M$ ha terminado de procesar $x$ y se ha detenido: $D$ **acepta y se detiene**.

#### Paso 2. Correctitud

- **Si $z \in L$:** Entonces $z = \langle M, x \rangle$ codifica correctamente un AFD $M$ y una entrada $x \in \Sigma^*$ sobre la cual $M$ se detiene. El Paso 1 valida exitosamente la codificación y el Paso 2 simula $M$ sobre $x$ hasta su detención, por lo que $D$ **acepta**.
- **Si $z \notin L$:** Como **todo AFD válido se detiene sobre cualquier entrada finita $x \in \Sigma^*$**, la única manera de que $z \notin L$ es que $z$ no sea una codificación válida de una pareja $\langle M, x \rangle$ con $M$ un AFD y $x \in \Sigma^*$. En todos esos casos el Paso 1 detecta el error y $D$ **rechaza**.

*(Nota: incluso bajo una formalización donde el Paso 2 simule explícitamente $M$ sobre $x$, todo AFD se detiene sobre toda entrada finita, de modo que $L$ coincide exactamente con el conjunto de codificaciones sintácticamente válidas de pares $\langle \text{AFD}, x \rangle$ con $x \in \Sigma^*$.)*

#### Paso 3. Argumento de detención (por qué $D$ siempre termina)

¿Cuántos pasos puede dar como máximo un AFD $M$ sobre una entrada de longitud $|x| = n$?

- Un AFD **no posee transiciones vacías ($\lambda$)**, no puede dejar su cabeza lectora detenida ni moverla hacia la izquierda, y su función de transición es determinista.
- Por consiguiente, **cada transición de $M$ consume exactamente un símbolo de $x$** avanzando una posición hacia la derecha.
- Si $\delta$ es una función total, $M$ ejecuta **exactamente $|x| = n$ transiciones** y se detiene al alcanzar el final de $x$. Si $\delta$ se permite parcial, $M$ se detiene tras **a lo sumo $|x| = n$ transiciones**.
- En cuanto al decisor $D$:
  - El Paso 1 recorre la codificación finita $z$ un número acotado de veces (tiempo polinomial en $|z|$) para verificar sintaxis, pertenencia y determinismo.
  - El Paso 2 realiza **a lo sumo $|x|$ iteraciones**, y cada búsqueda en la tabla finita $\delta$ toma tiempo $O(|\langle M \rangle|)$.
- En total, $D$ termina siempre en tiempo finito $O(|z|^2)$ (o $O(|\langle M \rangle| \cdot (|x| + 1))$) para **toda entrada $z$**, sin posibilidad de ciclo infinito.

Por tanto, $D$ es un decisor para $L$, lo que demuestra que **$L$ es un lenguaje recursivo** $\blacksquare$.

*(Contraste teórico relevante: si en el enunciado se sustituye «AFD» por «MT», el lenguaje resultante $HALT_{\text{TM}} = \{\langle M, x \rangle \mid M \text{ es una MT y } M \text{ se detiene en } x\}$ deja de ser recursivo —es el problema de la detención de Turing, indecidible— precisamente porque una MT puede retroceder su cabeza y reescribir la cinta sin una cota a priori en función de $|x|$.)*
