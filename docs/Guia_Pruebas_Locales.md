# Configurar credenciales y probar NexoPlay localmente

Cada integrante puede ejecutar el importador en su computadora usando sus propias credenciales de Steam, IGDB y, opcionalmente, RAWG. Wikidata se consulta sin clave. El importador recupera información de servicios externos, conserva el catálogo curado y genera archivos RDF/Turtle para consultar con RDFLib o cargar en Fuseki.

Esta guía corresponde al enriquecimiento de la muestra académica de cinco juegos. La aplicación cuenta ahora con un [catálogo ampliado de 200 títulos](Catalogo_Ampliado.md), separado en `resultados/catalogo/`. Su importador de descubrimiento utiliza únicamente las credenciales IGDB; la muestra y los comandos de esta guía conservan su uso para las pruebas originales.

## 1. Descargar el proyecto e instalar las dependencias

Se necesita Git, conexión a Internet para la primera importación y Python 3.10 o superior. Estos comandos se ejecutan en PowerShell:

```powershell
git clone https://github.com/DACS-SLL/NexoPlay.git
cd NexoPlay
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Si ya tienes el repositorio, entra en su carpeta, guarda tus cambios y actualiza `main` con `git pull --ff-only origin main`. No es necesario volver a clonarlo. Los comandos siguientes usan directamente el Python del entorno virtual; no requieren activar scripts de PowerShell.

Crea el archivo de configuración sólo si todavía no existe:

```powershell
if (-not (Test-Path -LiteralPath .env)) {
    Copy-Item .env.example .env
}
notepad .env
```

El archivo debe llamarse exactamente `.env`, no `.env.txt`. Se guarda en la raíz de NexoPlay, junto a `README.md`.

## 2. Obtener una clave de Steam

1. Inicia sesión en el [registro oficial de Steam Web API](https://steamcommunity.com/dev/apikey).
2. Completa el formulario de registro y acepta las condiciones. Para desarrollo local, prueba `localhost` si solicita un dominio.
3. Completa cualquier confirmación que solicite Steam y copia la clave generada.
4. Pégala en `STEAM_API_KEY` dentro de tu `.env`.

Si Steam informa que tu cuenta es limitada y no permite obtener una clave, consulta su [explicación oficial de las restricciones](https://help.steampowered.com/en/faqs/view/71d3-35c2-ad96-aa3a). Tener una cuenta de Steam no garantiza acceso al registro de claves. La importación online actual requiere una clave válida; mientras resuelves el acceso puedes ejecutar las pruebas sin red del apartado 6 o consultar el Turtle ya incluido en el repositorio.

## 3. Obtener las credenciales de IGDB mediante Twitch

1. Crea o utiliza una cuenta de Twitch, verifica el correo y habilita la autenticación de dos factores.
2. Abre la [consola de aplicaciones de Twitch](https://dev.twitch.tv/console/apps) y selecciona **Register Your Application**.
3. Usa un nombre disponible, por ejemplo `NexoPlayNombreApellido`.
4. En **OAuth Redirect URLs**, introduce `https://localhost` y pulsa **Add**. Utiliza HTTPS para cumplir la validación del formulario. IGDB no utiliza esta redirección para nuestro flujo, por lo que no necesitas configurar un servidor HTTPS local.
5. Selecciona una categoría correspondiente a una integración web y establece **Client Type: Confidential**.
6. Crea la aplicación, entra en **Manage** y copia el **Client ID**.
7. Pulsa **New Secret**, copia el **Client Secret** y guarda ambos valores en tu `.env`.

```dotenv
IGDB_CLIENT_ID=REEMPLAZAR_CON_TU_CLIENT_ID
IGDB_CLIENT_SECRET=REEMPLAZAR_CON_TU_CLIENT_SECRET
```

Son credenciales distintas. El importador obtiene automáticamente un token de acceso temporal mediante `client_credentials` y lo mantiene en memoria; no hace falta pegar un token en el `.env`. Generar otro secreto puede invalidar el anterior: actualiza tu configuración si lo cambias. Referencias: [registro de IGDB](https://api-docs.igdb.com/#account-creation) y [registro de aplicaciones de Twitch](https://dev.twitch.tv/docs/authentication/register-app/).

## 4. Obtener una clave de RAWG

1. Entra en [RAWG API](https://rawg.io/apidocs) y pulsa **Get API Key**.
2. Regístrate o inicia sesión y completa los datos de proyecto que solicite el formulario.
3. Usa `NexoPlay` como proyecto. Si solicita una descripción, puedes indicar: «Proyecto académico no comercial que integra información de videojuegos mediante RDF, ontologías y SPARQL».
4. Copia la clave en `RAWG_API_KEY` y cambia `RAWG_ENABLED` a `true`.

RAWG publica un plan gratuito para proyectos no comerciales con hasta 20 000 solicitudes mensuales y exige enlaces de atribución donde se utilicen sus datos. Si todavía no tienes su clave, deja `RAWG_ENABLED=false`: Steam, IGDB y Wikidata podrán probarse sin RAWG. No escribas `true` hasta completar una clave válida.

## 5. Completar el archivo local

Éste es un ejemplo de la estructura; sustituye los valores de ejemplo por tus credenciales:

```dotenv
STEAM_API_KEY=REEMPLAZAR_CON_TU_CLAVE_STEAM
IGDB_CLIENT_ID=REEMPLAZAR_CON_TU_CLIENT_ID
IGDB_CLIENT_SECRET=REEMPLAZAR_CON_TU_CLIENT_SECRET

RAWG_ENABLED=true
RAWG_API_KEY=REEMPLAZAR_CON_TU_CLAVE_RAWG

WIKIDATA_ENABLED=true
WIKIDATA_SPARQL_ENDPOINT=https://query.wikidata.org/sparql
WIKIDATA_USER_AGENT="NexoPlay/0.1 (https://github.com/DACS-SLL/NexoPlay)"
```

Wikidata no requiere registro ni API key para estas consultas públicas. El proyecto emplea su propiedad [P1733, Steam application ID](https://www.wikidata.org/wiki/Property:P1733) para localizar candidatos. El endpoint se puede ajustar según la [documentación del servicio](https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service).

Guarda las credenciales reales sólo en tu `.env`, que está excluido de Git. `.env.example` permanece sin claves. Si ya habías definido estas variables en el entorno del sistema o de la terminal, esos valores tienen prioridad sobre `.env`.

## 6. Ejecutar las pruebas

Primero comprueba el código y el avance semántico. Estas dos órdenes no usan tus credenciales ni consultan servicios externos:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src/prueba_rdflib.py
```

La versión publicada incluye 14 pruebas nuevas. Deben terminar con `OK`; la prueba académica debe mostrar `ESTADO: CORRECTO`.

Después prueba la conexión con un solo juego para reducir las consultas iniciales:

```powershell
.\.venv\Scripts\python.exe src/integrar_catalogo.py --limite 1 --refrescar
```

Una importación completa sobre la muestra inicial se ejecuta así:

```powershell
.\.venv\Scripts\python.exe src/integrar_catalogo.py --refrescar
```

La salida correcta muestra `ESTADO: CORRECTO`, cinco juegos procesados y cero fuentes pendientes. Por juego verás `steam=correcto`, `igdb=correcto`, `rawg=correcto` si lo activaste y `wikidata=candidato` cuando exista una correspondencia única. Un candidato Wikidata todavía requiere revisión antes de afirmar identidad mediante `owl:sameAs`.

La importación validada por el equipo produjo 1033 triples. El número puede cambiar si se actualizan los datos externos, la configuración o el catálogo de entrada; las verificaciones importantes son conservar el grafo base, respetar sus tipos y completar las consultas previstas.

## 7. Revisar los archivos y repetir sin conexión

La importación escribe tres archivos en `resultados/apis/`:

| Archivo | Qué revisar |
|---|---|
| `catalogo_integrado.ttl` | Catálogo enriquecido, listo para abrir con RDFLib o cargar en un dataset de prueba de Fuseki. |
| `enlaces_externos.ttl` | Fuentes documentales y candidatos externos mediante `rdfs:seeAlso`. |
| `reporte_importacion.json` | Estado por fuente, identificadores, valores sin mapeo y resultados SPARQL. |

Las respuestas consultadas se guardan localmente en `.cache/apis/`, excluida de Git. Cuando ya hayas importado los cinco juegos con las mismas fuentes activadas, puedes repetir sin red:

```powershell
.\.venv\Scripts\python.exe src/integrar_catalogo.py --sin-red
```

Una clonación nueva no incluye esa caché: primero hay que consultar las APIs. Si sólo probaste un juego, usa también `--limite 1` al repetir sin red. Para renovar respuestas usa `--refrescar`; la caché no caduca automáticamente. Puedes guardar tus pruebas sin modificar los resultados de referencia con `--salida resultados/mi_prueba`.

El importador se ejecuta desde la consola. Para cargar el catálogo integrado en Fuseki e iniciar el servidor Express, sigue el [contrato de la API](contrato_api.md).

## 8. Resolver errores y entregar evidencia

| Resultado | Acción |
|---|---|
| `ModuleNotFoundError` | Ejecuta la instalación con el Python de `.venv` y comprueba que usas ese mismo ejecutable. |
| Error de configuración | Comprueba el nombre y la ubicación de `.env`, completa Steam e IGDB y escribe las banderas como `true` o `false`. Si RAWG está activo, necesita clave. |
| HTTP 401 o 403 | Revisa las credenciales y los permisos de la fuente indicada. En IGDB comprueba que el secreto pertenece al mismo Client ID. |
| HTTP 429 | Se alcanzó un límite de solicitudes; reutiliza la caché y vuelve a intentar cuando el proveedor lo permita. |
| `PARCIAL` o correspondencia ambigua | Abre el reporte para identificar el juego y la fuente. No elijas una edición sólo porque tiene el mismo nombre. Los datos válidos se conservan; la ejecución termina con código 1. |
| Falta respuesta en caché | Ejecuta primero con conexión, con los mismos juegos y fuentes que usarás en `--sin-red`. |

Entrega una captura de la terminal con el resultado y los estados de las fuentes, indicando el comando ejecutado. Si compartes un reporte, incluye el nombre del juego y el error, sin claves, tokens ni capturas del `.env`. Las consultas correctas terminan con código 0; los errores de configuración o archivos, con código 2.
