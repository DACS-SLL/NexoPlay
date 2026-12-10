---
title: "NexoPlay: descubrimiento de videojuegos con Web Semántica"
subtitle: "Informe técnico final"
lang: es-PE
---

::: {custom-style="Portada logo"}
![](img/logo_lasalle.png){width=2.2in}
:::

::: {custom-style="Portada centro"}
FACULTAD DE INGENIERÍA Y ARQUITECTURA

CARRERA PROFESIONAL DE INGENIERÍA DE SOFTWARE
:::

::: {custom-style="Portada titulo"}
NexoPlay: descubrimiento de videojuegos con Web Semántica
:::

::: {custom-style="Portada subtitulo"}
Informe técnico final · Examen final 2026-2
:::

::: {custom-style="Portada datos"}
**Curso:** Web Semántica y Ontologías

**Docente:** Josue Miguel Flores Parra

**Semestre:** Octavo (2026-2)

**Integrantes:**

Joel Robert Urday Jerí

Rodrigo Infanzon Acosta

Rodrigo Aldair Tineo Huaynacho

Daniel Antonio Casas Soto

**Repositorio:** <https://github.com/DACS-SLL/NexoPlay>

Arequipa, diciembre de 2026
:::

```{=openxml}
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
<w:p><w:pPr><w:pStyle w:val="TOCHeading"/></w:pPr><w:r><w:t>Índice</w:t></w:r></w:p>
<w:p><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r><w:r><w:instrText xml:space="preserve"> TOC \o "1-2" \h \z \u </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>Actualice el índice (clic derecho → Actualizar campo).</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>
<w:p><w:r><w:br w:type="page"/></w:r></w:p>
```

# Introducción

Elegir un videojuego nuevo a partir de otro que ya nos gustó parece sencillo, pero la información necesaria está repartida. Steam describe las fichas de su tienda; IGDB clasifica géneros, modos y empresas; RAWG añade su propio catálogo; Wikidata enlaza las obras con otras bases de conocimiento. Cada fuente usa identificadores y vocabularios distintos, y ninguna explica por qué dos juegos se parecen.

NexoPlay aborda este problema con las tecnologías del curso. El dominio se modela con una ontología OWL diseñada y revisada en Protégé. Los datos de 200 videojuegos reales se representan en RDF/Turtle con la procedencia de cada afirmación. El catálogo se consulta con SPARQL desde Apache Jena Fuseki y se integra con fuentes externas mediante API REST (IGDB, Steam, RAWG) y un endpoint SPARQL (Wikidata). Sobre esa base se construyó una aplicación web en Angular que permite buscar, filtrar, consultar fichas, explorar conexiones entre juegos y hacer preguntas en lenguaje natural.

Este informe integra los avances presentados durante el semestre, con las correcciones y ampliaciones realizadas para la entrega final. Cada sección indica los archivos del repositorio donde puede verificarse lo descrito.

# Descripción del problema

Una persona que busca su próximo juego suele partir de preguntas como «¿qué juego cooperativo hay para PC?» o «quiero algo parecido a Hollow Knight». Responderlas exige combinar datos que hoy están dispersos:

- **Fragmentación.** Los géneros, plataformas y modos de un juego están en IGDB; su identificador de tienda, en Steam; su entidad de conocimiento, en Wikidata. No existe una vista única.
- **Heterogeneidad de vocabularios.** Una fuente dice *Platform*, otra *Platformer*; una habla de *Single player*, otra de *Singleplayer*. Una comparación textual no basta para saber si dos datos significan lo mismo.
- **Identidad incierta.** Dos registros con el mismo título pueden ser ediciones distintas. Un sistema que fusiona por nombre introduce errores silenciosos.
- **Recomendaciones opacas.** Las tiendas recomiendan sin explicar el motivo. El usuario no sabe si dos juegos comparten género, modo o desarrollador.

La necesidad, por tanto, no es solo almacenar fichas: es **representar conocimiento** sobre el dominio (qué es un género, cómo se relacionan los subgéneros, qué significa estar disponible en una plataforma), **vincular** datos de varias fuentes sin inventar identidades y **consultar** ese conocimiento para explicar relaciones entre juegos. Estas tareas son las que justifican usar una ontología, RDF y SPARQL en lugar de una base de datos relacional con columnas fijas.

# Objetivos

## Objetivo general

Diseñar e implementar una aplicación que utilice una ontología y tecnologías de Web Semántica para representar, consultar e integrar información sobre videojuegos, incorporando datos de fuentes externas para ayudar al usuario a descubrir juegos relacionados y entender por qué lo están.

## Objetivos específicos

1. Identificar las necesidades de información de una persona que busca videojuegos y los problemas de fragmentación de las fuentes actuales.
2. Diseñar una ontología OWL con las clases, propiedades de objeto y de datos e individuos que representan el dominio.
3. Representar un catálogo de videojuegos reales en RDF/Turtle, coherente con la ontología y con la procedencia de cada dato.
4. Implementar consultas SPARQL que respondan las preguntas del usuario: búsqueda con filtros, fichas, juegos relacionados y análisis del catálogo.
5. Establecer correspondencias justificadas con otro vocabulario (equivalencia, inclusión o identidad, según lo que permitan las definiciones) y enlaces documentales con las fuentes externas.
6. Consumir información de IGDB, Steam y RAWG mediante API REST, y de Wikidata mediante su endpoint SPARQL.
7. Desarrollar una aplicación web que muestre el catálogo, ejecute las consultas SPARQL y evidencie la integración entre los datos propios y los externos.

# Alcance del proyecto

**Incluye:**

- Ontología `nexoplay.owl` con 6 clases, 6 propiedades de objeto, 8 propiedades de datos y 25 individuos, más una extensión con 5 propiedades de datos para el catálogo ampliado.
- Catálogo RDF de 200 videojuegos reales (30 894 triples) importado de IGDB y contrastado con Steam, RAWG y Wikidata.
- Alineación con un segundo vocabulario de prueba y verificación de sus consecuencias con un razonador OWL-RL.
- Servidor SPARQL (Apache Jena Fuseki), API REST propia (Node.js + Express) y aplicación web (Angular 22 con renderizado en servidor).
- Recomendaciones explicables y comparación de juegos en la API.
- Asistente en lenguaje natural con un modelo local (Ollama), que solo traduce el texto a una intención validada; las consultas siempre las ejecuta SPARQL.

**No incluye:**

- Despliegue público ni cuentas de usuario. La aplicación se ejecuta en local.
- Escritura en el grafo desde la interfaz: el catálogo es de solo lectura y se actualiza con el importador.
- Verificación general de consistencia OWL DL; se usa OWL-RL para las inferencias necesarias.
- Mostrar en la interfaz la comparación y la puntuación detallada de recomendaciones: están disponibles en la API (`/api/comparar`, `/api/juegos/:id/relacionados`) pero no tienen pantalla propia.

# Diseño de la solución y arquitectura

La solución se divide en dos momentos. En la **importación**, un proceso en Python consulta las fuentes externas, normaliza sus valores al vocabulario de la ontología, registra la procedencia y genera el catálogo en Turtle. En la **ejecución**, Fuseki publica ese catálogo como endpoint SPARQL y la aplicación lo consulta a través de una API propia.

![Figura 1. Arquitectura de NexoPlay.](img/diag_arquitectura.png){width=6.3in}

| Componente | Tecnología | Responsabilidad | Ubicación |
|---|---|---|---|
| Ontología | OWL (RDF/XML), Protégé | Clases, propiedades e individuos del dominio | `ontologia/` |
| Datos | RDF/Turtle | Catálogo curado y catálogo ampliado | `datos/`, `resultados/catalogo/` |
| Importador | Python 3, `urllib`, RDFLib | Consumir APIs, normalizar y generar RDF | `src/` |
| Almacén SPARQL | Apache Jena Fuseki | Publicar el dataset `/nexoplay` | — |
| API | Node.js, Express, Zod | Validar parámetros y ejecutar plantillas SPARQL | `backend/`, `consultas/` |
| Interfaz | Angular 22 SSR | Catálogo, ficha, conexiones y chat | `frontend/` |
| Intérprete | FastAPI, Ollama (`lfm3:1.7b`) | Convertir texto en intención JSON | `interprete/` |
| Verificación | RDFLib, OWL-RL | Pruebas de la ontología, consultas y alineación | `src/prueba_rdflib.py` |

**Decisiones de diseño.**

- **Las consultas viven en archivos `.rq`.** La API no construye SPARQL concatenando texto del usuario: carga plantillas de `consultas/`, valida cada parámetro con Zod (identificadores con un patrón cerrado, límites numéricos) y los inserta como literales escapados. Así se evita la inyección de SPARQL y las consultas pueden revisarse como parte del proyecto.
- **El modelo de lenguaje no genera SPARQL.** El intérprete solo devuelve una intención (`buscar`, `ficha`, `relacionados`, `comparar`, `aclarar`) con parámetros que se validan contra los identificadores reales del catálogo. Esto evita respuestas inventadas.
- **Procedencia explícita.** Cada afirmación importada se reifica como `rdf:Statement` con `dcterms:source` y fecha, de modo que la interfaz puede citar la fuente de cada dato.

**Flujo de una búsqueda.** El usuario marca «PC con Windows» y «Cooperativo» en el catálogo. Angular navega a `/?plataforma=PCWindows&modo=Cooperativo`; en el servidor, el resolver llama a `GET /api/juegos?plataforma=PCWindows&modo=Cooperativo`; Express comprueba que ambos IDs existen (consulta `opciones.rq`), añade los patrones de filtro a `busqueda.rq` y `conteo.rq`, y las ejecuta en paralelo sobre Fuseki. La página llega al navegador ya renderizada con los 48 resultados paginados.

# Diseño e implementación de la ontología

La ontología se construyó inicialmente con RDFLib y fue revisada, corregida y guardada en Protégé por el equipo. El archivo entregado es `ontologia/nexoplay.owl` (RDF/XML, 287 triples), con su equivalente en Turtle en `datos/nexoplay.ttl`. El espacio de nombres es `https://example.org/nexoplay#` (prefijo `nexo:`), un identificador de ejemplo que no aloja un servicio público.

![Figura 2. Clases y propiedades de objeto de la ontología.](img/diag_ontologia.png){width=6.2in}

## Clases

| Clase | Significado |
|---|---|
| `Videojuego` | Obra de videojuego digital; el recurso designa el juego base, no una edición ni su página web. |
| `Genero` | Categoría de jugabilidad. Los géneros se organizan en jerarquía con `subgeneroDe`. |
| `Plataforma` | Entorno de ejecución del juego (por ejemplo, PC con Windows o Nintendo Switch). |
| `Desarrollador` | Persona u organización que desarrolla el juego. |
| `Distribuidor` | Persona u organización que lo publica. Una misma empresa puede ser desarrolladora y distribuidora con la misma URI. |
| `ModoDeJuego` | Modalidad de participación: un jugador, multijugador, cooperativo, etc. |

## Propiedades de objeto

| Propiedad | Dominio → Rango | Uso |
|---|---|---|
| `perteneceAGenero` | Videojuego → Genero | Clasificación del juego. |
| `subgeneroDe` | Genero → Genero | Jerarquía: *Metroidvania* es subgénero de *Plataformas*. Permite recorrerla con la ruta `subgeneroDe*`. |
| `disponibleEn` | Videojuego → Plataforma | El juego puede ejecutarse en esa plataforma; no indica precio ni disponibilidad comercial. |
| `desarrolladoPor` | Videojuego → Desarrollador | Autoría técnica. |
| `publicadoPor` | Videojuego → Distribuidor | Publicación. |
| `tieneModo` | Videojuego → ModoDeJuego | Modalidades de juego. |

## Propiedades de datos

| Propiedad | Rango | Observación |
|---|---|---|
| `identificador` | `xsd:string` | ID estable usado en las URL de la aplicación. |
| `nombre`, `descripcion` | `xsd:string` | Etiquetas legibles. |
| `fechaLanzamiento` | `xsd:date` | Fecha curada del juego base. |
| `idSteam` | `xsd:string` | Steam App ID del juego base. |
| `idRAWG` | `xsd:integer` | Identificador de RAWG cuando se verificó. |
| `familia`, `sitioWeb` | `xsd:string`, `xsd:anyURI` | Atributos de la plataforma. |
| `idIGDB`, `fechaPrimerLanzamiento`, `portada`, `imagenFondo`, `idiomaDescripcion` | varios | Extensión del catálogo (`ontologia/catalogo_extension.ttl`). |

## Individuos

La ontología contiene 25 individuos: 5 videojuegos (Hollow Knight, Celeste, Stardew Valley, Terraria y Portal 2), 10 géneros, 1 plataforma, 6 empresas y 3 modos de juego. Cinco empresas cumplen a la vez los papeles de desarrollador y distribuidor sin duplicar la URI. El catálogo ampliado añade 195 videojuegos, 132 desarrolladores, 118 distribuidores, 48 plataformas, 23 géneros y 5 modos, todos como `owl:NamedIndividual` de las mismas clases.

![Figura 3. Clases de la ontología en Protégé.](../capturas/06_protege_clases.png){width=5.6in}

![Figura 4. Propiedades de objeto en Protégé: `desarrolladoPor` con dominio Videojuego y rango Desarrollador.](../capturas/07_protege_propiedades_objeto.png){width=5.6in}

![Figura 5. Propiedades de datos en Protégé.](../capturas/08_protege_propiedades_datos.png){width=5.6in}

![Figura 6. Individuos: Hollow Knight con sus relaciones y atributos.](../capturas/09_protege_individuos.png){width=5.6in}

# Representación de datos mediante RDF

Los datos se serializan en Turtle. Cada recurso tiene una URI en el espacio `nexo:` y se tipa con `rdf:type` usando las clases de la ontología. Los cinco juegos curados usan su nombre como fragmento (`nexo:HollowKnight`); los importados usan el ID de IGDB (`nexo:JuegoIGDB1942`), de modo que la URI no depende de cómo se escriba el título.

## Estructura del grafo

El grafo es una red con el videojuego en el centro: cada juego se enlaza a sus géneros, plataformas, modos y empresas, que a su vez son recursos con nombre e identificador propios. Esto permite navegarlo en ambas direcciones («juegos de este género», «géneros de este juego») y recorrer la jerarquía de géneros.

| Elemento | Cantidad |
|---|---:|
| Triples del catálogo integrado | 30 894 |
| Videojuegos | 200 |
| Géneros / Plataformas / Modos | 23 / 48 / 5 |
| Desarrolladores / Distribuidores | 132 / 118 |
| Afirmaciones con procedencia (`rdf:Statement`) | 3 996 |
| Enlaces documentales (`rdfs:seeAlso`) | 215 |

## Ejemplo: un juego curado

Extracto de `datos/nexoplay.ttl` (se omiten la etiqueta, la descripción y la procedencia):

```turtle
@prefix nexo: <https://example.org/nexoplay#> .
@prefix owl:  <http://www.w3.org/2002/07/owl#> .
@prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .

nexo:HollowKnight a owl:NamedIndividual, nexo:Videojuego ;
    nexo:identificador "HollowKnight" ;
    nexo:nombre "Hollow Knight"^^xsd:string ;
    nexo:fechaLanzamiento "2017-02-24"^^xsd:date ;
    nexo:idSteam "367520"^^xsd:string ;
    nexo:disponibleEn nexo:PCWindows ;
    nexo:perteneceAGenero nexo:Metroidvania, nexo:Aventura ;
    nexo:desarrolladoPor nexo:TeamCherry ;
    nexo:publicadoPor nexo:TeamCherry ;
    nexo:tieneModo nexo:UnJugador .

nexo:Metroidvania a nexo:Genero ;
    nexo:subgeneroDe nexo:Plataformas .
```

## Ejemplo: un juego importado y su procedencia

```turtle
nexo:JuegoIGDB1942 a owl:NamedIndividual, nexo:Videojuego ;
    rdfs:label "The Witcher 3: Wild Hunt" ;
    dcterms:source <https://www.igdb.com/games/the-witcher-3-wild-hunt> ;
    rdfs:seeAlso <https://www.igdb.com/games/the-witcher-3-wild-hunt> ;
    nexo:desarrolladoPor nexo:EmpresaIGDB908 ;
    nexo:disponibleEn nexo:PCWindows, nexo:PlayStation5, nexo:NintendoSwitch .

# Cada afirmación importada queda reificada con su fuente y fecha:
nexo:afirmacion-000c2384… a rdf:Statement ;
    rdf:subject   nexo:JuegoIGDB109462 ;
    rdf:predicate nexo:disponibleEn ;
    rdf:object    nexo:NintendoSwitch ;
    dcterms:source <https://www.igdb.com/games/animal-crossing-…> ;
    dcterms:modified "2026-12-05T04:31:50Z"^^xsd:dateTime .
```

La reificación permite responder «¿de dónde salió este dato?» sin cambiar la forma de las consultas: los triples directos (`juego disponibleEn plataforma`) siguen presentes para consultarlos de forma sencilla, y la afirmación reificada documenta su origen.

# Alineación de esquemas y vinculación de datos

## Vocabulario de comparación

Para practicar la alineación se definió un segundo vocabulario, `cat:` (`datos/catalogo_prueba.ttl`), que representa un **catálogo general de juegos digitales**. Es un vocabulario de prueba creado por el equipo; no se atribuye a Steam ni a RAWG. Su alcance es más amplio que el de NexoPlay: cataloga cualquier juego que se juega en un dispositivo electrónico, incluidas las versiones digitales de juegos de mesa, de cartas o de azar.

| Elemento de `cat:` | Definición (`rdfs:comment`) |
|---|---|
| `cat:JuegoDigital` | Juego que se juega en un dispositivo electrónico. Incluye los videojuegos y las versiones digitales de juegos que existen fuera del medio electrónico (ajedrez, solitario, póker, bingo). No incluye DLC ni software que no sea un juego. |
| `cat:EntornoEjecucion` | Hardware o sistema operativo donde se ejecuta un juego digital. No representa tiendas, fabricantes ni servicios. |
| `cat:compatibleCon` | Relación `JuegoDigital → EntornoEjecucion`: el juego puede ejecutarse en ese entorno. |
| `cat:steamAppId` | Steam App ID, como texto, de un juego digital publicado en Steam. |
| `cat:paginaFicha` | URL del documento que describe el juego (no es el juego). |

Tiene cuatro individuos: Hollow Knight y Celeste tal como los describe ese catálogo, el entorno «PC con Windows» y un **ejemplo de control**, «Ajedrez digital», que es un juego digital pero no un videojuego. El ejemplo de control sirve para comprobar que la alineación no clasifica como videojuego algo que no lo es.

En el avance, `cat:JuegoDigital` se había definido con la misma definición que `nexo:Videojuego`, lo que hacía la equivalencia trivial y artificial: un vocabulario construido para coincidir no demuestra nada. Por eso se redefinió con el significado habitual del término y se revisó cada correspondencia con el criterio siguiente.

## Criterio para elegir el tipo de correspondencia

Cada par candidato se evaluó con tres preguntas, en este orden:

1. **¿Las definiciones designan lo mismo?** Se comparan las definiciones de ambos vocabularios, no los nombres.
2. **¿Tienen la misma extensión?** Se busca un contraejemplo: un recurso que pertenezca a un concepto y no al otro. Si hay contraejemplo en un solo sentido, la relación es de **inclusión** (`rdfs:subClassOf` o `rdfs:subPropertyOf`); si no lo hay en ningún sentido, es **equivalencia**.
3. **¿Son verdaderas las inferencias?** Una equivalencia funciona en los dos sentidos: todo lo que se afirma de un lado se hereda en el otro, incluidos los dominios y rangos. Se comprueba con el razonador que no aparezcan hechos falsos.

| Par candidato | Contraejemplo encontrado | Correspondencia |
|---|---|---|
| `nexo:Videojuego` / `cat:JuegoDigital` | Ajedrez digital es juego digital y no videojuego. En sentido contrario no hay: todo videojuego se juega en un dispositivo electrónico. | `nexo:Videojuego rdfs:subClassOf cat:JuegoDigital` |
| `nexo:Plataforma` / `cat:EntornoEjecucion` | Ninguno: un entorno es el mismo sea cual sea el juego que ejecuta, y ninguna clase incluye tiendas ni fabricantes. | `owl:equivalentClass` |
| `nexo:disponibleEn` / `cat:compatibleCon` | «Ajedrez digital es compatible con PC» no puede expresarse con `disponibleEn`, cuyo dominio es `nexo:Videojuego`. | `nexo:disponibleEn rdfs:subPropertyOf cat:compatibleCon` |
| `nexo:idSteam` / `cat:steamAppId` | Un juego de cartas publicado en Steam tendría `steamAppId`, pero no `idSteam`. | `nexo:idSteam rdfs:subPropertyOf cat:steamAppId` |
| `nexo:HollowKnight` / `cat:app367520` | Mismo referente: Steam App ID 367520, ficha oficial y metadatos concordantes. | `owl:sameAs` |
| `nexo:Celeste` / `cat:app504230` | Mismo referente: Steam App ID 504230, ficha oficial y metadatos concordantes. | `owl:sameAs` |
| `nexo:PCWindows` / `cat:WindowsPC` | Ambos designan el entorno PC con Windows; ninguno representa la tienda Steam. | `owl:sameAs` |

El archivo `datos/correspondencias.ttl` contiene estas siete afirmaciones. Cada una lleva su justificación en una anotación `owl:Axiom`:

```turtle
nexo:Videojuego   rdfs:subClassOf     cat:JuegoDigital .
nexo:Plataforma   owl:equivalentClass cat:EntornoEjecucion .
nexo:disponibleEn rdfs:subPropertyOf  cat:compatibleCon .
nexo:idSteam      rdfs:subPropertyOf  cat:steamAppId .
nexo:HollowKnight owl:sameAs cat:app367520 .
nexo:Celeste      owl:sameAs cat:app504230 .
nexo:PCWindows    owl:sameAs cat:WindowsPC .

[] a owl:Axiom ;
   owl:annotatedSource nexo:Videojuego ;
   owl:annotatedProperty rdfs:subClassOf ;
   owl:annotatedTarget cat:JuegoDigital ;
   rdfs:comment "Todo videojuego es un juego que se juega en un dispositivo
     electrónico, pero no todo juego digital es un videojuego..."@es .
```

## Por qué Videojuego no es equivalente a JuegoDigital

Un **videojuego** es un juego creado para el medio electrónico: sus reglas, su mundo y su forma de interacción existen solo en el software. Un **juego digital** es cualquier juego que se juega en un dispositivo, incluidas las adaptaciones de juegos que existen fuera de él, como el ajedrez, el póker o el solitario, cuyas reglas no dependen del programa. Por eso todo videojuego es un juego digital, pero no todo juego digital es un videojuego. NexoPlay cataloga solo videojuegos: sus géneros (plataformas, metroidvania, rol), sus modos y su sistema de recomendaciones están pensados para ese tipo de obra.

El límite entre ambos conceptos no siempre es nítido: un ajedrez con campaña narrativa y diseño propio podría considerarse videojuego. Justamente por eso solo se afirma el sentido que se cumple en todos los casos (todo `nexo:Videojuego` es `cat:JuegoDigital`) y no el contrario. Esta jerarquía coincide con la de vocabularios reales: en schema.org, `VideoGame` es un subtipo de `Game` (Schema.org, 2026).

**Consecuencias de la jerarquía.**

- **Lo que se gana.** Una aplicación que use el vocabulario `cat:` ve los cinco juegos de NexoPlay como juegos digitales, con sus entornos (`compatibleCon`) y su Steam App ID, sin duplicar datos.
- **Lo que no ocurre.** Un `cat:JuegoDigital` no pasa a ser `nexo:Videojuego`. Solo entra al catálogo si existe un `owl:sameAs` revisado, como en Hollow Knight y Celeste. Así el catálogo de NexoPlay no se contamina con recursos que no son videojuegos.
- **Efecto sobre las propiedades.** La jerarquía entre clases obliga a usar subpropiedades. Si se declarara `nexo:disponibleEn owl:equivalentProperty cat:compatibleCon`, el triple `cat:ajedrezDigital cat:compatibleCon cat:WindowsPC` implicaría `cat:ajedrezDigital nexo:disponibleEn cat:WindowsPC` y, por el dominio de `disponibleEn`, `cat:ajedrezDigital a nexo:Videojuego`, que es falso. Ese es el error que habría producido la alineación del avance con un ejemplo como este; la prueba lo reproduce a propósito (sección 8.4).

Por esta razón **no se declara ningún `owl:equivalentProperty`**: los pares candidatos tienen el mismo significado, pero distinto alcance. El enunciado no exige usar todos los mecanismos y advierte contra las correspondencias artificiales; forzar esta habría producido inferencias falsas.

## Verificación con un razonador

RDFLib no aplica por sí mismo el significado de `rdfs:subClassOf`, `owl:sameAs` ni de las equivalencias. `src/prueba_rdflib.py` carga los dos vocabularios y las correspondencias, calcula el cierre deductivo OWL-RL y comprueba cuatro cosas (el procedimiento completo está en la sección 12.1):

```python
from owlrl import DeductiveClosure, OWLRL_Semantics
DeductiveClosure(OWLRL_Semantics).expand(grafo_integrado)
```

1. **La jerarquía funciona en el sentido correcto.** Sin usar `sameAs`, el razonador infiere `nexo:HollowKnight a cat:JuegoDigital`, `nexo:HollowKnight cat:compatibleCon nexo:PCWindows` y su `cat:steamAppId`.
2. **No funciona en el sentido incorrecto.** Ni el ejemplo de control ni `cat:app367520` (sin `sameAs`) se infieren como `nexo:Videojuego`.
3. **Contraejemplo.** Sobre una copia aparte se declaran las equivalencias descartadas (`Videojuego ≡ JuegoDigital`, `disponibleEn ≡ compatibleCon`) y se comprueba que el razonador clasifica el ajedrez como videojuego. Así queda demostrado por qué se descartaron.
4. **Integración por identidad.** La consulta Q5 («fichas del catálogo de prueba asociadas a juegos de NexoPlay») pasa de **0 a 2 filas**. La consulta Q6 (juegos digitales y si son videojuegos) pasa de 3 a 6 filas: los cinco juegos de NexoPlay aparecen como juegos digitales y videojuegos, y el ajedrez sigue apareciendo como no videojuego.

![Figura 7. Consultas Q5 y Q6 antes y después del cierre OWL-RL (`resultados/reporte_ejecucion.html`).](img/python_integracion.png){width=5.4in}

## Vinculación con las fuentes externas

Para el catálogo ampliado se aplicó un criterio más estricto. Una URL de IGDB, Steam o RAWG identifica un **documento que describe** el juego, no el juego mismo; por eso se enlaza con `rdfs:seeAlso` y `dcterms:source`, nunca con `owl:sameAs`. La identidad entre fuentes se establece por identificadores explícitos (ID de IGDB y su correspondencia Steam declarada en `external_games`), no por títulos. Los candidatos de Wikidata obtenidos por Steam App ID (propiedad P1733) se guardan como enlaces pendientes de revisión, porque Wikidata puede modelar la obra con otra granularidad (una saga, una edición). Declarar `owl:sameAs` en esos casos habría propagado hechos incorrectos.

# Consultas SPARQL implementadas

La aplicación usa las plantillas de `consultas/`, que la API completa con parámetros validados. Para este informe se añadieron dos consultas de análisis (C6 y C7). Las siete se ejecutaron contra Fuseki con el catálogo de 200 juegos. Todas declaran el prefijo `nexo:` definido en `consultas/prefijos.rq`.

- Script de ejecución: `scripts/evidencia_consultas.py`
- Resultados completos: `resultados/evidencia_consultas.json` y `resultados/evidencia_consultas.md`

| ID | Consulta | Formas SPARQL | Resultado | Tiempo |
|---|---|---|---|---:|
| C1 | Búsqueda con filtros | SELECT, OPTIONAL, BIND/COALESCE, LIMIT | 8 filas (página) | 52 ms |
| C2 | Conteo con filtros | COUNT | 48 juegos | 7 ms |
| C3 | Ficha de Hollow Knight | VALUES, UNION, OPTIONAL | 30 filas | 8 ms |
| C4 | Juegos relacionados | Ruta de propiedad `subgeneroDe*`, FILTER | 154 juegos, 256 filas | 142 ms |
| C5 | Disponibilidad | ASK | `true` | 10 ms |
| C6 | Géneros más representados | GROUP BY, COUNT, HAVING | 13 géneros | 37 ms |
| C7 | Grafo de afinidad | CONSTRUCT | 13 triples nuevos | 12 ms |

## C1. Búsqueda con filtros (`busqueda.rq`)

**Propósito:** listar los juegos que cumplen los filtros del catálogo. Si el juego no tiene fecha curada, se usa la primera fecha registrada en IGDB.

```sparql
SELECT DISTINCT ?id ?nombre ?fechaLanzamiento ?portada ?idSteam WHERE {
  ?juego a nexo:Videojuego ; nexo:identificador ?id ; nexo:nombre ?nombre .
  OPTIONAL { ?juego nexo:fechaLanzamiento ?fechaCurada }
  OPTIONAL { ?juego nexo:fechaPrimerLanzamiento ?fechaPrimera }
  BIND(COALESCE(?fechaCurada, ?fechaPrimera) AS ?fechaLanzamiento)
  OPTIONAL { ?juego nexo:portada ?portada }
  OPTIONAL { ?juego nexo:idSteam ?idSteam }
  # Filtros que inserta la API:
  ?juego nexo:disponibleEn ?p . ?p nexo:identificador "PCWindows" .
  ?juego nexo:tieneModo ?m .    ?m nexo:identificador "Cooperativo" .
}
ORDER BY LCASE(STR(?nombre)) ?id
LIMIT 8 OFFSET 0
```

**Resultado (primeras filas):**

| nombre | fechaLanzamiento | idSteam |
|---|---|---|
| Assassin's Creed IV Black Flag | 2013-10-29 | 242050 |
| Baldur's Gate III | 2023-08-03 | 1086940 |
| Borderlands 2 | 2012-09-18 | — |
| Brawlhalla | 2017-10-17 | 291550 |
| Call of Duty 4: Modern Warfare | 2007-11-05 | 7940 |

## C2. Conteo (`conteo.rq`)

**Propósito:** obtener el total de resultados para paginar y mostrar «48 títulos».

```sparql
SELECT (COUNT(DISTINCT ?juego) AS ?total) WHERE {
  ?juego a nexo:Videojuego ; nexo:identificador ?id ; nexo:nombre ?nombre .
  ?juego nexo:disponibleEn ?p . ?p nexo:identificador "PCWindows" .
  ?juego nexo:tieneModo ?m .    ?m nexo:identificador "Cooperativo" .
}
```

**Resultado:** `total = 48`.

## C3. Ficha de un juego (`ficha.rq`)

**Propósito:** reunir en una sola consulta todos los atributos y relaciones de un juego, incluidos sus enlaces externos. `VALUES` asocia cada propiedad con el campo de la respuesta y `UNION` separa los atributos literales de las relaciones con otros recursos.

```sparql
SELECT DISTINCT ?nombre ?campo ?valor ?recursoId WHERE {
  ?juego a nexo:Videojuego ; nexo:identificador "HollowKnight" ;
          nexo:nombre ?nombre .
  OPTIONAL {
    { VALUES (?propiedad ?campo) {
        (nexo:descripcion "descripcion") (nexo:idSteam "idSteam")
        (dcterms:source "fuentes") (rdfs:seeAlso "enlacesExternos") … }
      ?juego ?propiedad ?valor . }
    UNION
    { VALUES (?relacion ?campo) {
        (nexo:perteneceAGenero "generos") (nexo:disponibleEn "plataformas")
        (nexo:tieneModo "modos")
        (nexo:desarrolladoPor "desarrolladores") … }
      ?juego ?relacion ?recurso .
      ?recurso nexo:identificador ?recursoId ; nexo:nombre ?valor . }
  }
}
```

**Resultado:** 30 filas: 3 géneros, 10 plataformas, 1 modo, desarrollador y distribuidor (Team Cherry), y 4 enlaces externos (Steam, IGDB, RAWG y Wikidata `Q29300592`). Es la información que muestra la ficha de la aplicación (figura 10).

## C4. Juegos relacionados (`relacionados.rq`)

**Propósito:** encontrar juegos que comparten un género con el de origen, **incluidos los géneros padre**. Con la ruta `perteneceAGenero/subgeneroDe*`, Hollow Knight (Metroidvania) se conecta con otros juegos de Plataformas aunque ninguno sea Metroidvania. Esta consulta aprovecha la jerarquía de la ontología, algo que una búsqueda por texto no podría hacer.

```sparql
SELECT DISTINCT ?id ?nombre ?generoId ?genero WHERE {
  ?origen a nexo:Videojuego ; nexo:identificador "HollowKnight" ;
          nexo:perteneceAGenero/nexo:subgeneroDe* ?coincidencia .
  ?juego a nexo:Videojuego ; nexo:identificador ?id ; nexo:nombre ?nombre ;
         nexo:perteneceAGenero/nexo:subgeneroDe* ?coincidencia .
  ?coincidencia nexo:identificador ?generoId ; nexo:nombre ?genero .
  FILTER (?juego != ?origen)
}
ORDER BY ?id ?genero
```

**Resultado:** 154 juegos relacionados (256 filas juego–género). Por ejemplo, Celeste comparte Acción, Aventura y Plataformas. La API ordena estos candidatos con una puntuación explicable (Jaccard ponderado: géneros 55 %, modos 20 %, desarrolladores 15 %, plataformas 10 %) y la interfaz muestra los primeros 12 con los géneros que comparten.

## C5. Disponibilidad (`salud.rq`)

**Propósito:** comprobar que el dataset está cargado antes de atender peticiones (`GET /api/salud`).

```sparql
ASK { ?juego a nexo:Videojuego ; nexo:identificador ?id }
```

**Resultado:** `true`.

## C6. Géneros más representados (`analisis_generos.rq`)

**Propósito:** analizar la cobertura del catálogo. Gracias a la ruta `subgeneroDe*`, un juego Metroidvania cuenta también para Plataformas.

```sparql
SELECT ?genero (COUNT(DISTINCT ?juego) AS ?juegos) WHERE {
  ?juego a nexo:Videojuego ;
         nexo:perteneceAGenero/nexo:subgeneroDe* ?g .
  ?g nexo:nombre ?genero .
}
GROUP BY ?genero
HAVING (COUNT(DISTINCT ?juego) >= 10)
ORDER BY DESC(?juegos) ?genero
```

**Resultado:** Aventura 115, Acción 113, Disparos 60, Rol 51, Rompecabezas 32, Estrategia 31, Plataformas 31, Carreras 28, Simulación 26, Deportes 18, Lucha 18, Hack and slash 16, Arcade 10.

![Figura 8. Ejecución de C6 en la interfaz web de Apache Jena Fuseki.](img/sparql_fuseki_generos.png){width=6in}

## C7. Grafo de afinidad (`analisis_afinidad.rq`)

**Propósito:** generar un grafo RDF nuevo con una relación derivada, `compartePerfilCon`, que enlaza Hollow Knight con los juegos de Plataformas para PC que comparten su modo de juego. Este grafo podría exportarse o cargarse en otra aplicación.

```sparql
CONSTRUCT { ?origen nexo:compartePerfilCon ?otro . }
WHERE {
  ?origen a nexo:Videojuego ; nexo:identificador "HollowKnight" ;
          nexo:tieneModo ?modo ; nexo:perteneceAGenero ?genero .
  ?otro a nexo:Videojuego ; nexo:tieneModo ?modo ;
        nexo:perteneceAGenero ?genero ; nexo:disponibleEn ?plataforma .
  ?plataforma nexo:identificador "PCWindows" .
  ?genero nexo:identificador "Plataformas" .
  FILTER (?otro != ?origen)
}
```

**Resultado:** 13 triples, entre ellos `nexo:HollowKnight nexo:compartePerfilCon nexo:Celeste`, `nexo:Terraria` y `nexo:Portal2`.

## Consultas de verificación con RDFLib

Además, `src/prueba_rdflib.py` ejecuta seis consultas sobre el grafo curado sin necesidad de Fuseki. Su procedimiento se explica en la sección 12.1.

| Consulta | Resultado obtenido |
|---|---|
| Q1: catálogo con fechas | 5 juegos |
| Q2: cooperativos en PC | Portal 2, Stardew Valley, Terraria |
| Q3: recorrido de subgéneros | Celeste, Hollow Knight |
| Q4: relacionados con Hollow Knight | Celeste (Plataformas, Acción), Terraria (Aventura) |
| Q5: fichas integradas antes / después de OWL-RL | 0 filas / 2 filas |
| Q6: juegos digitales antes / después de OWL-RL | 3 filas / 6 filas; el ajedrez de control no es videojuego |

# Integración de la fuente externa

El proyecto usa las dos alternativas del enunciado: **API REST** (IGDB, Steam y RAWG) y **endpoint SPARQL** (Wikidata). La integración está en `src/clientes_apis.py` (clientes HTTP con caché, reintentos y límites de espera), `src/integrar_catalogo.py` (enriquecimiento de los 5 juegos curados) y `src/ampliar_catalogo.py` (catálogo de 200 juegos).

| Fuente | Tipo | Información que aporta | Cómo se consulta |
|---|---|---|---|
| IGDB | API REST (POST, lenguaje Apicalypse) | Géneros, plataformas, modos, empresas, fechas, portadas, descripción | `https://api.igdb.com/v4/games` con token OAuth de Twitch (`client_credentials`) |
| Steam | API REST | Verificación de la ficha y del App ID | `IStoreService/GetAppList` y `appdetails` de la tienda |
| RAWG | API REST (opcional) | ID de RAWG y géneros, solo si su enlace a Steam coincide | `https://api.rawg.io/api/games` |
| Wikidata | Endpoint SPARQL | Entidad de conocimiento asociada al Steam App ID (P1733) | `https://query.wikidata.org/sparql` |

## Cómo se realiza la consulta

Ejemplo de solicitud a IGDB por identificador:

```text
POST https://api.igdb.com/v4/games
Client-ID: <IGDB_CLIENT_ID>    Authorization: Bearer <token temporal>

fields name,url,summary,first_release_date,game_type,cover.image_id,
       screenshots.image_id,genres.name,platforms.name,
       platforms.platform_family.name,game_modes.name,
       involved_companies.company.name,involved_companies.developer,
       involved_companies.publisher;
where id = (14593, 1942, …); limit 50;
```

Consulta al endpoint SPARQL de Wikidata, agrupando varios App ID en una sola petición:

```sparql
PREFIX wdt: <http://www.wikidata.org/prop/direct/>
SELECT ?item ?steam ?nombre WHERE {
  VALUES ?steam { "367520" "504230" "413150" "105600" "620" }
  ?item wdt:P1733 ?steam .
  OPTIONAL { ?item rdfs:label ?nombre . FILTER(LANG(?nombre) = "en") }
}
```

## Cómo se procesan los resultados

1. **Identidad.** IGDB se consulta por ID o por la correspondencia Steam de `external_games`; no se toma el primer resultado de una búsqueda por nombre. RAWG solo se acepta si su enlace de tienda apunta exactamente a `store.steampowered.com/app/<idSteam>/`.
2. **Normalización al vocabulario.** Cada valor externo se mapea explícitamente a un individuo de la ontología: *Platform* y *Platformer* → `nexo:Plataformas`; *Single player* → `nexo:UnJugador`; *PC (Microsoft Windows)* → `nexo:PCWindows`. Los valores sin correspondencia se registran en el reporte en lugar de forzarlos.
3. **Generación de RDF.** Se crean los triples directos y su `rdf:Statement` con `dcterms:source` y fecha; las páginas externas se enlazan con `rdfs:seeAlso`.
4. **Reporte.** `resultados/catalogo/reporte_catalogo.json` registra la cobertura: 200 juegos, 200 con portada, 0 sin género, 0 sin modo, 94 sin Steam App ID (juegos de consola) y 0 incidencias.

Las respuestas se guardan en una caché local (`.cache/apis/`, fuera de Git) para poder repetir la importación sin red (`--sin-red`).

## Relación con los datos propios

La información externa no se muestra aparte: se incorpora al **mismo grafo** usando las clases y propiedades de la ontología. Un género que viene de IGDB se convierte en una relación `perteneceAGenero` con un individuo de `nexo:Genero`, de modo que las consultas C1–C7 funcionan igual para los 5 juegos curados y para los 195 importados. Los 5 juegos curados conservan sus datos revisados por el equipo y se **enriquecen** con lo externo (Hollow Knight pasó de 1 a 10 plataformas). En la aplicación, cada ficha muestra las **fuentes externas** de las que proviene su información (Steam, IGDB, Wikidata, RAWG) con enlaces para contrastarla.

## Manejo de credenciales

Las claves de Steam, IGDB y RAWG se configuran en un archivo `.env` local, excluido de Git; el repositorio solo contiene la plantilla `.env.example` sin valores. El token de Twitch se obtiene en tiempo de ejecución y permanece en memoria. La aplicación web **no necesita claves**: consulta el catálogo ya importado, por lo que cualquiera puede ejecutarla desde el repositorio.

# Descripción y funcionamiento de la aplicación

La aplicación web está en `frontend/` (Angular 22 con renderizado en servidor e hidratación) y consume la API de `backend/`. Todas las pantallas obtienen sus datos de Fuseki mediante las consultas SPARQL descritas.

| Endpoint de la API | Consulta SPARQL | Uso en la interfaz |
|---|---|---|
| `GET /api/salud` | `salud.rq` (ASK) | Comprobación de disponibilidad |
| `GET /api/opciones` | `opciones.rq` | Listas de géneros, plataformas y modos de los filtros |
| `GET /api/juegos` | `busqueda.rq` + `conteo.rq` | Catálogo con filtros y paginación |
| `GET /api/juegos/:id` | `ficha.rq` | Ficha del juego |
| `GET /api/juegos/:id/relacionados` | `perfiles.rq` | Recomendaciones explicadas y mapa de conexiones |
| `GET /api/comparar?ids=…` | `perfiles.rq` | Comparación de 2 o 3 juegos (solo API) |
| `POST /api/interpretar` | según intención | Asistente en lenguaje natural |

## Catálogo y filtros

La página principal presenta un juego destacado, el asistente y el catálogo. Los filtros de género, plataforma y modo se cargan del propio grafo y se reflejan en la URL, de modo que una selección puede compartirse. El filtro de género incluye los subgéneros.

![Figura 9. Catálogo filtrado: cooperativos para PC con Windows (48 títulos).](img/app_02_filtros.png){width=5.2in}

## Ficha del videojuego

Muestra los datos del juego, sus relaciones y las **fuentes externas** de las que proviene la información. Debajo, la sección «Si te gustó este, conecta con…» lista los juegos relacionados con los géneros que comparten, de modo que cada recomendación se explica.

![Figura 10. Ficha de Hollow Knight con fuentes externas (Steam, IGDB, Wikidata, RAWG) y recomendaciones explicadas.](img/app_03_ficha.png){width=5.2in}

## Explorador de conexiones

Representa visualmente al juego seleccionado y los títulos conectados, con los géneros compartidos como etiquetas, y una lista accesible por teclado con la misma información.

![Figura 11. Mapa de conexiones de Hollow Knight.](img/app_04_conexiones.png){width=5.2in}

## Asistente en lenguaje natural

El usuario escribe una petición; el intérprete local la convierte en una intención validada y la API ejecuta la consulta SPARQL correspondiente. En el ejemplo, «Quiero un juego cooperativo para PC» se interpreta como `{"intencion":"buscar","parametros":{"plataforma":"PCWindows","modo":"Cooperativo"}}`, y la respuesta muestra juegos reales del catálogo.

![Figura 12. Asistente: la petición se traduce a filtros y se responde con juegos del catálogo.](img/app_05_chat.png){width=5.6in}

## Ejecución

Desde la raíz del repositorio, con Java 17 o superior, Apache Jena Fuseki y Node.js 22 o superior:

```powershell
fuseki-server --localhost --file=resultados/catalogo/catalogo_integrado.ttl /nexoplay
npm --prefix backend ci;  npm --prefix backend start
npm --prefix frontend ci; npm --prefix frontend start   # http://localhost:4200
```

Las instrucciones completas, incluido el intérprete opcional, están en `README.md`, `docs/contrato_api.md`, `frontend/README.md` e `interprete/README.md`.

# Pruebas y resultados obtenidos

Todas las pruebas se ejecutaron el 10 de diciembre de 2026 en Windows 11 con Python 3.14.6, Node.js 24, Java 21 y Apache Jena Fuseki 6.2.0.

| Conjunto de pruebas | Qué verifica | Resultado |
|---|---|---|
| `src/prueba_rdflib.py` | Isomorfismo OWL ↔ Turtle, tipos, dominios y rangos, edición, Q1–Q6, alineación y cierre OWL-RL | `ESTADO: CORRECTO` |
| `tests/`, `interprete/tests` (pytest) | Importador sin red, desambiguación, caché, errores HTTP sin filtrar secretos; intérprete y validación de intenciones | 32 aprobadas |
| `backend/test/*.test.js` (dataset de 5 juegos) | Contrato de la API, validación de parámetros, errores 400/404/503, recomendaciones y comparación | 17/17 |
| `backend/test/catalogo-ampliado.integration.js` | Consultas sobre los 200 juegos: totales, filtros, fichas y relacionados | 5/5 |
| `frontend/test/ssr.test.mjs` | HTML renderizado en servidor: catálogo, filtros, ficha, relacionados, 404 y proxy | 6/6 |
| `ng build` | Compilación de producción de Angular | Sin errores |
| `scripts/evidencia_consultas.py` | Ejecución de C1–C7 sobre Fuseki | 7/7, entre 7 y 142 ms |
| Prueba manual en el navegador | Catálogo, filtros, ficha, conexiones y asistente con el modelo local | Correcto; el asistente respondió en unos 13 s |

## Procedimiento de la verificación semántica con Python y RDFLib

`src/prueba_rdflib.py` es la prueba principal del modelo semántico. No usa Fuseki, Internet ni modelos de lenguaje: solo los archivos del repositorio. Por eso cualquiera puede repetirla:

```
python -m pip install -r requirements.txt
python src/prueba_rdflib.py
```

Cada comprobación pasa por una función `require(condición, mensaje)`. Si una falla, el script se detiene con ese mensaje y **no genera el reporte**. Por lo tanto, que exista `reporte_ejecucion.html` con «ESTADO: CORRECTO» significa que se superaron todas las comprobaciones. El proceso tiene diez etapas.

**1. Carga y normalización de los dos formatos.** Se leen `datos/nexoplay.ttl` (Turtle) y `ontologia/nexoplay.owl` (RDF/XML guardado por Protégé) con `Graph().parse()`. Protégé omite el tipo `xsd:string` en los textos simples; según RDF 1.1, un literal sin tipo ni idioma es `xsd:string`. La función `normalizar_literales` lo hace explícito para poder comparar ambos grafos. *Resultado:* dos grafos de 287 triples.

**2. Isomorfismo entre OWL y Turtle.** `rdflib.compare.isomorphic` compara los grafos teniendo en cuenta los nodos en blanco, cuyos identificadores cambian entre archivos. Garantiza que el archivo editado en Protégé y el Turtle que usan las consultas describen el mismo modelo. *Resultado:* isomorfos.

**3. Conteo del esquema.** Se cuentan las clases, propiedades de objeto, propiedades de datos e individuos del espacio `nexo:` mediante `g.subjects(RDF.type, OWL.Class)` y equivalentes. *Resultado:* 6 clases, 6 propiedades de objeto, 8 de datos, 25 individuos y 5 videojuegos, por encima de los mínimos del enunciado.

**4. Validación de dominios, rangos y literales.** En OWL, `rdfs:domain` y `rdfs:range` no validan: un triple mal hecho no da error, sino que hace inferir un tipo equivocado. El script los convierte en comprobaciones explícitas:

```python
for prop in object_props:
    dom, ran = base.value(prop, RDFS.domain), base.value(prop, RDFS.range)
    for s, o in base.subject_objects(prop):
        require((s, RDF.type, dom) in base and (o, RDF.type, ran) in base, ...)
for prop in data_props:
    for s, o in base.subject_objects(prop):
        require(o.datatype == base.value(prop, RDFS.range) and not o.ill_typed, ...)
```

*Resultado:* todas las relaciones unen recursos del tipo declarado y todos los literales tienen el tipo correcto y un valor válido (por ejemplo, fechas `xsd:date` bien formadas).

**5. Completitud de los individuos.** Se comprueba que cada uno de los cinco videojuegos tenga nombre, Steam App ID, fecha, género, plataforma, desarrollador, distribuidor y modo. *Resultado:* ninguno incompleto.

**6. Recorrido del grafo.** `base.predicate_objects(nexo:HollowKnight)` obtiene todas las propiedades del juego. El recorrido se guarda en `validacion.json` (campo `recorrido_HollowKnight`).

**7. Manipulación del grafo.** Sobre una **copia**, para no alterar los archivos, se añade una anotación `rdfs:comment` y se comprueba que el grafo tiene un triple más. Luego se recupera el Steam App ID con `g.value()`, se elimina la anotación y se comprueba que la copia vuelve a ser isomorfa al original. Así se demuestran las operaciones de inserción, consulta y borrado de RDFLib.

**8. Consultas SPARQL sobre el grafo curado.** `Graph.query()` ejecuta Q1–Q4 y el script compara cada resultado con el valor esperado, calculado a mano a partir de los datos:

| Consulta | Qué demuestra | Esperado y obtenido |
|---|---|---|
| Q1 | Recuperar instancias con sus atributos | 5 juegos con fecha |
| Q2 | Combinar dos relaciones (plataforma y modo) | Portal 2, Stardew Valley, Terraria |
| Q3 | Ruta de propiedad `perteneceAGenero/subgeneroDe*` | Celeste y Hollow Knight (este, por ser Metroidvania) |
| Q4 | Agregación con `GROUP_CONCAT` para explicar la relación | Celeste (Plataformas, Acción), Terraria (Aventura) |

**9. Integración y razonamiento.** Es la parte que usa la alineación (sección 8):

a. Se cargan `datos/catalogo_prueba.ttl` y `datos/correspondencias.ttl` y se cuentan las correspondencias por tipo: 1 `equivalentClass`, 0 `equivalentProperty`, 1 `subClassOf`, 2 `subPropertyOf` y 3 `sameAs`. Además se comprueba que no exista `Videojuego ≡ JuegoDigital`.

b. Antes de confiar en los `owl:sameAs`, se comprueba que el Steam App ID de cada par coincida en ambos vocabularios. Si no coincidiera, el script se detiene.

c. Se calcula el cierre **sin los `sameAs`**, para aislar el efecto del esquema, y se comprueba la jerarquía en ambos sentidos (sección 8.4).

d. Sobre otra copia se declaran las equivalencias descartadas y se comprueba que producen el error esperado: el ajedrez de control pasa a ser `nexo:Videojuego`.

e. Se ejecutan Q5 y Q6 sobre la unión de los grafos antes y después del cierre completo. Q5 pasa de 0 a 2 filas y Q6 de 3 a 6, con el ajedrez como único no videojuego. El grafo pasa de 376 a 971 triples. Ese aumento incluye los triples axiomáticos que OWL-RL añade sobre el propio vocabulario, así que no equivale a datos nuevos.

**10. Salidas.** El script genera cuatro archivos en `resultados/`:

- `validacion.json`: resumen, verificaciones y filas de cada consulta.
- `salida_prueba.txt`: la misma salida de la consola.
- `reporte_ejecucion.html`: el reporte que se muestra en las figuras 7 y 13.
- `grafo_integrado_inferido.ttl`: el grafo resultante del razonamiento, para revisarlo en Protégé o en Fuseki.

El script tiene un límite, y lo declara en el propio reporte: OWL-RL calcula consecuencias, pero **no es un verificador completo de consistencia OWL DL**. Esa comprobación requiere un razonador OWL DL, como HermiT, que se puede ejecutar desde Protégé.

![Figura 13. Resumen de la ejecución de `src/prueba_rdflib.py` (10/12/2026, Python 3.14.6).](img/python_resumen.png){width=5.4in}

## Resultados relevantes


- La jerarquía de géneros aporta resultados que una búsqueda literal no encontraría: Hollow Knight se relaciona con 154 juegos gracias a `subgeneroDe*`, frente a 120 si solo se usan sus géneros directos (34 conexiones más).
- Las correspondencias OWL tienen un efecto medible y acotado: Q5 pasa de 0 a 2 resultados tras el razonamiento, y la jerarquía `Videojuego ⊑ JuegoDigital` no clasifica como videojuego al ejemplo de control.
- La importación cubre el 100 % de los juegos con género, modo y portada, sin incidencias abiertas.
- Las consultas responden en milisegundos sobre 30 894 triples, suficiente para una interfaz interactiva.


# Conclusiones

1. **La ontología aporta significado que se aprovecha en las consultas.** La relación `subgeneroDe` y las rutas de propiedad de SPARQL permiten responder «juegos parecidos a este» con una explicación (los géneros compartidos), algo que un esquema relacional plano no expresa sin código adicional.
2. **RDF facilita integrar fuentes heterogéneas.** Datos de IGDB, Steam, RAWG y Wikidata conviven en un mismo grafo bajo un vocabulario común, y las mismas consultas sirven para los juegos curados y los importados.
3. **La vinculación exige criterio, no solo herramientas.** Dos conceptos con nombres parecidos no son necesariamente equivalentes: `Videojuego` y `JuegoDigital` se relacionan por inclusión, y esa jerarquía obligó a usar subpropiedades. `owl:sameAs` se reservó para identidades verificadas y se usó `rdfs:seeAlso` para enlazar documentos. El razonador OWL-RL mostró que una equivalencia mal elegida propaga hechos falsos, lo que confirma la importancia de justificar cada correspondencia.
4. **La procedencia es parte del modelo.** Registrar la fuente de cada afirmación permite que la aplicación cite de dónde viene cada dato y que el catálogo se audite.
5. **Un modelo de lenguaje puede convivir con la Web Semántica sin reemplazarla.** El asistente solo interpreta la intención del usuario; los resultados siempre salen de SPARQL sobre el grafo, por lo que no inventa juegos.

**Trabajo futuro.** Mostrar en la interfaz la comparación y la puntuación detallada de recomendaciones que ya ofrece la API; revisar los candidatos de Wikidata para promover los confirmados a enlaces de identidad; ampliar la jerarquía de géneros y aplicar validación de formas con SHACL.

# Referencias bibliográficas

Apache Software Foundation. (2026). *Apache Jena Fuseki*. <https://jena.apache.org/documentation/fuseki2/>

Hitzler, P., Krötzsch, M., Parsia, B., Patel-Schneider, P. F., & Rudolph, S. (Eds.). (2012). *OWL 2 Web Ontology Language primer (second edition)*. W3C Recommendation. <https://www.w3.org/TR/owl2-primer/>

Harris, S., & Seaborne, A. (Eds.). (2013). *SPARQL 1.1 query language*. W3C Recommendation. <https://www.w3.org/TR/sparql11-query/>

Cyganiak, R., Wood, D., & Lanthaler, M. (Eds.). (2014). *RDF 1.1 concepts and abstract syntax*. W3C Recommendation. <https://www.w3.org/TR/rdf11-concepts/>

Beckett, D., Berners-Lee, T., Prud'hommeaux, E., & Carothers, G. (Eds.). (2014). *RDF 1.1 Turtle*. W3C Recommendation. <https://www.w3.org/TR/turtle/>

DCMI Usage Board. (2020). *DCMI metadata terms*. Dublin Core Metadata Initiative. <https://www.dublincore.org/specifications/dublin-core/dcmi-terms/>

RDFLib Team. (2026). *RDFLib documentation*. <https://rdflib.readthedocs.io/>

Schema.org. (2026). *VideoGame* (versión 30.1). <https://schema.org/VideoGame>

Herman, I. (2026). *OWL-RL: A simple implementation of the OWL 2 RL profile*. <https://owl-rl.readthedocs.io/>

Musen, M. A. (2015). The Protégé project: A look back and a look forward. *AI Matters, 1*(4), 4–12. <https://doi.org/10.1145/2757001.2757003>

Twitch Interactive. (2026). *IGDB API documentation*. <https://api-docs.igdb.com/>

Valve Corporation. (2026). *Steam Web API documentation*. <https://steamcommunity.com/dev>

RAWG. (2026). *RAWG Video Games Database API*. <https://rawg.io/apidocs>

Wikimedia Foundation. (2026). *Wikidata Query Service*. <https://www.wikidata.org/wiki/Wikidata:SPARQL_query_service>

Wikidata. (2026). *Property P1733: Steam application ID*. <https://www.wikidata.org/wiki/Property:P1733>
