# NexoPlay - avance semántico

Primera representación semántica del recomendador de videojuegos propuesto en la semana 13. Esta entrega contiene una ontología, datos RDF, pruebas con Python y una alineación con un catálogo controlado de prueba. No implementa la aplicación web ni el modelo de lenguaje.

La revisión manual en Protégé fue realizada por el equipo. Se incorporan cuatro capturas suministradas por el usuario: clases, propiedades de objeto, propiedades de datos e individuos. La exportación guardada desde Protégé se conserva como `ontologia/nexoplay.rdf` y se utiliza también como entregable `ontologia/nexoplay.owl`, con su Turtle sincronizado. El informe contiene estas evidencias y las capturas del reporte de ejecución de Python.

## Integrantes

- Joel Robert Urday Jerí.
- Rodrigo Infanzon Acosta.
- Rodrigo Aldair Tineo Huaynacho.
- Daniel Antonio Casas Soto.

## Plan de trabajo de la siguiente semana

El [plan semanal editable](docs/Plan_Semanal_NexoPlay.docx) distribuye las tareas de los cuatro integrantes durante siete días, con una dedicación propuesta de 14 a 16 horas por persona. Incluye entregables, cronograma diario, especificación de la API, criterios de aceptación y guion de demostración. Parte de la ontología revisada y propone un catálogo de aplicación de 15 juegos, una interfaz local, consultas SPARQL y un módulo experimental de lenguaje natural.

También está disponible como [documento de Google Docs](https://docs.google.com/document/d/1KaBzSb6A1nNxqOozFuMIm4gI_zDNrhPkkb4w3BYUP00/edit).

## Entregables

| Archivo | Contenido |
|---|---|
| [ontologia/nexoplay.owl](ontologia/nexoplay.owl) | Ontología revisada y guardada desde Protégé en RDF/XML, con clases, propiedades e individuos. |
| [ontologia/nexoplay.rdf](ontologia/nexoplay.rdf) | Exportación original suministrada por el equipo después de revisar la ontología en Protégé. |
| [datos/nexoplay.ttl](datos/nexoplay.ttl) | El mismo grafo inicial en Turtle; no necesita descargar imports. |
| [src/prueba_rdflib.py](src/prueba_rdflib.py) | Carga, recorrido, edición, cinco consultas SPARQL y pruebas de integración. |
| [datos/correspondencias.ttl](datos/correspondencias.ttl) | Dos equivalentClass, dos equivalentProperty y tres sameAs justificados mediante anotaciones OWL. |
| [datos/catalogo_prueba.ttl](datos/catalogo_prueba.ttl) | Segundo vocabulario y conjunto de prueba necesarios para reproducir la integración. |
| [docs/Informe_NexoPlay_Avance_Semantico.pdf](docs/Informe_NexoPlay_Avance_Semantico.pdf) | Informe breve con explicación y capturas de funcionamiento. |
| [resultados/validacion.json](resultados/validacion.json) | Resultados estructurados de la ejecución. |
| [resultados/salida_prueba.txt](resultados/salida_prueba.txt) | Salida de la prueba en texto. |
| [resultados/reporte_ejecucion.html](resultados/reporte_ejecucion.html) | Reporte HTML generado al completar correctamente las verificaciones. |

## Ejecución reproducible

Requisitos: Python 3.10 o superior. Entorno comprobado: Python 3.12.14, RDFLib 7.6.0 y OWL-RL 7.6.2.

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

El script de construcción genera RDF/XML y Turtle. La edición y revisión en Protégé se realizan sobre `ontologia/nexoplay.owl`. Si se cambia el contenido de la ontología, debe sincronizarse el Turtle antes de repetir la prueba de isomorfismo.

La versión entregada utiliza la exportación revisada en Protégé. Ejecutar `construir_datos.py` reconstruye la versión inicial a partir del código. En las comparaciones, `prueba_rdflib.py` normaliza los textos sin idioma ni tipo explícito como `xsd:string`, conforme a RDF 1.1; así admite la serialización que produce Protégé. La exportación añade la declaración de `xsd:date` como datatype: el grafo local sincronizado tiene 287 triples.

Para regenerar el PDF usando las capturas y los resultados ya existentes:

```bash
python -m pip install -r requirements-docs.txt
python scripts/crear_informe.py
```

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
6. Aplica las equivalencias sin sameAs para comprobar aisladamente la alineación del esquema.
7. Integra el catálogo de prueba y aplica el cierre OWL-RL para observar el efecto de los enlaces de identidad.

Resultados esperados: Q1 devuelve cinco juegos; Q2 devuelve Portal 2, Stardew Valley y Terraria; Q3 devuelve Celeste y Hollow Knight; Q4 devuelve Celeste y Terraria con sus géneros compartidos. Q5 obtiene cero filas antes del razonamiento y dos después.

RDFLib no aplica automáticamente el significado de las equivalencias ni de sameAs. Por eso se invoca explícitamente `DeductiveClosure(OWLRL_Semantics).expand(grafo)`. Esta prueba no sustituye una comprobación general de consistencia OWL DL.

## Justificación de las correspondencias

Los espacios `https://example.org/nexoplay#` y `https://example.org/catalogo-prueba#` son identificadores de ejemplo; no se afirma que alojen servicios públicos ni que el segundo vocabulario pertenezca a Steam o RAWG.

| Correspondencia | Justificación |
|---|---|
| `nexo:Videojuego owl:equivalentClass cat:JuegoDigital` | Ambos vocabularios definen la misma clase de obras digitales de videojuego; sus ejemplos no representan páginas ni licencias. |
| `nexo:Plataforma owl:equivalentClass cat:EntornoEjecucion` | Ambas clases significan entorno de ejecución del juego, con la misma extensión prevista. |
| `nexo:disponibleEn owl:equivalentProperty cat:compatibleCon` | Misma relación juego-entorno, mismo sentido y dominios/rangos equivalentes. No significa crossplay. |
| `nexo:idSteam owl:equivalentProperty cat:steamAppId` | Mismo sistema de identificación y mismo tipo de valor: cadena Steam App ID del juego base. |
| `nexo:HollowKnight owl:sameAs cat:app367520` | Ambos recursos designan el juego base con Steam App ID 367520, ficha y metadatos concordantes. |
| `nexo:Celeste owl:sameAs cat:app504230` | Ambos recursos designan el juego base con Steam App ID 504230, ficha y metadatos concordantes. |
| `nexo:PCWindows owl:sameAs cat:WindowsPC` | Ambos recursos definen el mismo entorno PC con Windows. |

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
