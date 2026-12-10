# Evidencia de ejecución de las consultas SPARQL

Endpoint: `http://127.0.0.1:3030/nexoplay/query` (Apache Jena Fuseki con `resultados/catalogo/catalogo_integrado.ttl`).
Fecha (UTC): 2026-12-10T06:52:16.678699+00:00. Generado por `scripts/evidencia_consultas.py`.

## C1. Búsqueda con filtros: cooperativos para PC con Windows

Archivo: `consultas/busqueda.rq` · Formas: SELECT, OPTIONAL, BIND/COALESCE, ORDER BY, LIMIT · Tiempo: 39 ms

Filas: **8**

| id | nombre | fechaLanzamiento | idSteam |
|---|---|---|---|
| JuegoIGDB1970 | Assassin's Creed IV Black Flag | 2013-10-29 | 242050 |
| JuegoIGDB119171 | Baldur's Gate III | 2023-08-03 | 1086940 |
| JuegoIGDB1011 | Borderlands 2 | 2012-09-18 |  |
| JuegoIGDB10233 | Brawlhalla | 2017-10-17 | 291550 |
| JuegoIGDB623 | Call of Duty 4: Modern Warfare | 2007-11-05 | 7940 |
| JuegoIGDB545 | Call of Duty: Black Ops | 2010-11-09 |  |
| JuegoIGDB559 | Call of Duty: Modern Warfare 2 | 2009-11-10 | 10180 |
| JuegoIGDB979 | Call of Duty: Modern Warfare 3 | 2011-11-08 |  |

## C2. Conteo de resultados para los mismos filtros

Archivo: `consultas/conteo.rq` · Formas: SELECT con COUNT (agregación) · Tiempo: 8 ms

Filas: **1**

| total |
|---|
| 48 |

## C3. Ficha de un videojuego (Hollow Knight)

Archivo: `consultas/ficha.rq` · Formas: SELECT, VALUES, UNION, OPTIONAL · Tiempo: 7 ms

Filas: **30**

| nombre | campo | valor | recursoId |
|---|---|---|---|
| Hollow Knight | desarrolladores | Team Cherry | TeamCherry |
| Hollow Knight | descripcion | Aventura de exploración y combate con progresión por habilidades. |  |
| Hollow Knight | distribuidores | Team Cherry | TeamCherry |
| Hollow Knight | enlacesExternos | http://www.wikidata.org/entity/Q29300592 |  |
| Hollow Knight | enlacesExternos | https://rawg.io/games/hollow-knight |  |
| Hollow Knight | enlacesExternos | https://store.steampowered.com/app/367520/ |  |
| Hollow Knight | enlacesExternos | https://www.igdb.com/games/hollow-knight |  |
| Hollow Knight | fechaLanzamiento | 2017-02-24 |  |
| Hollow Knight | fechaPrimerLanzamiento | 2017-02-24 |  |
| Hollow Knight | fuentes | https://store.steampowered.com/app/367520/ |  |
| Hollow Knight | fuentes | https://www.igdb.com/games/hollow-knight |  |
| Hollow Knight | generos | Aventura | Aventura |
| Hollow Knight | generos | Metroidvania | Metroidvania |
| Hollow Knight | generos | Plataformas | Plataformas |
| Hollow Knight | idIGDB | 14593 |  |
| … 15 filas más |  |  |  | 

## C4. Juegos relacionados por géneros compartidos (incluye jerarquía)

Archivo: `consultas/relacionados.rq` · Formas: SELECT, rutas de propiedad (subgeneroDe*), FILTER · Tiempo: 57 ms

Filas: **256**

| id | nombre | generoId | genero | idSteam |
|---|---|---|---|---|
| Celeste | Celeste | Accion | Acción | 504230 |
| Celeste | Celeste | Aventura | Aventura | 504230 |
| Celeste | Celeste | Plataformas | Plataformas | 504230 |
| JuegoIGDB1009 | The Last of Us | Accion | Acción |  |
| JuegoIGDB1009 | The Last of Us | Aventura | Aventura |  |
| JuegoIGDB1011 | Borderlands 2 | Accion | Acción |  |
| JuegoIGDB1020 | Grand Theft Auto V | Accion | Acción | 271590 |
| JuegoIGDB1020 | Grand Theft Auto V | Aventura | Aventura | 271590 |
| JuegoIGDB10233 | Brawlhalla | Accion | Acción | 291550 |
| JuegoIGDB10233 | Brawlhalla | Plataformas | Plataformas | 291550 |
| JuegoIGDB1026 | The Legend of Zelda: A Link to the Past | Aventura | Aventura |  |
| JuegoIGDB1029 | The Legend of Zelda: Ocarina of Time | Aventura | Aventura |  |
| JuegoIGDB1033 | The Legend of Zelda: The Wind Waker | Aventura | Aventura |  |
| JuegoIGDB1051 | Mirror's Edge | Accion | Acción | 17410 |
| JuegoIGDB1051 | Mirror's Edge | Aventura | Aventura | 17410 |
| … 241 filas más |  |  |  |  | 

## C5. Comprobación de disponibilidad del catálogo

Archivo: `consultas/salud.rq` · Formas: ASK · Tiempo: 5 ms

Resultado: **true**

## C6. Géneros más representados (con jerarquía)

Archivo: `consultas/analisis_generos.rq` · Formas: SELECT, GROUP BY, COUNT, HAVING · Tiempo: 10 ms

Filas: **13**

| genero | juegos |
|---|---|
| Aventura | 115 |
| Acción | 113 |
| Disparos | 60 |
| Rol | 51 |
| Rompecabezas | 32 |
| Estrategia | 31 |
| Plataformas | 31 |
| Carreras | 28 |
| Simulación | 26 |
| Deportes | 18 |
| Lucha | 18 |
| Hack and slash / Beat em up | 16 |
| Arcade | 10 |

## C7. Grafo de afinidad: juegos de plataformas para PC con el mismo modo que Hollow Knight

Archivo: `consultas/analisis_afinidad.rq` · Formas: CONSTRUCT · Tiempo: 12 ms

Triples construidos: **13**

```turtle
PREFIX dcterms: <http://purl.org/dc/terms/>
PREFIX nexo:    <https://example.org/nexoplay#>
PREFIX owl:     <http://www.w3.org/2002/07/owl#>
PREFIX rdf:     <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs:    <http://www.w3.org/2000/01/rdf-schema#>
PREFIX xsd:     <http://www.w3.org/2001/XMLSchema#>

nexo:HollowKnight  nexo:compartePerfilCon
                nexo:JuegoIGDB1164 , nexo:JuegoIGDB1051 , nexo:JuegoIGDB1331 , nexo:JuegoIGDB7344 , nexo:JuegoIGDB127 , nexo:JuegoIGDB71 , nexo:JuegoIGDB128 , nexo:JuegoIGDB10233 , nexo:Celeste , nexo:JuegoIGDB1352 , nexo:JuegoIGDB7342 , nexo:Terraria , nexo:Portal2 .
```
