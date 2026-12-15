# Teoría de la Computación — Práctica 10

**Instituto Politécnico Nacional · Escuela Superior de Cómputo (ESCOM)**

| Campo | Información |
| :--- | :--- |
| **Alumno** | César Octavio Navarro Bahena |
| **Boleta** | `2023630464` |
| **Grupo** | `4CM4` |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Profesor** | M. en C. Gabriel Hurtado Avilés |
| **Entrega** | Práctica 10 — Etiqueta `practica10` |

---

## Práctica 10: Uso de la herramienta AUTECH para identificar la detención de una máquina de Turing en problemas decidibles y modelado de problemas computacionales con la Teoría de la Computación

Repositorio con la introducción sobre decidibilidad e indecidibilidad, el análisis formal y simulado en **AUTECH** de **dos Máquinas de Turing decididoras** ($L_1 = \{w \in \{0,1\}^* \mid n_0(w) = n_1(w)\}$ y $L_2 = \{a^n b^n c^n \mid n \ge 0\}$) junto con sus **variantes reconocedoras no decididoras** ($M_1^{\text{loop}}$ y $M_2^{\text{loop}}$, verificando el aviso `Simulación no concluyente` tras 500 pasos) y demostraciones de detención acotada (Ejercicio 1), el **modelado como lenguajes de decisión** del **Problema de la mochila 0/1** (MT, NP-completo) y el **Problema de los jarrones** (grafo de estados / AFD importado y probado en AUTECH + criterio de Bézout en tiempo polinomial) distinguiendo decidibilidad vs. eficiencia (Ejercicio 2), y la **relación entre la Teoría de la Computación y las seis fases de un compilador** —incluyendo el AFD de identificadores probado en AUTECH, gramática no ambigua de expresiones aritméticas y demostración de indecidibilidad vía el Teorema de Rice— (Ejercicio 3), todo respaldado por modelos ejecutables, **12 capturas reales de AUTECH**, **3 diagramas SVG**, **2 archivos `.jff`** y **320 pruebas automatizadas en `pytest`**.

### Documentación y evidencias de la Práctica 10

| Recurso | Ubicación | Contenido |
| :--- | :--- | :--- |
| **Introducción** | [`docs/practica10/00-introduccion.md`](docs/practica10/00-introduccion.md) | Problemas de decisión como lenguajes, reconocer vs. decidir, problema de la detención e importancia de demostrar la terminación. |
| **Ejercicio 1 (MT y detención en AUTECH)** | [`docs/practica10/01-detencion-mt-autech.md`](docs/practica10/01-detencion-mt-autech.md) | Tuplas, tablas $\delta$, simulaciones (≥ 5 aceptadas y ≥ 5 rechazadas con casos límite), 8 capturas reales de AUTECH (Simulación, Grafo y bucles de 500 pasos), argumentos formales de detención $O(n^2)$ y diferencia entre reconocer y decidir. |
| **Ejercicio 2 (Modelado de problemas)** | [`docs/practica10/02-modelado-problemas-computacionales.md`](docs/practica10/02-modelado-problemas-computacionales.md) | Formulación como problemas de decisión, codificación binaria, modelado, pseudocódigo, 2 capturas de AUTECH + SVG del grafo de jarrones, decidibilidad y contraste **decidible vs. eficiente** para **Mochila 0/1** (MT, NP-completo) y **Jarrones** (grafo/AFD + Euclides/Bézout en P). |
| **Ejercicio 3 (Compiladores, Conclusiones y APA)** | [`docs/practica10/03-teoria-computacion-y-compiladores.md`](docs/practica10/03-teoria-computacion-y-compiladores.md) | Seis fases del compilador (Aho et al., 2007), sustento teórico (ER/AFD, GIC/ADP, Teorema de Rice), ejemplos concretos (identificadores en AUTECH con 2 capturas, gramática aritmética con derivación/árbol SVG y código muerto indecidible), discusión, conclusiones y referencias APA 7.ª ed. |
| **Archivos `.jff` (AUTECH / JFLAP)** | [`automatas/practica10/`](automatas/practica10/) | `ej2_afd_jarrones_4_3.jff` (14 estados, 50 transiciones) y `ej3_afd_identificadores.jff` (3 estados, 9 transiciones) importados y validados en AUTECH. |
| **Evidencias visuales (15)** | [`evidencias/practica10/`](evidencias/practica10/) | **12 capturas reales de AUTECH** (8 de Máquinas de Turing del Ej. 1, 2 del AFD de jarrones del Ej. 2 y 2 del AFD de identificadores del Ej. 3) + **3 diagramas SVG vectoriales**. |
| **Código de verificación y pruebas** | [`src/practica10_modelos.py`](src/practica10_modelos.py) · [`tests/test_practica10.py`](tests/test_practica10.py) | Modelos ejecutables de los Ejercicios 1, 2 y 3 + 33 pruebas nuevas (**320 pruebas** acumuladas en el repositorio). |
| **Bibliografía (APA 7.ª ed.)** | [`docs/bibliografia.md`](docs/bibliografia.md) | Referencias completas del curso y de la Práctica 10. |

---

## Cómo ejecutar el software y las pruebas

### En contenedor Docker (entorno del curso)

```bash
docker compose up -d --build          # Levantar el contenedor
docker compose exec teoria bash       # Entrar al contenedor
pytest -q                             # Ejecutar las 320 pruebas (Prácticas 2–10)
python src/practica10_modelos.py      # Regenerar los diagramas SVG de la Práctica 10
```

### Interfaz gráfica Flet

```bash
python src/app.py                     # Abre la interfaz interactiva en Flet (AF, GIC, ADP, MT y MTU)
```

---

## Prácticas anteriores en este repositorio

| Práctica | Etiqueta Git | Documentación | Pruebas |
| :--- | :---: | :--- | :--- |
| **Práctica 9** — Emulación MT y MTU en JFLAP | `practica9` | [`docs/practica9/01-analisis-universalidad-y-teorico.md`](docs/practica9/01-analisis-universalidad-y-teorico.md) · [`02-mtu-jflap-y-simulaciones.md`](docs/practica9/02-mtu-jflap-y-simulaciones.md) · [`03-software-mtu-y-conclusiones.md`](docs/practica9/03-software-mtu-y-conclusiones.md) | [`tests/test_practica9.py`](tests/test_practica9.py) |
| **Práctica 8** — Máquinas de Turing y simulador | `practica8` | [`docs/practica8/01-maquinas-turing-jflap.md`](docs/practica8/01-maquinas-turing-jflap.md) · [`02-simulador-turing.md`](docs/practica8/02-simulador-turing.md) | [`tests/test_practica8.py`](tests/test_practica8.py) |
| **Práctica 7** — Equivalencia GIC ↔ ADP | `practica7` | [`docs/practica7/01-equivalencia-jflap.md`](docs/practica7/01-equivalencia-jflap.md) · [`02-software-equivalencia.md`](docs/practica7/02-software-equivalencia.md) | [`tests/test_practica7.py`](tests/test_practica7.py) |
| **Práctica 6** — Autómatas de pila | `practica6` | [`docs/practica6/01-automatas-pila-jflap.md`](docs/practica6/01-automatas-pila-jflap.md) · [`02-simulador-pda.md`](docs/practica6/02-simulador-pda.md) | [`tests/test_practica6.py`](tests/test_practica6.py) |
| **Práctica 5** — Lienzo interactivo y GIC | `practica5` | [`docs/practica5/01-simplificacion-gic.md`](docs/practica5/01-simplificacion-gic.md) · [`02-visualizacion-software.md`](docs/practica5/02-visualizacion-software.md) | [`tests/test_practica5.py`](tests/test_practica5.py) |
| **Práctica 4** — Teorema de Kleene y validadores | `practica4` | [`docs/practica4/`](docs/practica4/) | [`tests/test_practica4.py`](tests/test_practica4.py) |
| **Práctica 3** — AFN-λ, subconjuntos y minimización | `practica3` | [`docs/practica3/`](docs/practica3/) | [`tests/test_practica3.py`](tests/test_practica3.py) |
| **Práctica 2** — Simulador base y JFLAP | — | [`docs/01-entorno.md`](docs/01-entorno.md) · [`03-simulador.md`](docs/03-simulador.md) | [`tests/test_practica2.py`](tests/test_practica2.py) |
| **Práctica 1** — Cadenas y lenguajes | — | [github.com/csronb/practica1-tc](https://github.com/csronb/practica1-tc) | — |
