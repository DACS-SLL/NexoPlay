# Interfaz Angular SSR de NexoPlay

Catálogo, fichas y explorador de conexiones con Angular 22.3 y renderizado en servidor por solicitud. Las páginas entregan sus datos en el HTML inicial y después se hidratan para navegar y filtrar. Consumen el backend de Infanzon; no necesitan las claves de los proveedores para leer el catálogo RDF existente.

## Diseño de Stitch aplicado

La referencia es [el sistema de diseño de Stitch](docs/stitch/stitch_nexoplay_game_discovery_platform/nexoplay_sistema_de_dise_o.md) y sus ocho vistas de escritorio y móvil. La interfaz usa el Nexo Hub flotante, navegación inferior móvil, Instrument Sans para títulos, Plus Jakarta Sans para lectura y Spline Sans Mono para metadatos. Se aplican el fondo carbón, las superficies tonales y los acentos lima, azul hielo y lavanda.

Las rutas principales son `/`, `/juego/:id`, `/conexiones` y `/acerca`. El chat está visible en la home, debajo de la portada, sin abrir un menú ni navegar a otra pantalla. La antigua ruta `/describir` redirige al inicio. El catálogo permite compartir la selección por URL y la pantalla de conexiones combina mapa visual de escritorio y lista accesible. Se mantienen los datos y las imágenes de las fuentes ya integradas, sin copiar los resultados de muestra de los HTML de Stitch.

La marca usa una N formada por nodos conectados, también en el favicon y el asistente. El buscador superior muestra el foco alrededor de su contorno redondeado completo para evitar el recorte del borde del campo.

Esta adaptación visual queda pendiente de compilación y pruebas por parte del usuario. No se ejecutaron verificaciones automáticas ni pruebas de navegador después de aplicar el diseño de Stitch.

## Funcionalidades

- Catálogo con portadas, filtros combinados, chips eliminables y paginación. Las búsquedas se conservan en la URL.
- Fichas con plataformas, modos, empresas, fuentes y recomendaciones explicadas por géneros compartidos.
- Explorador de conexiones con selección del juego de origen y enlaces a las categorías comunes.
- Chat en la home compatible con `/api/interpretar`: historial visible durante la estancia en la página, sugerencias, consultas, aclaraciones, tarjetas de resultados y reintento de errores. Muestra indisponibilidad si el servicio de Daniel no está conectado.
- Layout de escritorio y móvil, etiquetas accesibles, foco de teclado y movimiento reducido.
- HTTP 404 para rutas y juegos ausentes; HTTP 503 cuando no se puede consultar el catálogo.

## Requisitos

Node.js `^22.22.3`, `^24.15.0` o `^26.0.0` y npm. Entorno preparado con Node 24.18.0. Referencia: [compatibilidad de Angular](https://angular.dev/reference/versions).

El backend necesita Java y Apache Jena Fuseki. El catálogo `resultados/catalogo/catalogo_integrado.ttl` incluye 200 videojuegos y permite consultar sin credenciales. El [importador ampliado](../docs/Catalogo_Ampliado.md) se utiliza para renovar o aumentar los datos externos. La muestra anterior de cinco juegos permanece en `resultados/apis/catalogo_integrado.ttl` para las pruebas de referencia.

## Desarrollo local

Ejecutar desde la raíz del repositorio, en tres terminales. `fuseki-server` debe estar instalado y disponible en PATH; en Windows se puede usar `fuseki-server.bat` o su ruta de instalación.

```powershell
# Terminal 1
fuseki-server --localhost --file=resultados/catalogo/catalogo_integrado.ttl /nexoplay
```

```powershell
# Terminal 2
npm --prefix backend ci
npm --prefix backend start
```

```powershell
# Terminal 3
npm --prefix frontend ci
npm --prefix frontend start
```

Abrir la URL impresa por Angular, normalmente `http://localhost:4200`. `proxy.conf.json` reenvía `/api` al backend en `http://127.0.0.1:3000` para mantener el mismo origen en el navegador.

## SSR de producción

Con Fuseki y el backend iniciados:

```powershell
npm --prefix frontend run build
npm --prefix frontend run serve:ssr
```

Abrir `http://localhost:4000`. Todas las rutas usan `RenderMode.Server`: el catálogo y las fichas se incluyen en la primera respuesta HTML. La configuración de producción opcional se obtiene copiando `frontend/.env.example` a `frontend/.env`:

```dotenv
BACKEND_ORIGIN=http://127.0.0.1:3000
HOST=127.0.0.1
PORT=4000
```

`BACKEND_ORIGIN` es un origen HTTP(S), sin `/api`, otras rutas ni credenciales. Las variables del proceso tienen prioridad. Para cambiarlo en desarrollo, definirlo antes de `npm start` y ajustar también `proxy.conf.json`. Para otro hostname, revisar `security.allowedHosts` en `angular.json`; la configuración admite `localhost` y `127.0.0.1`.

## Arquitectura

```text
Navegador -> Angular SSR -> Express -> Fuseki
               |              |
        HTML + hidratación   SPARQL
```

Se mantiene el [contrato de la API](../docs/contrato_api.md). Los resolvers obtienen datos antes de renderizar; el listado completa como máximo doce fichas por página. La hidratación y `HTTP_TRANSFER_CACHE_ORIGIN_MAP` reutilizan las respuestas iniciales entre los orígenes de servidor y navegador. Los tokens del intérprete y las claves de Steam, IGDB o RAWG permanecen fuera del frontend.

El chat envía `POST /api/interpretar` con `{ texto }` y presenta las intenciones `buscar`, `ficha`, `relacionados` y `aclarar`. Los textos de presentación y resúmenes de resultados son parte de la interfaz; los juegos y las aclaraciones proceden del backend. El contrato actual interpreta cada consulta de forma independiente: el historial se muestra en la página, no se envía al modelo ni se guarda al salir. Para refinar una consulta se deben incluir los criterios completos. El frontend no configura ni sustituye al servicio de lenguaje natural.

Las conexiones muestran géneros reales, sin porcentajes de similitud inventados. Las imágenes utilizan el CDN HTTPS de IGDB registrado en el RDF, con respaldo del CDN público de Steam cuando se dispone de App ID. Pertenecen a sus respectivos titulares. Las tarjetas tienen un reemplazo si una portada falla. Las tipografías usan fallback del sistema si Google Fonts no está disponible. El listado muestra el total de títulos que cumplen los filtros, y el selector de Conexiones carga todas las páginas del catálogo.

## Pruebas

Las pruebas existentes esperan la muestra de cinco títulos: cargar `resultados/apis/catalogo_integrado.ttl` en Fuseki para ejecutarlas. Con los tres servicios activos y SSR en el puerto 4000:

```powershell
npm --prefix frontend run test:ssr
```

Las pruebas leen HTML sin ejecutar JavaScript: catálogo, filtros combinados, resultados vacíos, ficha, relacionados, códigos 404 y proxy. Para otro puerto, definir `TEST_FRONTEND_ORIGIN`.

En navegador, comprobar búsqueda de `Portal`, filtros de cooperativo en PC, ficha de Hollow Knight, selección de otro juego en Conexiones y aviso de intérprete no disponible. Repetir en móvil, con teclado y abriendo una ficha directamente.

La [propuesta para Google Stitch](../docs/Prompt_Google_Stitch.md) sirve como referencia visual.