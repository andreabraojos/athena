# Experimentos de recuperación léxica — 27 de octubre de 2026

## Alcance y protocolo

Comparamos tres formas de preparar las palabras para el mismo buscador.
Se mantuvieron las cinco preguntas de `questions.md`, sus referencias,
los cinco documentos, sus 23 fragmentos y la regla de puntuación.

La puntuación suma uno por cada palabra de la pregunta que aparece en el
fragmento. Una palabra repetida en la pregunta puede sumar varias veces;
repetirla en el fragmento no añade puntos. No se compara su posición.
La misma preparación se aplica a preguntas y fragmentos.

`retrieve` devuelve los 23 resultados ordenados de mayor a menor
puntuación. Los empates conservan el orden original: documentos por nombre
y secciones según su posición. Para esta comparación observamos solo los
tres primeros resultados; no se añadió un filtro a `retrieve`.

La medida es cuántas referencias seleccionadas aparecen entre esos tres
resultados. Las referencias no son una lista exhaustiva de todos los
fragmentos útiles ni el único conjunto posible para responder. Esta
medida no determina por sí sola si se podría producir una respuesta correcta.

## Variantes

- V0: minúsculas y separación por espacios, `text.lower().split()`.
- V1: minúsculas y extracción con `re.findall(r"\w+", text.lower())`.
  Se conservan letras acentuadas, números y guiones bajos; los demás
  caracteres actúan como separadores. No son tokens de un modelo.
- V2: V1 seguida de un filtro que excluye estas palabras:
  `de`, `el`, `la`, `los`, `las`, `un`, `una`, `y`, `a`, `en`, `por`,
  `para`, `que`, `qué`, `es`.

V1 se probó después de observar problemas de signos y Markdown en V0.
V2 se probó después de observar coincidencias de palabras frecuentes en V1.
En cada paso cambió únicamente la preparación de palabras; no se cambiaron
las preguntas ni las referencias. Son experimentos de desarrollo sobre
estos cinco casos, no una validación independiente de generalización.

## Resultados observados

Cada fracción indica referencias recuperadas entre los tres primeros
resultados / referencias seleccionadas para el caso.

| Caso | V0: espacios | V1: expresión regular | V2: expresión regular y filtro |
|---|---:|---:|---:|
| Q01 — LIFO | 0/1 | 1/1 | 0/1 |
| Q02 — Queue frente a stack | 1/1 | 1/1 | 1/1 |
| Q03 — Array y linked list | 1/3 | 1/3 | 1/3 |
| Q04 — Paréntesis | 1/1 | 0/1 | 0/1 |
| Casos con todas sus referencias, Q01–Q04 | 2/4 | 2/4 | 1/4 |

Q05 no tiene referencias relevantes y no se incluye en esas fracciones.
En las tres variantes se devolvieron 23 resultados con puntuación cero.
Los tres primeros fueron `arrays.md::0`, `arrays.md::1` y `arrays.md::2`
por el desempate basado en el orden original, no por aportar evidencia.
No hay un mecanismo de abstención y no se generaron respuestas.

Posiciones de las referencias en la lista completa, contando desde uno:

| Caso y referencia | V0 | V1 | V2 |
|---|---:|---:|---:|
| Q01 — `stacks_queues.md::0` | 5 | 1 | 4 |
| Q02 — `stacks_queues.md::3` | 1 | 1 | 2 |
| Q03 — `arrays.md::1` | 14 | 15 | 10 |
| Q03 — `arrays.md::2` | 3 | 3 | 1 |
| Q03 — `linked_lists.md::2` | 16 | 18 | 5 |
| Q04 — `balanced_parentheses_exercise.md::1` | 3 | 5 | 6 |

## Decisión y límites

Conservamos V1, sin el filtro de palabras frecuentes, como versión
provisional. V2 empeoró la cobertura completa de referencias de 2/4 a 1/4.
V1 corrigió el caso de LIFO, pero perdió la referencia de Q04 entre los tres
primeros; no mejoró la cobertura completa global respecto a V0.

La restauración de V1 se ejecutó de nuevo y reprodujo sus resultados.
Las variantes de control se reconstruyeron en memoria sin modificar los
archivos del buscador. Las comprobaciones y la evaluación se ejecutaron
durante la sesión del 27 de octubre; en esa fecha no había un evaluador
persistente ni pruebas del buscador guardadas. Las tres pruebas persistentes
de fragmentación pasaron, pero no miden la calidad de la búsqueda.

No se han evaluado generación de respuestas, latencia ni coste. No hay
embeddings ni integración con Athena. Al cerrar esa sesión, el siguiente
paso era guardar pruebas del buscador y un evaluador reproducible.

## Actualización de pruebas — 2 de noviembre de 2026

Se añadieron tres pruebas persistentes en `test_retrieval.py` para la
preparación de palabras, la puntuación independiente de su posición y la
ordenación descendente. Pasan junto con las tres pruebas de fragmentación:
seis en total. No se cambió el código del buscador ni las referencias.

Esta actualización no es una nueva medición de Q01–Q05 ni modifica las
tablas anteriores. El evaluador reproducible de esas preguntas sigue
pendiente. El comando para ejecutar las pruebas está en `../README.md`.

## Avance del evaluador — 6 de noviembre de 2026

Se guardaron las funciones `get_result_ids`, `compare_references` y
`compare_top_three` en `../evaluate_retrieval.py`. Se comprobaron durante
la sesión la extracción de identificadores, las referencias encontradas
y faltantes, los casos vacíos y el límite de tres resultados: una referencia
cuarta no se cuenta como encontrada. Una comprobación puntual con la
pregunta y referencia existentes de Q01 devolvió su referencia en `found`.

Al cerrar el bloque del 6 de noviembre, estas funciones no leían el dataset
ni ejecutaban automáticamente Q01–Q05. Todavía no tenían pruebas
persistentes; las seis pruebas guardadas de fragmentación y búsqueda
pasaban, pero no las cubrían.
Las listas vacías al comparar Q05 no se interpretan como éxito ni abstención.
El tratamiento separado de Q05 en un informe ejecutable sigue pendiente.

No se modificaron búsqueda, corpus, preguntas ni referencias. No se
recalcularon las tablas anteriores ni se evaluaron respuestas generadas.
El próximo paso está anotado en `../README.md`: pruebas de las nuevas
funciones, lectura de los casos existentes y conexión del informe.

## Pruebas persistentes del evaluador — 7 de noviembre de 2026

Se guardaron tres pruebas en `../test_evaluate_retrieval.py`: conservación
del orden al extraer identificadores, separación de referencias encontradas
y faltantes, e inclusión de la tercera referencia y exclusión de la cuarta.
Pasan junto con las seis pruebas anteriores: nueve en total.

Las pruebas usan datos ficticios. No se modificaron funciones, corpus,
preguntas ni referencias, y no se recalcularon las tablas de recuperación.
El comando reproducible de pruebas está documentado en `../README.md`.
No es un comando de evaluación completa de las cinco preguntas.

El lector del dataset y el informe ejecutable siguen pendientes. Q05 no
tiene todavía un tratamiento en un informe ejecutable, ni se afirma
abstención. El siguiente bloque comenzará la lectura de los casos existentes,
sin cambiar preguntas o referencias para mejorar los resultados.
