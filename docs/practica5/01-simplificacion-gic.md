# Ejercicio 1 (Alcance Previo a Forma Normal): Simplificación de una Gramática Independiente del Contexto

> [!IMPORTANT]
> **Alcance ajustado al avance del curso y recursos disponibles:**
> - **Incluido en este documento:** captura de una **gramática propia** en formato `.jff` de JFLAP 7.1 que incluye producciones $\lambda$, producciones unitarias y símbolos inútiles; verificación de que es Independiente del Contexto (*Test for Grammar Type*); simplificación paso a paso (eliminación de producciones $\lambda$, eliminación de producciones unitarias y eliminación de símbolos inútiles); comprobación de equivalencia con cinco cadenas que pertenecen al lenguaje y cinco que no pertenecen (*Brute Force Parse*); y guardado en `.jff` de la gramática original y cada etapa simplificada.
> - **Omitido por no haberse visto aún en clase:** el paso a la **Forma Normal de Chomsky (FNC)**, el análisis con **CYK Parse** y su árbol de derivación, la explicación de $\lambda$ en FNC, así como todo el **Ejercicio 2** (Forma Normal de Greibach, Forma de Backus-Naur y comparación entre formas).
> - **Pendiente por recurso externo no entregado aún:** los enunciados de los **ejercicios 341 y 343 de la Lista 5** (y 344 para el Ejercicio 2), ya que el profesor aún no ha proporcionado la Lista 5. Cuando se reciba, se pueden procesar con exactamente el mismo flujo en [`src/gramaticas.py`](../../src/gramaticas.py) y JFLAP 7.1.

![Simplificación de la gramática propia previa a Forma Normal](../../evidencias/practica5/04_simplificacion_gramatica_propia.svg)

---

## 1. Definición de la Gramática Propia $G_0$

Se diseña la gramática $G_0 = (V, \Sigma, P, S)$ con:
- **Variables:** $V = \{S, A, B, C, D, U\}$
- **Terminales:** $\Sigma = \{a, b\}$
- **Símbolo inicial:** $S$
- **Producciones $P$:**
  - $S \to A \mid D$
  - $A \to aAb \mid aBb$
  - $B \to C$
  - $C \to b \mid \lambda$
  - $D \to aD$
  - $U \to aU \mid b$

### Requisitos estructurales cubiertos en $G_0$
1. **Producción $\lambda$:** $C \to \lambda$, lo que hace anulables tanto a $C$ como a $B$ (mediante $B \to C \Rightarrow \lambda$).
2. **Producciones unitarias:** $S \to A$, $S \to D$ y $B \to C$.
3. **Símbolos inútiles:**
   - **$D$ es no generador:** solo cuenta con la regla recursiva $D \to aD$ sin caso base terminal, por lo que no existe $w \in \Sigma^*$ tal que $D \Rightarrow^* w$.
   - **$U$ es inalcanzable desde $S$:** ninguna derivación $S \Rightarrow^* \alpha$ contiene a $U$.
4. **Lenguaje generado (independiente del contexto, no regular):**
   $$L(G_0) = \{ a^n b^n \mid n \ge 1 \} \cup \{ a^n b^{n+1} \mid n \ge 1 \} = \{ a^n b^m \mid n \ge 1,\; m \in \{n, n+1\} \}$$

### Archivos `.jff` compatibles con JFLAP 7.1
- Original: [`gramaticas/practica5/gramatica_propia_original.jff`](../../gramaticas/practica5/gramatica_propia_original.jff)
- Tras Etapa 1 (sin $\lambda$): [`gramaticas/practica5/gramatica_propia_etapa1_sin_lambda.jff`](../../gramaticas/practica5/gramatica_propia_etapa1_sin_lambda.jff)
- Tras Etapa 2 (sin unitarias): [`gramaticas/practica5/gramatica_propia_etapa2_sin_unitarias.jff`](../../gramaticas/practica5/gramatica_propia_etapa2_sin_unitarias.jff)
- Simplificada final (Etapa 3, sin símbolos inútiles): [`gramaticas/practica5/gramatica_propia_simplificada.jff`](../../gramaticas/practica5/gramatica_propia_simplificada.jff)

---

## 2. Verificación de Tipo de Gramática (*Test for Grammar Type*)

De acuerdo con la jerarquía de Chomsky (Chomsky, 1956; Hopcroft, Motwani & Ullman, 2007, Cap. 5; Linz, 2017, Sec. 5.1), una gramática es **Independiente del Contexto (Tipo 2)** si todas sus producciones tienen la forma $A \to \alpha$ con $A \in V$ y $\alpha \in (V \cup \Sigma)^*$.

- En $G_0$, cada lado izquierdo es una única variable en $V = \{S, A, B, C, D, U\}$, por lo que **`es_gic = True`**.
- Existen reglas no lineales ($A \to aAb$ y $A \to aBb$ tienen terminales a ambos lados de la variable), por lo que **no es regular** (`es_regular = False`).
- Resultado verificado por [`verificar_tipo_gic`](../../src/gramaticas.py) y reproducible abriendo `gramatica_propia_original.jff` en JFLAP 7.1 → **Test → Test for Grammar Type**.

---

## 3. Etapas de Simplificación (Orden de *Transform Grammar* en JFLAP 7.1, hasta antes de FNC)

Siguiendo el procedimiento estándar documentado en **Hopcroft, Motwani y Ullman (2007, Sección 7.1 «Formas normales para las gramáticas independientes del contexto», pp. 253–269)**, **Linz (2017, Sección 6.1 «Methods for Transforming Grammars»)** y **Rodger y Finley (2006)**, las simplificaciones previas se ejecutan en tres etapas estrictas:

### Etapa 1. Eliminación de producciones $\lambda$
1. **Cálculo de variables anulables ($N_\lambda = \{X \in V \mid X \Rightarrow^* \lambda\}$):**
   - Ronda 0 (directas): $C \in N_\lambda$ porque existe $C \to \lambda$.
   - Ronda 1 (propagación): $B \in N_\lambda$ porque existe $B \to C$ con $C \in N_\lambda$.
   - Ronda 2 (punto fijo): ni $A$ (sus reglas contienen terminales $a, b$) ni $S$ ni $D$ ni $U$ son anulables.
   - Resultado: $N_\lambda = \{B, C\}$. Como $S \notin N_\lambda$, $\lambda \notin L(G_0)$ y la eliminación preserva exactamente todo el lenguaje $L(G_1) = L(G_0)$.
2. **Sustitución de variables anulables y retiro de producciones $\lambda$:**
   - De $A \to aBb$ con $B \in N_\lambda$ se añade la producción $A \to ab$.
   - Se elimina $C \to \lambda$ (y no se introduce $B \to \lambda$).
   - **Gramática resultante $G_1$:**
     - $S \to A \mid D$
     - $A \to aAb \mid aBb \mid ab$
     - $B \to C$
     - $C \to b$
     - $D \to aD$
     - $U \to aU \mid b$

### Etapa 2. Eliminación de producciones unitarias
1. **Producciones unitarias detectadas en $G_1$:** $S \to A$, $S \to D$ y $B \to C$.
2. **Clausuras de pares unitarios ($U(X) = \{Y \in V \mid X \Rightarrow^*_{\text{unit}} Y\}$):**
   - $U(S) = \{S, A, D\}$
   - $U(A) = \{A\}$
   - $U(B) = \{B, C\}$
   - $U(C) = \{C\}$
   - $U(D) = \{D\}$
   - $U(U) = \{U\}$
3. **Herencia de producciones no unitarias:**
   - $S$ hereda las producciones no unitarias de $A$ ($aAb, aBb, ab$) y de $D$ ($aD$).
   - $B$ hereda la producción no unitaria de $C$ ($b$).
   - **Gramática resultante $G_2$:**
     - $S \to aAb \mid aBb \mid ab \mid aD$
     - $A \to aAb \mid aBb \mid ab$
     - $B \to b$
     - $C \to b$ *(ahora queda inalcanzable desde $S$)*
     - $D \to aD$
     - $U \to aU \mid b$

### Etapa 3. Eliminación de símbolos inútiles
El orden obligatorio (Hopcroft et al., 2007, Sec. 7.1.2) es eliminar **primero** los símbolos no generadores y **después** los símbolos inalcanzables:
1. **Paso 3a — Símbolos generadores ($V_{\text{gen}}$):**
   - Derivan cadenas terminales: $S$ (por $ab$), $A$ (por $ab$), $B$ (por $b$), $C$ (por $b$) y $U$ (por $b$).
   - **$D$ es no generador** porque su única regla $D \to aD$ nunca termina. Se eliminan $D$ y las producciones $S \to aD$ y $D \to aD$.
2. **Paso 3b — Símbolos alcanzables desde $S$ ($V_{\text{alc}}$):**
   - Desde $S \to aAb \mid aBb \mid ab$ se alcanzan $\{S, A, B\}$ y los terminales $\{a, b\}$.
   - **$C$ y $U$ son inalcanzables** desde $S$, por lo que se eliminan junto con $C \to b$ y $U \to aU \mid b$.
3. **Gramática simplificada final $G_{\text{simp}}$ (sin $\lambda$, sin unitarias, sin símbolos inútiles):**
   - $S \to aAb \mid aBb \mid ab$
   - $A \to aAb \mid aBb \mid ab$
   - $B \to b$

*(Aquí concluye la simplificación previa a la Forma Normal de Chomsky.)*

---

## 4. Comprobación de Equivalencia ($G_0 \equiv G_{\text{simp}}$)

Se validaron **cinco cadenas que pertenecen al lenguaje** y **cinco cadenas que no pertenecen** en ambas gramáticas mediante derivación por fuerza bruta (`analizar_fuerza_bruta`, equivalente a *Multiple Brute Force Parse* de JFLAP 7.1), verificada automáticamente en [`tests/test_practica5.py`](../../tests/test_practica5.py):

| # | Cadena $w$ | ¿$w \in L$? | Resultado en $G_0$ | Resultado en $G_{\text{simp}}$ | Derivación izquierda testigo en $G_{\text{simp}}$ |
| :-: | :--- | :-: | :-: | :-: | :--- |
| 1 | `ab` | Sí ($n=1, m=1$) | Aceptada | Aceptada | $S \Rightarrow ab$ |
| 2 | `abb` | Sí ($n=1, m=2$) | Aceptada | Aceptada | $S \Rightarrow aBb \Rightarrow abb$ |
| 3 | `aabb` | Sí ($n=2, m=2$) | Aceptada | Aceptada | $S \Rightarrow aAb \Rightarrow aabb$ |
| 4 | `aabbb` | Sí ($n=2, m=3$) | Aceptada | Aceptada | $S \Rightarrow aAb \Rightarrow aaBbb \Rightarrow aabbb$ |
| 5 | `aaabbb` | Sí ($n=3, m=3$) | Aceptada | Aceptada | $S \Rightarrow aAb \Rightarrow aaAbb \Rightarrow aaabbb$ |
| 6 | `λ` (vacía) | No ($n=0$) | Rechazada | Rechazada | — |
| 7 | `a` | No ($m=0$) | Rechazada | Rechazada | — |
| 8 | `b` | No ($n=0$) | Rechazada | Rechazada | — |
| 9 | `ba` | No (orden inverso) | Rechazada | Rechazada | — |
| 10 | `aab` | No ($m < n$) | Rechazada | Rechazada | — |

---

## 5. Instrucciones para Confirmar en JFLAP 7.1

1. Abra [`gramaticas/practica5/gramatica_propia_original.jff`](../../gramaticas/practica5/gramatica_propia_original.jff) en JFLAP 7.1.
2. En el menú **Test → Test for Grammar Type** confirme que JFLAP clasifica la gramática como *Context-Free Grammar*.
3. En **Convert → Transform Grammar** avance las tres primeras etapas (*Remove Lambda Productions*, *Remove Unit Productions* y *Remove Useless Productions*), deteniéndose antes del paso a *Chomsky Normal Form*.
4. En **Input → Multiple Brute Force Parse** ejecute las 10 cadenas de la tabla anterior tanto en `gramatica_propia_original.jff` como en `gramatica_propia_simplificada.jff` para verificar la coincidencia exacta de aceptación y rechazo.
