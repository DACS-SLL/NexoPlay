# Contrato de la API de NexoPlay

Propuesta implementada para revisión de Rodrigo Tineo y Daniel. Las respuestas de la API usan JSON y las rutas parten de `/api`. Express sirve los archivos de `public/` desde la raíz del mismo origen cuando se incorpora la interfaz.

## Inicio local

Desde la raíz del repositorio, con Node.js 22+ y [Apache Jena Fuseki](https://jena.apache.org/documentation/fuseki2/fuseki-server.html) instalado. La integración se verificó con Fuseki 5.6.0 y Java 21.

```bash
fuseki-server --localhost --file=resultados/catalogo/catalogo_integrado.ttl /nexoplay
```

El catálogo de la aplicación contiene 200 videojuegos y se puede cargar sin credenciales. La [guía del catálogo ampliado](Catalogo_Ampliado.md) explica cómo actualizarlo con IGDB. La muestra anterior de cinco juegos sigue en `resultados/apis/catalogo_integrado.ttl`; su enriquecimiento con Steam, IGDB, RAWG y Wikidata se describe en la [guía de pruebas locales](Guia_Pruebas_Locales.md). Para comprobar una importación aparte, usa `--salida resultados/mi_prueba` con el importador y carga su `catalogo_integrado.ttl` en Fuseki. Después de cambiar de catálogo, reinicia Fuseki con el nuevo Turtle. El backend usa `/nexoplay/query` para las consultas de lectura.

En otra terminal, desde la raíz:

```bash
npm --prefix backend ci
cp backend/.env.example backend/.env
npm --prefix backend start
curl http://127.0.0.1:3000/api/salud
```

| Variable | Uso |
| --- | --- |
| `HOST`, `PORT` | Dirección de Express, por defecto `127.0.0.1:3000`. |
| `FUSEKI_QUERY_URL` | Endpoint de lectura, por defecto `http://127.0.0.1:3030/nexoplay/query`. |
| `INTERPRETADOR_URL` | Endpoint HTTP del servicio de Daniel. Si está vacío, las demás rutas siguen operativas. |
| `INTERPRETADOR_TOKEN` | Token opcional enviado al servicio de interpretación mediante `Authorization: Bearer …`. |
| `INTERPRETADOR_TIMEOUT_MS` | Timeout del servicio, 180000 ms por defecto; entre 1000 y 180000. |

Las variables del proceso tienen prioridad sobre `backend/.env`. El archivo `.env` se excluye de Git.

## Rutas y respuestas

| Método y ruta | Respuesta |
| --- | --- |
| `GET /api/salud` | `{"estado":"ok","catalogo":"disponible"}` si Fuseki responde y contiene videojuegos. |
| `GET /api/opciones` | `{genero, plataforma, modo}`, cada campo con un arreglo de `{id, nombre}`. |
| `GET /api/juegos` | `{items, limite, offset, hayMas, total}`. `total` cuenta todos los títulos que cumplen los mismos filtros. Cada elemento contiene `id`, `nombre`, `fechaLanzamiento` y opcionalmente `portada` e `idSteam`. |
| `GET /api/juegos/:id` | Ficha con `id`, `nombre`, `descripcion`, `fechaLanzamiento`, `fechaPrimerLanzamiento`, `idSteam`, `idRAWG`, `idIGDB`, `portada`, `imagenFondo`, `idiomaDescripcion`, `fuentes`, `enlacesExternos`, `generos`, `plataformas`, `modos`, `desarrolladores` y `distribuidores`. |
| `GET /api/juegos/:id/relacionados` | `{id, items, total, limite, offset, hayMas, metodo}`. Cada elemento incluye ficha resumida, `puntuacion`, `motivos`, `detalle` y `coincidencias` de géneros compatibles con el consumidor anterior. Admite filtros `genero`, `plataforma`, `modo` y paginación. |
| `GET /api/comparar?ids=HollowKnight,Celeste` | Comparación de dos o tres IDs distintos: `ids`, `juegos`, `criterios`, `generosSemanticosComunes` y `advertencias`. |
| `POST /api/interpretar` | Recibe `{"texto":"Busca un juego cooperativo"}`. Devuelve la intención, parámetros y resultado, o una solicitud de aclaración. |

Los IDs son valores de `nexo:identificador`, distinguen mayúsculas y admiten letras ASCII, dígitos, guion y guion bajo. En la ficha, las relaciones se devuelven como arreglos de `{id, nombre}`, las fuentes y enlaces externos como arreglos de URL, y los escalares opcionales ausentes como `null`. Todos los valores escalares presentes son cadenas. Los enlaces externos provienen de `rdfs:seeAlso` e incluyen referencias documentales y candidatos de Wikidata.

Los títulos nuevos tienen IDs como `JuegoIGDB14`; los cinco IDs anteriores se conservan. La fecha de presentación `fechaLanzamiento` prioriza el valor curado y usa `fechaPrimerLanzamiento` de IGDB sólo si falta. Este último puede corresponder a otra región o plataforma y se mantiene en una propiedad RDF distinta. `idiomaDescripcion = "en"` identifica el texto original de IGDB, sin traducción automática. Los juegos pueden carecer de Steam App ID y conservar su portada IGDB.

La búsqueda acepta `q` (fragmento de nombre, hasta 120 caracteres, independiente de mayúsculas), `genero`, `plataforma` y `modo` (IDs de opciones), `limite` (1–50, predeterminado 20) y `offset` (0–10000, predeterminado 0). Combina filtros con AND y ordena por nombre e ID. El filtro de género incluye subgéneros. Una búsqueda sin resultados devuelve `items: []`.

Las recomendaciones excluyen el origen y requieren género relacionado o desarrollador común. Se ordenan por puntos de afinidad: géneros 55 %, modos 20 %, desarrolladores 15 % y plataformas 10 %. Cada criterio usa Jaccard; géneros toma el máximo entre coincidencia directa y la mitad de la coincidencia con ancestros, sin sumar ambos caminos. No son probabilidades. El límite predeterminado es 12 y los empates se resuelven por ID. Los filtros de preferencias son obligatorios y no se relajan. La [especificación de recomendaciones y comparación](Recomendaciones_Comparacion.md) explica las fórmulas, evidencias y datos faltantes.

La comparación recibe `ids` separados por comas, conserva el orden y exige dos o tres IDs válidos y distintos. Devuelve 400 ante cantidades o formatos incorrectos y 404 si falta algún videojuego. Sus criterios distinguen valores iguales, diferentes, incompletos o desconocidos; no interpreta la falta de datos como ausencia confirmada.

```bash
curl 'http://127.0.0.1:3000/api/juegos?modo=Cooperativo&plataforma=PCWindows'
curl 'http://127.0.0.1:3000/api/juegos/HollowKnight'
curl 'http://127.0.0.1:3000/api/juegos/HollowKnight/relacionados'
```

## Integración con el servicio de Daniel

Express reenvía el texto validado al endpoint de Daniel como `POST` con `Content-Type: application/json`. Acepta texto de 1 a 500 caracteres tras recortar espacios, con un cuerpo de hasta 8 KB. El servicio devuelve exactamente una de estas estructuras:

```json
{"intencion":"buscar","parametros":{"modo":"Cooperativo"}}
{"intencion":"ficha","parametros":{"id":"HollowKnight"}}
{"intencion":"relacionados","parametros":{"id":"HollowKnight"}}
{"intencion":"relacionados","parametros":{"id":"HollowKnight","modo":"Cooperativo"}}
{"intencion":"comparar","parametros":{"ids":["HollowKnight","Celeste"]}}
{"intencion":"aclarar","mensaje":"¿En qué plataforma quieres jugar?"}
```

`buscar` admite los mismos filtros de contenido que la ruta GET, con la paginación predeterminada. `relacionados` admite `id` y filtros opcionales `genero`, `plataforma` y `modo`. `comparar` exige dos o tres IDs distintos en un arreglo. Express valida los parámetros y añade `resultado` con la respuesta de la ruta equivalente. Si un ID no existe o una opción no pertenece al catálogo, responde con una aclaración. `aclarar` se devuelve directamente. El [intérprete local FastAPI/Ollama](../interprete/README.md) recibe texto y produce datos estructurados; Express ejecuta exclusivamente sus plantillas de lectura. Esta etapa no mantiene historial ni genera explicaciones libres a partir de los resultados.

## Errores

Formato común: `{"error":{"codigo":"PARAMETROS_INVALIDOS","mensaje":"Hay parámetros inválidos. Revisa: limite."}}`.

| Estado HTTP | Códigos |
| --- | --- |
| 400 | `PARAMETROS_INVALIDOS` |
| 404 | `JUEGO_NO_ENCONTRADO`, `RUTA_NO_ENCONTRADA` |
| 413 | `CUERPO_DEMASIADO_GRANDE` |
| 500 | `ERROR_INTERNO` |
| 502 | `INTERPRETACION_INVALIDA` |
| 503 | `FUSEKI_NO_DISPONIBLE`, `CATALOGO_VACIO`, `INTERPRETADOR_NO_CONFIGURADO`, `INTERPRETADOR_NO_DISPONIBLE` |

## Pruebas de integración

Con Fuseki iniciado y el catálogo integrado de cinco juegos publicado en `resultados/apis/catalogo_integrado.ttl`:

```bash
TEST_FUSEKI_QUERY_URL=http://127.0.0.1:3030/nexoplay/query npm --prefix backend test
```

Las pruebas levantan Express en puertos locales temporales y consultan el Fuseki indicado. Usan un servidor de prueba para el intérprete de Daniel y un archivo HTML temporal para verificar el servicio de la futura interfaz.
