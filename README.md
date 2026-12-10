# Teoría de la Computación — Práctica 7

**Instituto Politécnico Nacional · Escuela Superior de Cómputo (ESCOM)**

| Campo | Información |
| :--- | :--- |
| **Alumno** | César Octavio Navarro Bahena |
| **Boleta** | `2023630464` |
| **Grupo** | `4CM4` |
| **Carrera** | Ingeniería en Sistemas Computacionales (Plan 2020) |
| **Profesor** | M. en C. Gabriel Hurtado Avilés |
| **Entrega** | Práctica 7 — Etiqueta `practica7` |

---

## Práctica 7: Equivalencia entre GIC y Autómatas de Pila

Repositorio con la resolución paso a paso en JFLAP (Lista 6 de 2027-1 y ejemplo de clase), la extensión del software interactivo en Python/Flet reutilizando el lienzo de la Práctica 5 y el simulador de pila de la Práctica 6, ambos puntajes adicionales y la suite automatizada en `pytest` (CI en Python 3.11, 3.12 y 3.13).

### Documentación y evidencias

| Recurso | Ubicación | Contenido |
| :--- | :--- | :--- |
| **Ejercicio 1 (JFLAP)** | [`docs/practica7/01-equivalencia-jflap.md`](docs/practica7/01-equivalencia-jflap.md) | Ejemplo de clase (3 modelos), ADP → GIC (Ej. 368 y 369 + normalización JFLAP), GIC → ADP (Ej. 377–380) y puntaje adicional (ADP original $a^n b^{n+1}$). |
| **Ejercicio 2 (Software)** | [`docs/practica7/02-software-equivalencia.md`](docs/practica7/02-software-equivalencia.md) | Conversión GIC → ADP, analizador Earley, simulación paso a paso, reporte (`ACEPTADA`/`RECHAZADA`/`INCONCLUSO`/`DISCREPANCIA`) y conversión inversa ADP → GIC (extra). |
| **Autómatas `.jff`** | [`automatas/practica7/`](automatas/practica7/) | 18 archivos `.jff` de ADP (modelos originales, convertidos y copias normalizadas para *Convert to Grammar*). |
| **Gramáticas `.jff`** | [`gramaticas/practica7/`](gramaticas/practica7/) | 8 archivos `.jff` de GIC compatibles con JFLAP 7.1. |
| **Evidencias visuales** | [`evidencias/practica7/`](evidencias/practica7/) | 5 diagramas SVG numerados/coloreados y 3 capturas reales de la app Flet. |
| **Código fuente** | [`src/equivalencia_gic_pda.py`](src/equivalencia_gic_pda.py), [`src/practica7_catalogo.py`](src/practica7_catalogo.py), [`src/equivalencia_ui.py`](src/equivalencia_ui.py) | Lógica pura separada de la interfaz Flet ([`src/app.py`](src/app.py)). |
| **Pruebas y verificación** | [`tests/test_practica7.py`](tests/test_practica7.py) · [`extras/comprobar_practica7.sh`](extras/comprobar_practica7.sh) | 24 pruebas nuevas (**190 pruebas** acumuladas en el repositorio). |
| **Bibliografía (APA 7.ª ed.)** | [`docs/bibliografia.md`](docs/bibliografia.md) | Referencias completas del curso y de la práctica. |

---

## Cómo ejecutar el software y las pruebas

### En contenedor Docker (entorno del curso)

```bash
docker compose up -d --build          # Levantar el contenedor
docker compose exec teoria bash       # Entrar al contenedor
bash extras/comprobar_practica7.sh    # Verificación completa de la Práctica 7
pytest -q                             # Ejecutar las 190 pruebas (Prácticas 2–7)
```

### Interfaz gráfica Flet

```bash
python src/app.py                     # Abre en http://localhost:8550
```

En la sección superior (**Práctica 7 — Equivalencia entre GIC y ADP**):

1. **Definir o cargar:** elige un caso precargado (Ejemplo de clase, Ej. 368, 369, 377–380 o Autómata original), importa un `.jff` o escribe una GIC (`S -> aSb | λ` o BNF `<S> ::= ...`).
2. **Convertir:** usa **`Convertir GIC → ADP y Dibujar`** para ver el ADP en el lienzo y su correspondencia numerada/coloreada, **`Convertir ADP → GIC (Inversa Extra)`** o **`Normalizar ADP para JFLAP`**.
3. **Simular y comparar:** ingresa una cadena y pulsa **`Simular y Comparar`** para ver la derivación izquierda y avanzar/retroceder transición por transición con la **Pila en Vivo**, o pulsa **`Generar Reporte Comparativo`** para evaluar un lote completo.

---

## Prácticas anteriores en este repositorio

| Práctica | Etiqueta Git | Documentación | Pruebas |
| :--- | :---: | :--- | :--- |
| **Práctica 6** — Autómatas de pila | `practica6` | [`docs/practica6/01-automatas-pila-jflap.md`](docs/practica6/01-automatas-pila-jflap.md) · [`02-simulador-pda.md`](docs/practica6/02-simulador-pda.md) | [`tests/test_practica6.py`](tests/test_practica6.py) |
| **Práctica 5** — Lienzo interactivo y GIC | `practica5` | [`docs/practica5/01-simplificacion-gic.md`](docs/practica5/01-simplificacion-gic.md) · [`02-visualizacion-software.md`](docs/practica5/02-visualizacion-software.md) | [`tests/test_practica5.py`](tests/test_practica5.py) |
| **Práctica 4** — Teorema de Kleene y validadores | `practica4` | [`docs/practica4/`](docs/practica4/) | [`tests/test_practica4.py`](tests/test_practica4.py) |
| **Práctica 3** — AFN-λ, subconjuntos y minimización | `practica3` | [`docs/practica3/`](docs/practica3/) | [`tests/test_practica3.py`](tests/test_practica3.py) |
| **Práctica 2** — Simulador base y JFLAP | — | [`docs/01-entorno.md`](docs/01-entorno.md) · [`03-simulador.md`](docs/03-simulador.md) | [`tests/test_practica2.py`](tests/test_practica2.py) |
| **Práctica 1** — Cadenas y lenguajes | — | [github.com/csronb/practica1-tc](https://github.com/csronb/practica1-tc) | — |
