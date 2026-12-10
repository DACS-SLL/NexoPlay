# Catálogo ampliado de NexoPlay

El catálogo de la aplicación contiene 200 videojuegos reales descargados de IGDB, incluidos los cinco títulos revisados en Protégé. Se conserva por separado la muestra académica inicial para reproducir sus evidencias y pruebas.

| Archivo | Uso |
|---|---|
| `resultados/catalogo/catalogo_integrado.ttl` | Grafo completo para la aplicación, con ontología, individuos y procedencia. |
| `resultados/catalogo/reporte_catalogo.json` | Cantidad de juegos, cobertura de categorías, incidencias y registros procesados. |
| `resultados/catalogo/seleccion_catalogo.json` | Identificadores seleccionados y fecha de corte de la carga. |
| `resultados/catalogo/enlaces_catalogo.ttl` | Enlaces documentales a las fichas IGDB; no implican identidad OWL. |
| `ontologia/catalogo_extension.ttl` | Propiedades adicionales del catálogo. |
| `resultados/apis/catalogo_integrado.ttl` | Muestra anterior de cinco videojuegos enriquecidos; permanece disponible. |

## Cargar los 200 juegos en la aplicación

No se necesitan API keys para consultar el Turtle incluido. Con los servidores detenidos, iniciar Fuseki con el archivo ampliado:

```powershell
fuseki-server --localhost --file=resultados/catalogo/catalogo_integrado.ttl /nexoplay
```

En otras dos terminales, desde la raíz del repositorio:

```powershell
npm --prefix backend start
```

```powershell
npm --prefix frontend start
```

El frontend de desarrollo normalmente estará en `http://localhost:4200`. Para SSR de producción, usar los comandos de compilación y arranque de [la guía Angular](../frontend/README.md). Si Fuseki ya estaba cargado con la muestra de cinco títulos, hay que reiniciarlo con el archivo nuevo; reemplazar el Turtle en disco no cambia un dataset que ya está cargado en memoria.

## Importar o actualizar

El script nuevo sólo necesita `IGDB_CLIENT_ID` e `IGDB_CLIENT_SECRET` en el `.env` de la raíz. Usa las dependencias de `requirements.txt` y mantiene las claves fuera de los archivos de salida. No consulta Steam, RAWG ni Wikidata para cada juego nuevo: usa IGDB para descubrir registros y sus correspondencias explícitas con Steam. El importador anterior sigue disponible para enriquecer la muestra original desde las otras fuentes.

```powershell
python src/ampliar_catalogo.py --total 200
```

El objetivo incluye los juegos existentes: no son 200 juegos adicionales. La entrada predeterminada es la muestra enriquecida `resultados/apis/catalogo_integrado.ttl`; la salida predeterminada es `resultados/catalogo/`. Si la entrada no existe, utiliza `datos/nexoplay.ttl`. El archivo curado se incorpora y se conserva en todos los casos.

La selección reserva cuotas a disparos, RPG, plataformas, estrategia, simulación, carreras, deportes, lucha, rompecabezas y aventura. Después completa el objetivo por cantidad de valoraciones registradas en IGDB. Este criterio se usa para escoger la muestra; no representa una puntuación de recomendación de NexoPlay. Sólo descubre juegos de tipo `Main Game`, con lanzamiento registrado hasta la fecha de corte, descripción, portada, género y plataforma. Excluye DLC, paquetes, modificaciones y otras ediciones del descubrimiento automático.

```powershell
# Renovar respuestas y reconstruir desde la muestra de referencia
python src/ampliar_catalogo.py --total 200 --refrescar

# Conservar también el catálogo ampliado actual como entrada para una actualización
python src/ampliar_catalogo.py --entrada resultados/catalogo/catalogo_integrado.ttl --total 300 --refrescar

# Reutilizar la caché local y la fecha de corte registrada
python src/ampliar_catalogo.py --total 200 --sin-red

# Producir una salida separada con una fecha de corte explícita
python src/ampliar_catalogo.py --total 200 --fecha-corte 2026-12-04 --salida resultados/mi_catalogo
```

La caché está en `.cache/apis/` y no se publica. Una clonación nueva puede consultar el Turtle incluido, pero necesita descargar respuestas antes de ejecutar `--sin-red`. Para reproducir la selección desde otra carpeta de salida, indicar la misma entrada, objetivo y fecha de corte. `--total` admite de 5 a 1000; una entrada con más juegos que el objetivo se conserva, sin borrar registros. Los fallos de consulta o validación no reemplazan el Turtle anterior. El código de salida es 0 para una carga correcta, 1 para una carga parcial y 2 para un fallo que impide generar el catálogo.

## Identidad, normalización y procedencia

- Los juegos nuevos tienen URI e identificador estable basados en el ID de IGDB: por ejemplo, `nexo:JuegoIGDB14`. Los cinco recursos curados conservan sus URI.
- Las correspondencias Steam se consultan en ambos sentidos. Sólo se reutiliza un recurso cuando su identificación es inequívoca; los nombres parecidos no provocan fusiones. Un juego sin Steam App ID sigue siendo válido.
- Los géneros y modos se traducen mediante un vocabulario controlado. `Simulator` corresponde a simulación general; no se convierte en simulación agrícola. `Indie` se registra como valor omitido porque describe producción, no un género de jugabilidad de este modelo.
- Las empresas nuevas se identifican por ID de IGDB; las relaciones empresariales de los cinco ejemplos curados se mantienen.
- Las plataformas históricas se conservan como datos documentales. Su presencia no garantiza venta o disponibilidad comercial actual. La ausencia de Steam App ID tampoco significa que un juego no se venda en Steam.
- Se registra procedencia de las afirmaciones mediante reificación RDF y `dcterms:source` / `dcterms:modified`. Los enlaces a fichas son `rdfs:seeAlso`. No se generan `owl:sameAs` ni equivalencias OWL automáticamente.

## Extensión del modelo y API

El módulo adicional declara `idIGDB`, `portada`, `imagenFondo`, `idiomaDescripcion` y `fechaPrimerLanzamiento`. No modifica los archivos originales guardados desde Protégé. El grafo ampliado incluye este módulo y se puede abrir como Turtle en Protégé.

`fechaPrimerLanzamiento` conserva `first_release_date` de IGDB, que puede corresponder a otra región o plataforma. La propiedad original `fechaLanzamiento` mantiene su significado y sus valores curados. La API devuelve `fechaLanzamiento` como fecha de presentación: prioriza la curada y, si falta, usa el primer lanzamiento de IGDB. También expone `fechaPrimerLanzamiento` en la ficha para distinguir el origen.

Las descripciones nuevas conservan el inglés original de IGDB y se identifican mediante `idiomaDescripcion = "en"`; la interfaz muestra esa indicación. No se generan traducciones con un modelo. Las descripciones en español curadas se conservan.

`GET /api/juegos` añade `total`, calculado con los mismos filtros SPARQL del listado. Listado y relacionados incorporan `portada` e `idSteam` cuando existen; la ficha añade los atributos del módulo. Angular utiliza imágenes HTTPS del CDN de IGDB y mantiene el respaldo de Steam para la muestra original. El selector de Conexiones recupera todas las páginas, en lugar de limitarse a los primeros doce juegos.

## Validación del catálogo

La descarga del catálogo ejecuta validaciones de preservación, identificadores únicos, tipos RDF y una consulta RDFLib antes de escribir la salida. Los casos de juegos sin Steam, preservación de fechas, actualización por ID y rechazo de App IDs ambiguos en `tests/test_ampliar_catalogo.py` fueron ejecutados correctamente. La etapa posterior de recomendaciones y comparación completó 35 pruebas de Python y backend, incluidas cinco pruebas de integración sobre los 200 juegos. El [reporte](../resultados/pruebas_catalogo_backend.json) detalla los resultados. La revisión y compilación de Angular quedan para después.

Las pruebas anteriores del backend y del SSR usan la muestra de cinco títulos: deben apuntar a `resultados/apis/catalogo_integrado.ttl`, no al catálogo ampliado, porque sus resultados esperados corresponden a esos cinco juegos.

Para ejecutar los nuevos casos cuando el equipo haga sus pruebas:

```powershell
python -m unittest discover -s tests -p test_ampliar_catalogo.py
```

Fuentes técnicas: [IGDB API](https://api-docs.igdb.com/) y [formato de imágenes IGDB](https://api-docs.igdb.com/#images).
