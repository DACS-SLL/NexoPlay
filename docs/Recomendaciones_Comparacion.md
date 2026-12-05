# Recomendaciones explicables y comparación

Esta etapa implementa RF-05 y RF-06 en el backend. No cambia ni compila Angular y no necesita un LLM para calcular resultados. Los datos se recuperan de Fuseki mediante `consultas/perfiles.rq`; el módulo `backend/recomendaciones.js` calcula afinidad y comparación sobre esas relaciones.

## RF-05: recomendaciones

El sistema recomienda videojuegos distintos del origen, explica las relaciones que los conectan y permite restringir género, plataforma y modo. Los filtros son obligatorios: no se relajan automáticamente para completar una página.

```http
GET /api/juegos/HollowKnight/relacionados?plataforma=PCWindows&modo=Cooperativo&limite=5&offset=0
```

| Parámetro | Regla |
|---|---|
| `genero` | ID del catálogo; incluye los subgéneros del género seleccionado. |
| `plataforma` | ID exacto de plataforma. |
| `modo` | ID exacto de modo de juego. |
| `limite` | De 1 a 50; predeterminado 12. |
| `offset` | De 0 a 10000; predeterminado 0. |

Una opción desconocida, un parámetro adicional o una paginación inválida devuelve HTTP 400. Un juego de origen inexistente devuelve 404. Una selección válida sin coincidencias devuelve 200 con `items: []` y `total: 0`.

### Cálculo

Sólo son candidatos los juegos que compartan algún género directo o relacionado por jerarquía, o un desarrollador identificado por el mismo ID. Compartir únicamente plataforma o modo no basta. Los nombres parecidos de empresas no establecen identidad.

Se utiliza Jaccard: cantidad de IDs compartidos dividida entre la cantidad de IDs distintos en la unión. Con datos ausentes la contribución es cero y se marca `datosDisponibles: false`; eso expresa falta de evidencia, no una incompatibilidad demostrada.

| Criterio | Peso | Cálculo |
|---|---:|---|
| Géneros | 55 % | Máximo entre Jaccard de géneros directos y la mitad del Jaccard con sus ancestros. |
| Modos | 20 % | Jaccard de modos registrados. |
| Desarrolladores | 15 % | Jaccard de identificadores de desarrolladores. |
| Plataformas | 10 % | Jaccard de plataformas registradas. |

Los pesos son una decisión inicial del proyecto. La puntuación suma las contribuciones ponderadas en una escala de 0 a 100 **puntos**, no una probabilidad de que el usuario disfrute el juego. No se redistribuyen pesos cuando faltan datos, por lo que una ficha incompleta puede obtener menos puntos. Compartir muchos géneros no garantiza el primer puesto: Jaccard considera también los géneros que no coinciden.

Los ancestros no se suman como puntos adicionales al camino directo; se elige el mejor de los dos valores. Los caminos y triples duplicados se deduplican por ID antes del cálculo. Los empates se resuelven por ID con ordenación estable. Primero se calculan y ordenan todos los candidatos elegibles y después se aplica la paginación.

### Respuesta

```text
{
  id, items, total, limite, offset, hayMas,
  metodo: { version, pesos, escala, generos, candidatos }
}
```

Cada elemento contiene `id`, `nombre`, `fechaLanzamiento`, `portada`, `idSteam`, `puntuacion`, `motivos` y `detalle`. `detalle` expone por criterio el peso, la similitud, los puntos y las coincidencias que respaldan el resultado. Los géneros distinguen `directas` y `jerarquicas`.

Se conserva `coincidencias` como lista de géneros `{id, nombre}` para mantener compatible el consumidor actual. Las coincidencias de modos, plataformas y desarrolladores están en `detalle`; no se mezclan con géneros en ese campo anterior.

Las empresas curadas y las importadas con otros identificadores sólo coinciden cuando comparten una identificación consolidada en el grafo. Una etiqueta igual por sí sola no suma puntos: cualquier reconciliación de esos recursos requiere evidencia y revisión del modelo.

## RF-06: comparación

El sistema compara dos o tres videojuegos distintos, conserva el orden de selección y devuelve sus características, coincidencias y diferencias registradas.

```http
GET /api/comparar?ids=HollowKnight,Celeste
GET /api/comparar?ids=Terraria,Portal2,StardewValley
```

`ids` es una cadena de IDs separados por comas, sin espacios. Una selección duplicada, de menos de dos o más de tres títulos, IDs inválidos, parámetros repetidos o campos adicionales devuelve 400. Si alguno de los IDs válidos no existe, devuelve 404; no se entrega una comparación incompleta.

```text
{
  ids,
  juegos: [resúmenes con fechas, portada y características],
  criterios: [{ campo, etiqueta, comunes, porJuego, estado }],
  generosSemanticosComunes,
  advertencias
}
```

Los criterios son géneros directos, modos, plataformas, desarrolladores y distribuidores. Cada `porJuego` contiene `id`, `valores`, `datosDisponibles` y `exclusivos`. Estos últimos son valores registrados sólo en ese juego dentro de la selección; no son una afirmación de exclusividad universal. Con tres juegos, `comunes` exige coincidencia entre los tres; una coincidencia sólo entre dos sigue visible en sus valores, pero no se declara común a todos.

| Estado | Significado |
|---|---|
| `iguales` | Todos tienen valores y sus conjuntos registrados son iguales. |
| `diferentes` | Todos tienen valores y hay diferencias entre los conjuntos. |
| `incompleto` | Al menos un juego carece de datos del criterio. |
| `sin_datos` | Ninguno tiene datos del criterio. |

`generosSemanticosComunes` muestra las coincidencias por jerarquía que no son géneros directos comunes a todos. Las fechas conservan la distinción entre la fecha curada y el primer lanzamiento de IGDB. La comparación no declara ganadores ni deduce juego cruzado, requisitos de hardware o disponibilidad comercial actual.

## Pruebas reproducibles

Python, desde la raíz y con las dependencias instaladas:

```powershell
python -m unittest discover -s tests -v
```

Para los casos del motor y la compatibilidad con la muestra inicial, cargar `resultados/apis/catalogo_integrado.ttl` en un Fuseki local y ejecutar:

```powershell
$env:TEST_FUSEKI_QUERY_URL='http://127.0.0.1:3031/nexoplay/query'
npm --prefix backend test
```

Para la integración con 200 juegos, cargar `resultados/catalogo/catalogo_integrado.ttl` en otra instancia de Fuseki:

```powershell
$env:TEST_FUSEKI_QUERY_URL='http://127.0.0.1:3032/nexoplay/query'
npm --prefix backend run test:ampliado
```

Los números de puerto son ejemplos. Cada suite levanta y cierra Express en puertos temporales. Los casos con datos reales comprueban conteos y portadas, ausencia de duplicados, fechas, orden y explicación de recomendaciones, filtros obligatorios, comparación de dos y tres títulos, errores y entradas malformadas. No se consultan proveedores externos durante estas pruebas.

Resultado de esta etapa: 35 pruebas aprobadas y ninguna fallida u omitida (17 Python, 13 backend y motor, 5 integración ampliada). El [reporte de ejecución](../resultados/pruebas_catalogo_backend.json) recoge el alcance y las observaciones. Las instancias temporales de Fuseki se cerraron al finalizar; Angular no se ejecutó ni se modificó.
