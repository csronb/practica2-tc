# Práctica 10 · Introducción: Problemas Decidibles, Indecidibles y Máquinas de Turing

**Teoría de la Computación · ESCOM — IPN**

---

## 1. Problemas de decisión como lenguajes formales

En la Teoría de la Computación, un **problema computacional de decisión** es una pregunta con respuesta binaria (*sí* o *no*) sobre un conjunto de instancias bien formadas. Al fijar una codificación finita $\langle I \rangle \in \Sigma^*$ para cada instancia $I$, todo problema de decisión se identifica de manera exacta con un **lenguaje formal**:

$$L = \{ \langle I \rangle \in \Sigma^* \mid \text{la respuesta para la instancia } I \text{ es «sí»} \}.$$

Esta equivalencia permite estudiar la solubilidad algorítmica de problemas matemáticos, lógicos y de ingeniería de software mediante los modelos formales de la jerarquía de Chomsky y, en su nivel más general, mediante la **Máquina de Turing (MT)** introducida por Alan M. Turing (1936). Por la **tesis de Church–Turing** (Sipser, 2012, §3.3), nuestra noción intuitiva de *algoritmo* coincide exactamente con la clase de procedimientos ejecutables por una Máquina de Turing.

---

## 2. Reconocer vs. decidir un lenguaje

Sea $M = (Q, \Sigma, \Gamma, \delta, q_0, B, F)$ una Máquina de Turing determinista (Hopcroft, Motwani y Ullman, 2007, §8.2; Sipser, 2012, §3.1). Al recibir una cadena de entrada $w \in \Sigma^*$, la ejecución de $M$ sobre $w$ puede terminar en exactamente uno de tres comportamientos posibles:

1. **Aceptar:** $M$ se detiene alcanzando un estado de aceptación $q \in F$.
2. **Rechazar:** $M$ se detiene en un estado no final $q \notin F$ (ya sea en un estado explícito $q_{\text{rej}}$ o en una configuración sin transición definida).
3. **No detenerse (ciclar / divergir):** $M$ ejecuta una sucesión infinita de transiciones sin alcanzar nunca una configuración de parada.

Esta tricotomía define la distinción fundamental entre dos clases de lenguajes:

| Clase de lenguaje | Nombre alternativo | Requisito sobre la MT $M$ | Comportamiento con $w \in L$ | Comportamiento con $w \notin L$ |
| :--- | :--- | :--- | :--- | :--- |
| **Decidible** | **Recursivo** (Turing-decidible) | Existe un **decisor** $M$ que **siempre se detiene** con toda entrada $w \in \Sigma^*$. | Se detiene y **acepta**. | Se detiene y **rechaza**. |
| **Reconocible** | **Recursivamente enumerable (RE)** (Turing-reconocible) | Existe un **reconocedor** $M$ tal que $L(M) = L$. | Se detiene y **acepta**. | Se detiene y rechaza, **o bien entra en ciclo infinito**. |
| **No reconocible** | Fuera de RE | No existe ninguna MT que acepte exactamente las cadenas de $L$. | — | — |

Todo lenguaje decidible es reconocible, pero la inclusión es estricta: existen lenguajes reconocibles que **no son decidibles**, como el lenguaje universal $A_{\text{TM}} = \{\langle M, w \rangle \mid M \text{ es una MT y } M \text{ acepta } w\}$ y el **problema de la detención** (*Halting Problem*) $H_{\text{TM}} = \{\langle M, w \rangle \mid M \text{ se detiene con entrada } w\}$ (Turing, 1936; Sipser, 2012, §4.2). Además, existen lenguajes que ni siquiera son reconocibles, como el complemento $\overline{A_{\text{TM}}}$.

---

## 3. Importancia de demostrar la detención

Una simulación en un simulador de Máquinas de Turing (como **AUTECH**, JFLAP o el simulador del repositorio) únicamente verifica el comportamiento sobre el conjunto finito de cadenas probadas; **no constituye por sí sola una demostración** de que la máquina se detenga con cualquier entrada $w \in \Sigma^*$. De hecho, debido a la indecidibilidad de $H_{\text{TM}}$, no existe ningún algoritmo general que inspeccione una MT arbitraria y determine automáticamente si se detiene con toda entrada.

Por ello, para demostrar que un problema es **decidible**, es indispensable aportar un **argumento matemático de terminación** —por ejemplo, una función variante acotada inferiormente que decrece estrictamente en cada pasada, o una cota explícita $T(|w|)$ sobre el número máximo de pasadas o pasos en función de la longitud $n = |w|$— que garantice la parada para toda cadena de $\Sigma^*$.

A lo largo de esta práctica:
- En el **[Ejercicio 1](01-detencion-mt-autech.md)** se diseñan, simulan en AUTECH y demuestran formalmente dos máquinas decididoras junto con sus variantes reconocedoras que no siempre se detienen.
- En el **[Ejercicio 2](02-modelado-problemas-computacionales.md)** se modelan dos problemas computacionales clásicos (**Problema de la mochila 0/1** y **Problema de los jarrones**) como lenguajes de decisión, distinguiendo con precisión entre **decidibilidad** y **eficiencia** (Sipser, 2012, cap. 7).
- En el **[Ejercicio 3](03-teoria-computacion-y-compiladores.md)** se vinculan todos los modelos del curso (autómatas finitos, gramáticas independientes del contexto, autómatas con pila, máquinas de Turing e indecidibilidad vía el Teorema de Rice) con las seis fases de un compilador moderno (Aho, Lam, Sethi y Ullman, 2007).
