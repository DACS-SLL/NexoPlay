# Intérprete local de NexoPlay

Servicio FastAPI que transforma texto en intenciones y parámetros JSON. Utiliza un modelo existente en Ollama; Express valida de nuevo el comando y ejecuta sus plantillas SPARQL sobre Fuseki. El intérprete no genera SPARQL, no modifica el grafo y no inventa fichas o recomendaciones.

## Preparar el entorno

Python 3.11 o superior, Node.js 22 o superior, Fuseki y Ollama. El modelo predeterminado es `lfm3:1.7b`, ya instalado en el equipo utilizado para esta integración. Se verificaron sus capacidades de salida estructurada y la opción `think: false` mediante la API local de Ollama.

Desde la raíz del repositorio:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r interprete/requirements.txt
npm --prefix backend ci
```

Comprobar modelos con `ollama list`. En otro equipo que todavía no tenga el elegido, descargarlo expresamente con `ollama pull lfm3:1.7b`. El servicio no descarga modelos automáticamente. Ollama debe estar disponible en `http://127.0.0.1:11435`.

Crear `interprete/.env` a partir de su plantilla si se necesitan valores distintos de los predeterminados. Las variables del proceso tienen prioridad; las claves de Steam, IGDB y RAWG no se utilizan aquí.

| Variable | Predeterminado |
|---|---|
| `LLM_BACKEND_ORIGIN` | `http://127.0.0.1:3000` |
| `LLM_OLLAMA_ORIGIN` | `http://127.0.0.1:11435` |
| `LLM_MODELO` | `lfm3:1.7b` |
| `LLM_TIMEOUT_SEGUNDOS` | 150, entre 5 y 150 |
| `LLM_CACHE_SEGUNDOS` | 120, entre 0 y 600 |
| `INTERPRETADOR_TOKEN` | Opcional; si se establece, debe coincidir con el de Express. |

En `backend/.env`, configurar:

```dotenv
HOST=127.0.0.1
PORT=3000
FUSEKI_QUERY_URL=http://127.0.0.1:3030/nexoplay/query
INTERPRETADOR_URL=http://127.0.0.1:3001/interpretar
INTERPRETADOR_TIMEOUT_MS=180000
INTERPRETADOR_TOKEN=
```

Los `.env` están excluidos de Git. Dejar `INTERPRETADOR_URL` vacío deshabilita sólo la interpretación, conservando búsquedas, recomendaciones y comparación por API.

## Iniciar

Se usa un Ollama dedicado en el puerto 11435 para no interferir con otras aplicaciones que utilicen el puerto 11434. Los modelos se leen del mismo directorio local. Si no hay otro consumidor, se puede apuntar `LLM_OLLAMA_ORIGIN` a la instancia existente en 11434.

En una terminal independiente, configurar sólo ese proceso e iniciar Ollama:

```powershell
$env:OLLAMA_HOST='127.0.0.1:11435'
$env:OLLAMA_MAX_LOADED_MODELS='1'
$env:OLLAMA_NUM_PARALLEL='1'
ollama serve
```

En otras tres terminales, desde la raíz y con el entorno Python activado donde corresponda:

```powershell
fuseki-server --localhost --file=resultados/catalogo/catalogo_integrado.ttl /nexoplay
```

```powershell
npm --prefix backend start
```

```powershell
python -m uvicorn interprete.app:app --host 127.0.0.1 --port 3001 --no-access-log
```

`GET http://127.0.0.1:3001/salud` comprueba acceso al catálogo y presencia del modelo configurado; no genera una respuesta con el modelo. Si se configura token, incluir `Authorization: Bearer …` también en esta comprobación. La documentación del servicio está en `/docs`.

El endpoint que consumirá la interfaz sigue siendo el de Express:

```powershell
$consulta = @{ texto='Quiero un juego cooperativo para PC' } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:3000/api/interpretar -Method Post -ContentType application/json -Body $consulta
```

## Contrato y funcionamiento

El servicio consulta las opciones y todas las páginas de juegos del backend, hasta 1000 registros, con caché temporal. Así interpreta contra el dataset activo, no contra una copia RDF que podría estar desactualizada. Sólo envía al modelo el vocabulario y hasta ocho referencias de títulos pertinentes; no envía las descripciones completas ni las claves externas.

Un normalizador vincula las preferencias explícitas a etiquetas y sinónimos controlados del vocabulario activo. Excluye los títulos mencionados al identificar filtros y pide aclaración si hay más de un valor por criterio. Por ejemplo, `co-op` corresponde a `Cooperativo`; un juego que tenga “Racing” en su título no añade automáticamente el filtro carreras.

Ollama devuelve únicamente `intencion` y `referencias`: no regenera los filtros conocidos. Las expresiones explícitas de ficha, similares o comparación restringen las intenciones permitidas. El código resuelve referencias exactas y únicas contra los candidatos reales, conserva las preferencias y valida el comando antes de enviarlo a Express. Esta separación reduce la cantidad de texto generado y evita inventar o descartar filtros. El contrato público del intérprete sigue siendo:

```json
{"intencion":"buscar","parametros":{"plataforma":"PCWindows","modo":"Cooperativo"}}
{"intencion":"ficha","parametros":{"id":"HollowKnight"}}
{"intencion":"relacionados","parametros":{"id":"HollowKnight","modo":"Cooperativo"}}
{"intencion":"comparar","parametros":{"ids":["HollowKnight","Celeste"]}}
{"intencion":"aclarar","mensaje":"¿Qué plataforma quieres usar?"}
```

Express valida IDs, opciones y cantidad de juegos y añade `resultado` con datos reales. Un ID inexistente o una preferencia desconocida se convierte en aclaración. Las recomendaciones siguen usando el motor de afinidad del backend; el modelo no calcula puntuaciones.

Las referencias de nombres son candidatos de interpretación, no enlaces de identidad RDF. La coincidencia textual nunca genera `owl:sameAs` ni fusiona recursos. No se envía al modelo un ID fuera de los candidatos ni se acepta uno inventado en su respuesta.

La selección de títulos, normalización de filtros y validación son deterministas; la clasificación de intención y referencias usa el LLM. Es una interpretación híbrida, no un chatbot libre. Las preferencias deben corresponder a etiquetas o sinónimos soportados; esta etapa no hace búsqueda vectorial de descripciones ni infiere mecánicas no modeladas. Los pedidos de precios/requisitos/juego cruzado, determinadas exclusiones o alternativas y seguimientos sin contexto se aclaran antes de generar.

## Límites de esta etapa

- Cada petición es independiente. “¿Y para Switch?” pide la consulta completa; aún no hay memoria conversacional.
- Se admite un valor por filtro y combinación AND. Las alternativas o exclusiones requieren otra etapa del contrato.
- Las aclaraciones se redactan con plantillas del servicio; no afirman resultados sin consultarlos. Las fichas, listas, comparación y motivos se devuelven como datos estructurados del backend; todavía no hay una segunda generación de explicaciones libres.
- Una generación a la vez por proceso; solicitudes concurrentes reciben un error de ocupado en lugar de saturar el equipo. El backend lo presenta como indisponibilidad temporal.
- El tiempo de respuesta depende del equipo, la carga y si el modelo está cargado. La primera generación puede tardar cerca de un minuto. El timeout del intérprete debe ser menor que el de Express. La integración futura con Angular deberá ajustar el timeout de su proxy, actualmente pensado para consultas rápidas.
- Angular no se modifica en esta etapa. Su contrato cliente deberá incorporar la intención `comparar` y las nuevas vistas antes de presentar ese resultado en el chat.

## Errores

El servicio devuelve errores sanitizados: 400 para entrada inválida, 401 si falta el token configurado, 413 para cuerpos mayores de 8 KB, 429 si ya genera otra petición, 502 para salida inválida o truncada y 503 para catálogo/modelo indisponibles. El servicio no registra las consultas ni devuelve cuerpos internos de error; el evaluador guarda sólo sus casos fijos de demostración.

Express conserva `INTERPRETADOR_NO_CONFIGURADO` cuando falta la URL; usa `INTERPRETADOR_NO_DISPONIBLE` si el servicio no responde o está ocupado y `INTERPRETACION_INVALIDA` si incumple el contrato. `INTERPRETADOR_TIMEOUT_MS` permite de 1000 a 180000 ms.

## Pruebas

Casos sin proveedores externos, con respuestas HTTP simuladas para catálogo y modelo:

```powershell
python -m unittest discover -s interprete/tests -v
```

Las suites anteriores siguen disponibles: `python -m unittest discover -s tests -v`, `npm --prefix backend test` con la muestra de cinco juegos y `npm --prefix backend run test:ampliado` con los 200 juegos. El backend incluye pruebas de las nuevas intenciones, filtros y fallos del cliente del intérprete.

Para ejecutar una evaluación explícita con los servicios reales activos:

```powershell
python -m interprete.evaluar --api http://127.0.0.1:3000
```

Genera `resultados/evaluacion_llm.json`: casos fijos de búsqueda, ficha, similares, comparación, aclaraciones y entradas fuera de alcance, con tiempos de respuesta. Es una evaluación de demostración; no estima precisión general del modelo. El archivo distingue el resultado esperado y el obtenido. Algunos casos de alcance se resuelven antes del LLM.

Referencias: [JSON estructurado en Ollama](https://docs.ollama.com/capabilities/structured-outputs), [API de chat y controles de generación](https://docs.ollama.com/api/chat), [modelo LFM3 1.7B](https://ollama.com/library/lfm3:1.7b) y [configuración FastAPI](https://fastapi.tiangolo.com/advanced/settings/).

## Resultado verificado

54 pruebas automatizadas aprobadas (17 de importadores/RDF, 15 del intérprete, 17 del backend y 5 del catálogo ampliado). Además se validaron los nueve casos reales con `lfm3:1.7b`; el caso de aventura en Switch se repitió después de corregir su normalización, con historial conservado en el reporte.

Con el modelo ya cargado, las consultas que generaron salida tardaron aproximadamente de 5 a 15 segundos en el equipo de referencia; las aclaraciones resueltas por reglas fueron inmediatas. No es una garantía de rendimiento general ni una medición de arranque frío. No se ha integrado ni probado Angular.

[Reporte de pruebas](../resultados/pruebas_interprete.json) · [Evaluación real e historial](../resultados/evaluacion_llm.json). Para repetir sólo fallos conservando intentos: `python -m interprete.evaluar --api http://127.0.0.1:3000 --reintentar-fallidos`.
