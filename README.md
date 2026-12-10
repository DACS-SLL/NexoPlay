# NexoPlay - descubrimiento de videojuegos con Web Semántica

Proyecto final del curso **Web Semántica y Ontologías** (Ingeniería de Software, 2026-2).

**Problema.** La información sobre un videojuego está repartida entre varias tiendas y bases de datos (Steam, IGDB, RAWG, Wikidata), y cada una usa sus propios identificadores y su propia clasificación. Por eso cuesta encontrar juegos parecidos a uno que ya te gustó y explicar en qué se parecen. NexoPlay representa el dominio con una ontología OWL, guarda el catálogo en RDF, lo consulta con SPARQL sobre Apache Jena Fuseki y lo enriquece con fuentes externas. Muestra todo en una aplicación web que busca, filtra, explica relaciones entre juegos y cita la fuente de cada dato.

## Mapa de requisitos del examen final

| Requisito | Dónde está |
|---|---|
| 5.1 Ontología (≥5 clases, propiedades de objeto y de datos, ≥5 individuos) | [ontologia/nexoplay.owl](ontologia/nexoplay.owl), guardada desde Protégé: 6 clases, propiedades de objeto y de datos, y los individuos de la muestra. Capturas en [docs/capturas](docs/capturas). Ampliación del catálogo en [ontologia/catalogo_extension.ttl](ontologia/catalogo_extension.ttl). |
| 5.2 Datos RDF en Turtle | [datos/nexoplay.ttl](datos/nexoplay.ttl) con 5 juegos curados y [resultados/catalogo/catalogo_integrado.ttl](resultados/catalogo/catalogo_integrado.ttl) con 200 juegos reales y su procedencia. |
| 5.3 Alineación y vinculación | [datos/correspondencias.ttl](datos/correspondencias.ttl): `nexo:Videojuego rdfs:subClassOf cat:JuegoDigital`, 1 `owl:equivalentClass`, 2 `rdfs:subPropertyOf` y 3 `owl:sameAs`, cada una justificada con anotaciones; no se declara `owl:equivalentProperty` porque los dominios no coinciden (ver [Justificación de las correspondencias](#justificación-de-las-correspondencias)). Los enlaces externos usan `rdfs:seeAlso`. |
| 5.4 Consultas SPARQL (≥4) | Las de la aplicación están en [consultas/](consultas): búsqueda, ficha, relacionados, opciones, conteo, perfiles y salud. Las de evaluación (Q1–Q5) están en [src/prueba_rdflib.py](src/prueba_rdflib.py), con evidencia en [resultados/salida_prueba.txt](resultados/salida_prueba.txt) y [resultados/reporte_ejecucion.html](resultados/reporte_ejecucion.html). |
| 5.5 Fuente externa (API REST y endpoint SPARQL) | APIs REST de Steam, IGDB y RAWG, y endpoint SPARQL de Wikidata, en [src/clientes_apis.py](src/clientes_apis.py), [src/integrar_catalogo.py](src/integrar_catalogo.py) y [src/ampliar_catalogo.py](src/ampliar_catalogo.py). |
| 5.6 Aplicación | [backend/](backend) en Express sobre Fuseki, [frontend/](frontend) en Angular SSR y, opcionalmente, el intérprete de lenguaje natural en [interprete/](interprete). |
| 7.2 Claves fuera del código | Solo se versionan las plantillas `.env.example`; `.env` está excluido en [.gitignore](.gitignore). |

## Inicio rápido

**1. Verificación semántica**, sin red ni claves: ontología, RDF, SPARQL, alineación y OWL-RL.

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/prueba_rdflib.py
```

Debe terminar con `ESTADO: CORRECTO`.

**2. Aplicación completa.** Requiere Java 17 o superior, [Apache Jena Fuseki](https://jena.apache.org/download/) y Node.js 22 o superior. Se ejecuta desde la raíz, con cada comando en su propia terminal:

```powershell
fuseki-server --localhost --file=resultados/catalogo/catalogo_integrado.ttl /nexoplay
```

```powershell
npm --prefix backend ci; npm --prefix backend start
```

```powershell
npm --prefix frontend ci; npm --prefix frontend start
```

Abrir `http://localhost:4200`. El catálogo incluido ya contiene los datos externos, así que no hacen falta claves para usar la aplicación. Las claves solo sirven para volver a importar desde las APIs (ver [Configuración de APIs](#configuración-de-apis-para-el-equipo)). Los detalles de cada parte están en el [contrato de la API](docs/contrato_api.md) y la [guía de Angular](frontend/README.md).

## Historial del proyecto

La revisión manual en Protégé fue realizada por el equipo. Se incorporan cuatro capturas suministradas por el usuario: clases, propiedades de objeto, propiedades de datos e individuos. La exportación guardada desde Protégé se conserva como `ontologia/nexoplay.rdf` y se utiliza también como entregable `ontologia/nexoplay.owl`, con su Turtle sincronizado. El informe contiene estas evidencias y las capturas del reporte de ejecución de Python.

## Interfaz Angular con renderizado en servidor

La nueva interfaz local está en [frontend/](frontend/README.md): catálogo, filtros por URL, fichas, recomendaciones explicadas y explorador de conexiones. Usa Angular 22.3 con SSR e hidratación y consume el backend Express existente. El chat de lenguaje natural está visible en la home, respeta el contrato y muestra su estado de disponibilidad.

Para instalar, iniciar Fuseki y ejecutar los servidores, seguir la [guía de Angular SSR](frontend/README.md). También se incluye un [prompt de diseño para Google Stitch](docs/Prompt_Google_Stitch.md). Esta interfaz se ejecuta desde su propio servidor; el backend mantiene sus rutas `/api`.

## Catálogo ampliado para la aplicación

El [catálogo ampliado](resultados/catalogo/catalogo_integrado.ttl) contiene 200 videojuegos reales de IGDB, con los cinco ejemplos originales y 195 nuevos. Incluye portadas, géneros, plataformas, modos de juego, empresas y procedencia. La [guía de catálogo](docs/Catalogo_Ampliado.md) explica su carga en Fuseki y las actualizaciones; el [reporte de importación](resultados/catalogo/reporte_catalogo.json) detalla cobertura e incidencias. El nuevo importador es `src/ampliar_catalogo.py --total 200`.

Para usar los 200 títulos, cargar `resultados/catalogo/catalogo_integrado.ttl` en Fuseki. La muestra anterior `resultados/apis/catalogo_integrado.ttl` conserva sus cinco juegos para reproducir la entrega académica y las pruebas existentes.

El backend incorpora [recomendaciones explicables y comparación de dos o tres juegos](docs/Recomendaciones_Comparacion.md): afinidad ponderada por géneros, modos, desarrolladores y plataformas, desglose de evidencias, preferencias obligatorias y paginación. `GET /api/comparar?ids=HollowKnight,Celeste` devuelve coincidencias y diferencias del grafo. Por ahora estas dos funciones se usan desde la API; la interfaz Angular todavía no las muestra.

## Intérprete de lenguaje natural

El [servicio FastAPI con Ollama](interprete/README.md) interpreta búsquedas, fichas, recomendaciones con preferencias y comparación en lenguaje natural. Utiliza `lfm3:1.7b`, valida la salida contra los IDs reales del catálogo y deja las consultas SPARQL al backend. La guía incluye configuración, arranque y pruebas. Esta versión procesa consultas independientes; el contexto conversacional y la adaptación visual de Angular quedan para después.

## Integrantes

- Joel Robert Urday Jerí.
- Rodrigo Infanzon Acosta.
- Rodrigo Aldair Tineo Huaynacho.
- Daniel Antonio Casas Soto.

## Responsabilidades del equipo

El [documento editable de responsabilidades](docs/Responsabilidades_NexoPlay.docx) asigna a Joel los datos y la ontología, a Rodrigo Infanzon Fuseki, el backend y las consultas SPARQL, a Rodrigo Aldair Tineo la interfaz, y a Daniel el modelo de lenguaje, la integración y la validación. Incluye las tareas, los entregables y los criterios de aceptación de cada integrante.

Rodrigo Infanzon puede iniciar el backend con los cinco juegos de `resultados/apis/catalogo_integrado.ttl`. Las correcciones de fechas pendientes en el PR de Joel no cambian las clases, propiedades o URI utilizadas por las consultas: requieren recargar el catálogo y repetir las comprobaciones de fechas, pero no impiden configurar Fuseki, acordar el contrato de la API o implementar búsquedas, fichas y recomendaciones. La aceptación del catálogo completo requiere integrar y comprobar los 15 juegos. Rodrigo Aldair puede desarrollar la interfaz con respuestas JSON de ejemplo mientras acuerda el contrato con Infanzon.

También está disponible como [documento de Google Docs](https://docs.google.com/document/d/1KaBzSb6A1nNxqOozFuMIm4gI_zDNrhPkkb4w3BYUP00/edit).

## Entregables

| Archivo | Contenido |
|---|---|
| [ontologia/nexoplay.owl](ontologia/nexoplay.owl) | Ontología revisada y guardada desde Protégé en RDF/XML, con clases, propiedades e individuos. |
| [ontologia/nexoplay.rdf](ontologia/nexoplay.rdf) | Exportación original suministrada por el equipo después de revisar la ontología en Protégé. |
| [datos/nexoplay.ttl](datos/nexoplay.ttl) | El mismo grafo inicial en Turtle; no necesita descargar imports. |
| [src/prueba_rdflib.py](src/prueba_rdflib.py) | Carga, recorrido, edición, cinco consultas SPARQL y pruebas de integración. |
| [datos/correspondencias.ttl](datos/correspondencias.ttl) | Una subclase, una equivalentClass, dos subpropiedades y tres sameAs, justificados mediante anotaciones OWL. |
| [datos/catalogo_prueba.ttl](datos/catalogo_prueba.ttl) | Segundo vocabulario y conjunto de prueba necesarios para reproducir la integración. |
| [docs/Informe_NexoPlay_Avance_Semantico.pdf](docs/Informe_NexoPlay_Avance_Semantico.pdf) | Informe breve con explicación y capturas de funcionamiento. |
| [resultados/validacion.json](resultados/validacion.json) | Resultados estructurados de la ejecución. |
| [resultados/salida_prueba.txt](resultados/salida_prueba.txt) | Salida de la prueba en texto. |
| [resultados/reporte_ejecucion.html](resultados/reporte_ejecucion.html) | Reporte HTML generado al completar correctamente las verificaciones. |

## Ejecución reproducible

Requisitos: Python 3.10 o superior. Entornos comprobados: Python 3.12.14 y 3.14.6, con RDFLib 7.6.0 y OWL-RL 7.6.2.

```bash
python -m venv .venv
```

Activar el entorno según el sistema:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# Linux o macOS
source .venv/bin/activate
```

Instalar las dependencias y ejecutar:

```bash
python -m pip install -r requirements.txt
python src/prueba_rdflib.py
```

Una vez instaladas las dependencias, la prueba funciona sin conexión a Internet. El script resuelve las rutas a partir de su ubicación, por lo que también puede ejecutarse desde otra carpeta. Cualquier comprobación fallida termina con un error; `ESTADO: CORRECTO` se muestra después de superar todas las verificaciones.

Para regenerar los datos a partir de las definiciones documentadas:

```bash
python scripts/construir_datos.py
python src/prueba_rdflib.py
```

Para regenerar solo el catálogo de prueba y las correspondencias sin sobrescribir la ontología revisada en Protégé:

```bash
python scripts/construir_datos.py --solo-alineacion
```

El script de construcción genera RDF/XML y Turtle. La edición y revisión en Protégé se realizan sobre `ontologia/nexoplay.owl`. Si se cambia el contenido de la ontología, debe sincronizarse el Turtle antes de repetir la prueba de isomorfismo.

La versión entregada utiliza la exportación revisada en Protégé. Ejecutar `construir_datos.py` reconstruye la versión inicial a partir del código. En las comparaciones, `prueba_rdflib.py` normaliza los textos sin idioma ni tipo explícito como `xsd:string`, conforme a RDF 1.1; así admite la serialización que produce Protégé. La exportación añade la declaración de `xsd:date` como datatype: el grafo local sincronizado tiene 287 triples.

Para regenerar el PDF usando las capturas y los resultados ya existentes:

```bash
python -m pip install -r requirements-docs.txt
python scripts/crear_informe.py
```

## Configuración de APIs para el equipo

Para obtener tus propias credenciales, instalar el entorno y ejecutar las pruebas, sigue la [guía de pruebas locales](docs/Guia_Pruebas_Locales.md).

La plantilla [.env.example](.env.example) define las variables para la integración de Steam, IGDB, RAWG y Wikidata. Cada integrante debe crear su archivo local desde la raíz del repositorio, si todavía no existe; no sobrescribir un `.env` que ya tenga claves:

```powershell
Copy-Item .env.example .env
```

Completar `.env` con las credenciales correspondientes:

| Variable | Uso |
|---|---|
| `STEAM_API_KEY` | Clave de Steam Web API. |
| `IGDB_CLIENT_ID`, `IGDB_CLIENT_SECRET` | Credenciales de una aplicación confidencial registrada en Twitch para consultar IGDB. El backend obtendrá y renovará el token mediante `client_credentials`; no se pega un token temporal en esta plantilla. |
| `RAWG_ENABLED`, `RAWG_API_KEY` | Complemento opcional, desactivado en la plantilla. Cambiar a `true` y completar su clave para consultarlo. |
| `WIKIDATA_ENABLED` | Habilita Wikidata, inicialmente `true`. |
| `WIKIDATA_SPARQL_ENDPOINT` | Dirección configurable del servicio SPARQL público de Wikidata. |
| `WIKIDATA_USER_AGENT` | Identificación del proyecto que el cliente HTTP enviará a Wikidata. |

Wikidata no necesita una clave para consultas públicas de lectura. FreeToGame queda fuera de la configuración.

El archivo `.env` y sus variantes locales están excluidos de Git; únicamente se comparte `.env.example`, sin credenciales. Las claves se utilizan desde el backend y no se incluyen en el código de la interfaz. Si se emplean credenciales comunes del proyecto, se entregan a los integrantes por un canal privado.

`src/configuracion.py` carga `.env` con `python-dotenv`. Las variables del entorno del proceso tienen prioridad; las banderas admiten exactamente `true` o `false`. Se requieren las credenciales de Steam e IGDB y, sólo si RAWG está activo, su clave. La prueba académica `src/prueba_rdflib.py` sigue funcionando sin claves y sin conexión a Internet.

Documentación: [Steam](https://steamcommunity.com/dev), [IGDB](https://api-docs.igdb.com/), [RAWG](https://rawg.io/apidocs) y [Wikidata](https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service).

## Importar información externa y generar RDF

La implementación está en [src/clientes_apis.py](src/clientes_apis.py), [src/configuracion.py](src/configuracion.py) y [src/integrar_catalogo.py](src/integrar_catalogo.py). Parte de los juegos ya curados en `datos/nexoplay.ttl`, identificados por `idSteam`; no descarga indiscriminadamente todo el catálogo ni inventa nuevos juegos a partir de nombres.

```mermaid
flowchart LR
    A[Catálogo curado con Steam App ID] --> B[Steam: verificar ficha]
    A --> C[IGDB: external_games por App ID]
    A --> D[RAWG: comprobar URL de Steam]
    A --> E[Wikidata: consultar P1733]
    B --> F[Normalización y procedencia]
    C --> F
    D --> F
    E --> F
    F --> G[Turtle enriquecido y enlaces]
    G --> H[Validación RDFLib y consulta SPARQL]
```

Con las dependencias instaladas y el `.env` completo:

```bash
# Primera ejecución: consulta servicios y guarda respuestas locales.
python src/integrar_catalogo.py

# Renovar las respuestas almacenadas.
python src/integrar_catalogo.py --refrescar

# Repetir usando exclusivamente la caché existente, sin conexión ni claves.
python src/integrar_catalogo.py --sin-red

# Probar sólo un juego.
python src/integrar_catalogo.py --limite 1
```

También admite `--entrada ruta/catalogo.ttl`, `--salida ruta/resultados` y `--cache ruta/cache`. Los cinco juegos iniciales se conservan en la entrada; `--limite` limita cuáles se enriquecen, no elimina los demás del grafo. Para probar el catálogo ampliado de Joel una vez disponible, usar `--entrada datos/catalogo_app.ttl`; esta implementación no fusiona automáticamente su PR.

| Salida en `resultados/apis/` | Contenido |
|---|---|
| `catalogo_integrado.ttl` | Grafo original completo más plataformas, géneros, modos, empresas e identificadores RAWG verificados. |
| `enlaces_externos.ttl` | Enlaces documentales y candidatos Wikidata mediante `rdfs:seeAlso`, con su procedencia. |
| `reporte_importacion.json` | Identificadores externos, fuentes, datos sin mapeo, errores pendientes y resultados de la consulta SPARQL. No contiene claves ni tokens. |

Las respuestas JSON se almacenan en `.cache/apis/`, excluida de Git. No se guardan tokens ni URLs autenticadas; cada respuesta incluye la fecha de consulta. La caché no caduca automáticamente: usar `--refrescar` para actualizarla. `--sin-red` requiere que la caché cubra los juegos y las fuentes habilitadas; si falta algo se informa como pendiente. El token de Twitch permanece en memoria y se obtiene de nuevo cuando expira. Las solicitudes tienen un tiempo máximo de espera, una pausa entre llamadas y hasta dos reintentos para HTTP 429 o errores del servidor.

### Función y límites de cada fuente

- **Steam:** verifica el acceso a Steam Web API con `IStoreService/GetAppList`. Para comprobar cada ficha por App ID, tipo `game` y nombre usa adicionalmente Steam Store `appdetails`. Este último es un endpoint público de la tienda, sin contrato documentado de Steamworks; su fallo deja esa fuente pendiente. Las fechas observadas se registran con región US e idioma inglés y no sustituyen `fechaLanzamiento`, que conserva la fecha curada.
- **IGDB:** identifica dinámicamente la fuente Steam en `external_game_sources` y consulta `external_games` por el App ID. Sólo acepta un juego asociado y un nombre concordante; no utiliza el primer resultado de una búsqueda. Importa empresas según su papel, modos y plataformas conocidas. Los valores sin mapeo se conservan en el reporte para revisión, sin forzar clasificaciones.
- **RAWG:** busca candidatos y comprueba que su enlace de tienda apunta exactamente a `store.steampowered.com/app/<idSteam>/`. Revisa hasta cinco candidatos y hasta tres páginas de enlaces por candidato. Si no hay una coincidencia única verificable dentro de esos límites, queda pendiente. Importa `idRAWG`, géneros compatibles y la URL pública de atribución; no importa imágenes. El plan gratuito exige enlazar RAWG en las páginas que utilicen sus datos.
- **Wikidata:** realiza una consulta SPARQL pública sobre [P1733, Steam application ID](https://www.wikidata.org/wiki/Property:P1733). Un resultado único es un candidato a revisar, no una identidad confirmada. Las entidades pueden tener diferencias de edición o granularidad. El endpoint es configurable; Wikidata está migrando su servicio durante 2026–2027, por lo que debe revisarse su [documentación vigente](https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service).

### Criterios semánticos

La importación no modifica `ontologia/nexoplay.owl`, `ontologia/nexoplay.rdf`, `datos/nexoplay.ttl` ni las correspondencias académicas de prueba. Mantiene las seis clases y las propiedades existentes. En el grafo enriquecido, cada afirmación añadida sobre un juego tiene una representación `rdf:Statement` con `dcterms:source` y fecha de incorporación. Esta fecha no sustituye la fecha de consulta guardada en la caché.

Las correspondencias de valores se definen explícitamente en `integrar_catalogo.py`. Por ejemplo, `Platform` y `Platformer` se normalizan a `nexo:Plataformas`; `Single player` a `nexo:UnJugador`. No se convierte `Simulator` en `SimulacionAgricola` ni se importa `Indie` como si fuera un género ya acordado. No se agregan jerarquías de subgéneros sin curación. Los valores originales del equipo se conservan y las adiciones llevan fuente, por lo que el enriquecimiento puede ampliar los resultados de las consultas.

Los enlaces nuevos emplean `rdfs:seeAlso`. No se declara `owl:sameAs` entre un videojuego y la página web que lo describe, ni se declaran equivalencias OWL sólo por nombres parecidos. Las equivalencias y enlaces `sameAs` de `datos/correspondencias.ttl` mantienen su justificación original y su prueba independiente.

### Pruebas y uso en Fuseki

```bash
python -m unittest discover -s tests -v
python src/prueba_rdflib.py
```

Las pruebas nuevas no realizan llamadas de red ni utilizan credenciales reales. Cubren las coincidencias ambiguas, el cotejo de App ID, la paginación de enlaces RAWG, las fuentes desactivadas, los errores HTTP sin filtración de secretos, los reintentos, la caché sin red y la conservación y consulta del grafo RDF. La importación real genera su propio reporte, separado del informe académico original.

`CORRECTO` significa que las consultas habilitadas se completaron y el grafo pasó las verificaciones; los candidatos Wikidata todavía requieren revisión de identidad. `PARCIAL` conserva la información válida y enumera las fuentes pendientes; termina con código 1. Los errores de configuración o archivos terminan con código 2. La ejecución correcta termina con código 0.

Para consultar el resultado en Fuseki, cargar `resultados/apis/catalogo_integrado.ttl` en un dataset de prueba y ejecutar la consulta del reporte o la constante `CONSULTA` del importador. Ese Turtle ya incluye el esquema y los enlaces; no requiere imports remotos. La importación no inicia Fuseki ni escribe automáticamente en un servidor, y no constituye todavía una interfaz web.

## Modelo e individuos

El modelo mantiene los seis conceptos de la propuesta: `Videojuego`, `Genero`, `Plataforma`, `Desarrollador`, `Distribuidor` y `ModoDeJuego`. Incluye seis propiedades de objeto y ocho propiedades de datos.

La muestra contiene 25 individuos distintos: 5 videojuegos, 10 géneros, 1 plataforma, 6 recursos desarrolladores y 3 modos de juego. Cinco de los recursos desarrolladores también son distribuidores. No se duplican empresas por desempeñar ambos papeles.

Los cinco juegos son Hollow Knight, Celeste, Stardew Valley, Terraria y Portal 2. Los metadatos básicos se contrastaron con sus fichas de Steam el 29 de noviembre de 2026. La plataforma modelada es específicamente PC con Windows. Las fechas son las indicadas en esas fichas; no se generalizan a todas las plataformas.

La clasificación en géneros y sus jerarquías es una decisión del vocabulario curado del proyecto, apoyada en las descripciones y etiquetas revisadas; no se presenta como una taxonomía oficial de Steam. El catálogo es parcial: ausencia de un dato no significa que la característica no exista.

`idRAWG` permanece como propiedad opcional sin valores, ya que no se consultó la API de RAWG en este avance. Se incorpora `idSteam` para identificar y contrastar los registros de esta muestra.

## Qué demuestra la prueba

1. Carga el Turtle y el OWL y verifica que representan grafos isomorfos.
2. Recorre las propiedades de Hollow Knight y recupera su identificador.
3. Comprueba tipos, dominios, rangos y literales de los datos explícitos.
4. Añade, recupera y elimina una anotación en una copia, conservando el grafo original.
5. Ejecuta SPARQL para listar juegos, filtrar cooperativos en PC, recorrer subgéneros y recuperar títulos relacionados.
6. Aplica la alineación del esquema sin sameAs y comprueba que la jerarquía funciona en un solo sentido: los juegos de NexoPlay pasan a ser `cat:JuegoDigital`, pero el ejemplo de control «Ajedrez digital» no pasa a ser `nexo:Videojuego`.
7. Reproduce sobre una copia el error de las equivalencias descartadas (`Videojuego ≡ JuegoDigital`, `disponibleEn ≡ compatibleCon`): con ellas el ajedrez se clasificaría como videojuego.
8. Integra el catálogo de prueba y aplica el cierre OWL-RL para observar el efecto de los enlaces de identidad.

Resultados esperados: Q1 devuelve cinco juegos; Q2 devuelve Portal 2, Stardew Valley y Terraria; Q3 devuelve Celeste y Hollow Knight; Q4 devuelve Celeste y Terraria con sus géneros compartidos. Q5 obtiene cero filas antes del razonamiento y dos después. Q6 lista los juegos digitales: tres antes y seis después, con el ajedrez como único no videojuego.

RDFLib no aplica automáticamente el significado de las subclases, las equivalencias ni de sameAs. Por eso se invoca explícitamente `DeductiveClosure(OWLRL_Semantics).expand(grafo)`. Esta prueba no sustituye una comprobación general de consistencia OWL DL.

## Justificación de las correspondencias

Los espacios `https://example.org/nexoplay#` y `https://example.org/catalogo-prueba#` son identificadores de ejemplo; no se afirma que alojen servicios públicos ni que el segundo vocabulario pertenezca a Steam o RAWG.

El catálogo de prueba (`cat:`) representa un catálogo general de **juegos digitales**: incluye videojuegos y también versiones digitales de juegos que existen fuera del medio electrónico (ajedrez, póker, solitario). Contiene un ejemplo de control, «Ajedrez digital», que es juego digital pero no videojuego. Cada par se evaluó comparando definiciones, buscando un contraejemplo y comprobando con el razonador que las inferencias fueran verdaderas.

| Correspondencia | Justificación |
|---|---|
| `nexo:Videojuego rdfs:subClassOf cat:JuegoDigital` | Todo videojuego es un juego digital, pero no al revés: el ajedrez digital es un contraejemplo. Por eso es inclusión y no equivalencia. schema.org modela igual `VideoGame` como subtipo de `Game`. |
| `nexo:Plataforma owl:equivalentClass cat:EntornoEjecucion` | Ambas designan el hardware o sistema operativo donde se ejecuta un juego. Un entorno no cambia según el tipo de juego que ejecuta; ninguna incluye tiendas ni fabricantes. |
| `nexo:disponibleEn rdfs:subPropertyOf cat:compatibleCon` | Misma relación juego-entorno, pero `disponibleEn` solo se aplica a videojuegos. Una equivalencia haría inferir, por el dominio de `disponibleEn`, que el ajedrez digital es un videojuego. |
| `nexo:idSteam rdfs:subPropertyOf cat:steamAppId` | Mismo identificador (Steam App ID como texto), pero `idSteam` solo identifica videojuegos. Mismo motivo de dominio. |
| `nexo:HollowKnight owl:sameAs cat:app367520` | Ambos recursos designan el juego base con Steam App ID 367520, ficha y metadatos concordantes. |
| `nexo:Celeste owl:sameAs cat:app504230` | Ambos recursos designan el juego base con Steam App ID 504230, ficha y metadatos concordantes. |
| `nexo:PCWindows owl:sameAs cat:WindowsPC` | Ambos recursos definen el mismo entorno PC con Windows. |

No se declara `owl:equivalentProperty`: los pares candidatos comparten significado pero no alcance, y forzar la equivalencia produciría inferencias falsas. El informe final (sección 8) desarrolla este análisis.

Las identidades se revisaron manualmente para estos ejemplos. La coincidencia de un nombre o de un identificador sin verificar el sistema y el referente no constituye una regla automática de identidad. No se declara sameAs entre un videojuego y la URL de su ficha: esa URL identifica un documento que lo describe.

## Abrir en Protégé

1. Abrir `ontologia/nexoplay.owl` mediante File > Open.
2. Revisar las pestañas Classes, Object properties y Data properties.
3. En Individuals by class, seleccionar Videojuego y después un juego para observar sus relaciones y atributos.
4. Para inspeccionar los archivos de integración pueden abrirse sus Turtle de forma independiente. La integración reproducible se realiza desde Python cargando explícitamente los tres grafos.

## Fuentes

- [Hollow Knight en Steam](https://store.steampowered.com/app/367520/).
- [Celeste en Steam](https://store.steampowered.com/app/504230/).
- [Stardew Valley en Steam](https://store.steampowered.com/app/413150/).
- [Terraria en Steam](https://store.steampowered.com/app/105600/).
- [Portal 2 en Steam](https://store.steampowered.com/app/620/).
- [W3C: OWL 2 Primer](https://www.w3.org/TR/owl2-primer/).
- [RDFLib: carga y serialización](https://rdflib.readthedocs.io/en/latest/intro_to_parsing/).
- [RDFLib: consultas SPARQL](https://rdflib.readthedocs.io/en/latest/intro_to_sparql/).
- [OWL-RL: cierre deductivo](https://owl-rl.readthedocs.io/en/latest/OWLRL.html).
- [Protégé 5.6.9, distribución oficial](https://github.com/protegeproject/protege-distribution/releases/tag/protege-5.6.9).

Fecha de consulta: 29 de noviembre de 2026.
