"""Genera los archivos RDF del avance de NexoPlay. No necesita conexión a Internet."""
from pathlib import Path
from datetime import date
from rdflib import Graph, Namespace, Literal, RDF, RDFS, OWL, XSD, BNode
from rdflib.namespace import DCTERMS

ROOT = Path(__file__).resolve().parents[1]
N = Namespace('https://example.org/nexoplay#')
C = Namespace('https://example.org/catalogo-prueba#')

def graph():
    g = Graph()
    for prefix, ns in [('nexo', N), ('cat', C), ('owl', OWL), ('rdfs', RDFS), ('xsd', XSD), ('dcterms', DCTERMS)]:
        g.bind(prefix, ns)
    return g

def label(g, subject, value, description=None):
    g.add((subject, RDFS.label, Literal(value, lang='es')))
    if description:
        g.add((subject, RDFS.comment, Literal(description, lang='es')))

def axiom(g, s, p, o, justification):
    g.add((s, p, o))
    a = BNode()
    for pred, obj in [(RDF.type, OWL.Axiom), (OWL.annotatedSource, s),
                      (OWL.annotatedProperty, p), (OWL.annotatedTarget, o),
                      (RDFS.comment, Literal(justification, lang='es'))]:
        g.add((a, pred, obj))

def build():
    for name in ['ontologia', 'datos', 'src', 'resultados', 'docs/capturas']:
        (ROOT/name).mkdir(parents=True, exist_ok=True)
    g = graph()
    iri = N.Ontologia
    g.add((iri, RDF.type, OWL.Ontology))
    label(g, iri, 'NexoPlay - ontología inicial', 'Continuidad de la propuesta de la semana 13. Catálogo académico parcial; no constituye una aplicación completa.')
    g.add((iri, OWL.versionInfo, Literal('1.0 - avance semántico')))
    g.add((iri, DCTERMS.created, Literal(date(2026,11,29), datatype=XSD.date)))
    for p in [DCTERMS.source, DCTERMS.created, DCTERMS.modified]:
        g.add((p, RDF.type, OWL.AnnotationProperty))

    classes = {
        'Videojuego': ('Videojuego', 'Obra de videojuego digital; los ejemplos representan juegos base para PC identificados por su Steam App ID, no páginas web, licencias ni DLC.'),
        'Genero': ('Género', 'Categoría de jugabilidad del vocabulario controlado, incluidos sus subgéneros. Sus categorías concretas se modelan como individuos.'),
        'Plataforma': ('Plataforma', 'Entorno de ejecución de videojuegos. PCWindows significa PC con sistema Windows; no representa la tienda Steam.'),
        'Desarrollador': ('Desarrollador', 'Persona u organización que participa en el desarrollo de un videojuego.'),
        'Distribuidor': ('Distribuidor', 'Persona u organización que publica un videojuego, equivalente al papel de publisher en esta muestra.'),
        'ModoDeJuego': ('Modo de juego', 'Modalidad de participación: un jugador, multijugador o cooperativo. No expresa compatibilidad entre plataformas.')}
    for name, (title, desc) in classes.items():
        g.add((N[name], RDF.type, OWL.Class))
        label(g, N[name], title, desc)
    objects = {
        'perteneceAGenero': ('Videojuego', 'Genero', 'Clasificación curada de un juego en una categoría de jugabilidad.'),
        'disponibleEn': ('Videojuego', 'Plataforma', 'El videojuego puede ejecutarse en la plataforma indicada; no indica precio ni disponibilidad comercial actual.'),
        'desarrolladoPor': ('Videojuego', 'Desarrollador', 'Relaciona un videojuego con cada desarrollador registrado.'),
        'publicadoPor': ('Videojuego', 'Distribuidor', 'Relaciona un videojuego con su publisher registrado en la fuente consultada.'),
        'tieneModo': ('Videojuego', 'ModoDeJuego', 'Indica una modalidad soportada por el videojuego.'),
        'subgeneroDe': ('Genero', 'Genero', 'Relaciona directamente una categoría específica con otra más general; las cadenas se recorren con SPARQL.')}
    for name, (dom, ran, desc) in objects.items():
        g.add((N[name], RDF.type, OWL.ObjectProperty))
        g.add((N[name], RDFS.domain, N[dom]))
        g.add((N[name], RDFS.range, N[ran]))
        label(g, N[name], name, desc)
    data = {
        'identificador': (OWL.Thing, XSD.string), 'nombre': (OWL.Thing, XSD.string),
        'descripcion': (OWL.Thing, XSD.string), 'fechaLanzamiento': (N.Videojuego, XSD.date),
        'idSteam': (N.Videojuego, XSD.string), 'idRAWG': (N.Videojuego, XSD.integer),
        'familia': (N.Plataforma, XSD.string), 'sitioWeb': (OWL.Thing, XSD.anyURI)}
    for name, (dom, ran) in data.items():
        g.add((N[name], RDF.type, OWL.DatatypeProperty))
        g.add((N[name], RDFS.domain, dom))
        g.add((N[name], RDFS.range, ran))
        label(g, N[name], name)
    label(g, N.idRAWG, 'idRAWG', 'Propiedad opcional reservada para una futura integración; no se asignan identificadores RAWG sin verificarlos.')
    label(g, N.fechaLanzamiento, 'fechaLanzamiento', 'Fecha de lanzamiento indicada en la ficha de Steam consultada; no se presupone la misma fecha en todas las plataformas.')
    label(g, N.idSteam, 'idSteam', 'Identificador textual Steam App ID del juego base; se contrasta manualmente, sin declarar una clave OWL global.')

    def individual(name, kinds, title, desc=None):
        uri = N[name]
        g.add((uri, RDF.type, OWL.NamedIndividual))
        for kind in kinds:
            g.add((uri, RDF.type, N[kind]))
        g.add((uri, N.identificador, Literal(name, datatype=XSD.string)))
        g.add((uri, N.nombre, Literal(title, datatype=XSD.string)))
        label(g, uri, title)
        if desc:
            g.add((uri, N.descripcion, Literal(desc, datatype=XSD.string)))
        return uri

    genres = {
        'Accion': ('Acción', None), 'Aventura': ('Aventura', None),
        'Plataformas': ('Plataformas', 'Accion'),
        'Metroidvania': ('Metroidvania', 'Plataformas'),
        'PlataformasPrecision': ('Plataformas de precisión', 'Plataformas'),
        'Sandbox': ('Sandbox', None), 'Simulacion': ('Simulación', None),
        'SimulacionAgricola': ('Simulación agrícola', 'Simulacion'),
        'Rol': ('Rol', None), 'Rompecabezas': ('Rompecabezas', None)}
    for name, (title, parent) in genres.items():
        individual(name, ['Genero'], title)
        if parent:
            g.add((N[name], N.subgeneroDe, N[parent]))
    for name, title in [('UnJugador', 'Un jugador'), ('Multijugador', 'Multijugador'), ('Cooperativo', 'Cooperativo')]:
        individual(name, ['ModoDeJuego'], title)
    individual('PCWindows', ['Plataforma'], 'PC con Windows')
    g.add((N.PCWindows, N.familia, Literal('PC', datatype=XSD.string)))
    studios = [('TeamCherry','Team Cherry',True), ('MaddyMakesGames','Maddy Makes Games Inc.',True),
               ('ExtremelyOKGames','Extremely OK Games, Ltd.',False), ('ConcernedApe','ConcernedApe',True),
               ('ReLogic','Re-Logic',True), ('Valve','Valve',True)]
    for name, title, publisher in studios:
        individual(name, ['Desarrollador'] + (['Distribuidor'] if publisher else []), title)

    games = [
        ('HollowKnight','Hollow Knight','367520','2017-02-24',['Metroidvania','Aventura'],['TeamCherry'],'TeamCherry',['UnJugador'],
         'Aventura de exploración y combate con progresión por habilidades.'),
        ('Celeste','Celeste','504230','2018-01-25',['PlataformasPrecision'],['MaddyMakesGames','ExtremelyOKGames'],'MaddyMakesGames',['UnJugador'],
         'Juego de plataformas de precisión centrado en superar desafíos de movimiento.'),
        ('StardewValley','Stardew Valley','413150','2016-02-26',['SimulacionAgricola','Rol'],['ConcernedApe'],'ConcernedApe',['UnJugador','Multijugador','Cooperativo'],
         'Simulación de vida rural con cultivo, exploración y participación cooperativa.'),
        ('Terraria','Terraria','105600','2011-05-16',['Sandbox','Aventura'],['ReLogic'],'ReLogic',['UnJugador','Multijugador','Cooperativo'],
         'Aventura de exploración, construcción y combate en un mundo modificable.'),
        ('Portal2','Portal 2','620','2011-04-18',['Rompecabezas'],['Valve'],'Valve',['UnJugador','Multijugador','Cooperativo'],
         'Resolución de rompecabezas con portales y un modo cooperativo.')]
    for name,title,steam,released,categories,devs,pub,modes,desc in games:
        uri = individual(name,['Videojuego'],title,desc)
        g.add((uri,N.idSteam,Literal(steam,datatype=XSD.string)))
        g.add((uri,N.fechaLanzamiento,Literal(released,datatype=XSD.date)))
        g.add((uri,N.disponibleEn,N.PCWindows))
        g.add((uri,N.publicadoPor,N[pub]))
        for category in categories: g.add((uri,N.perteneceAGenero,N[category]))
        for dev in devs: g.add((uri,N.desarrolladoPor,N[dev]))
        for mode in modes: g.add((uri,N.tieneModo,N[mode]))
        g.add((uri,DCTERMS.source,Namespace('https://store.steampowered.com/app/')[steam+'/']))
        g.add((uri,DCTERMS.modified,Literal('2026-11-29',datatype=XSD.date)))
    g.serialize(ROOT/'datos/nexoplay.ttl',format='turtle')
    g.serialize(ROOT/'ontologia/nexoplay.owl',format='pretty-xml')

    c = graph()
    c.add((C.Ontologia,RDF.type,OWL.Ontology))
    label(c,C.Ontologia,'Catálogo de prueba controlado',
          'Vocabulario alternativo creado por el equipo para la práctica; no representa a RAWG ni a Steam como ontología oficial.')
    for name, desc in [
        ('JuegoDigital','Misma definición que nexo:Videojuego: obra digital de videojuego; los ejemplos son juegos base, no documentos ni DLC.'),
        ('EntornoEjecucion','Misma definición que nexo:Plataforma: entorno donde el videojuego puede ejecutarse.')]:
        c.add((C[name],RDF.type,OWL.Class)); label(c,C[name],name,desc)
    for name, dom, ran, kind, desc in [
        ('compatibleCon',C.JuegoDigital,C.EntornoEjecucion,OWL.ObjectProperty,'Misma relación que nexo:disponibleEn: un juego puede ejecutarse en un entorno; no significa crossplay.'),
        ('steamAppId',C.JuegoDigital,XSD.string,OWL.DatatypeProperty,'Mismo Steam App ID textual del juego base que nexo:idSteam.'),
        ('paginaFicha',C.JuegoDigital,XSD.anyURI,OWL.DatatypeProperty,'URL del documento de catálogo que describe el juego; no es la identidad del videojuego.')]:
        c.add((C[name],RDF.type,kind)); c.add((C[name],RDFS.domain,dom)); c.add((C[name],RDFS.range,ran)); label(c,C[name],name,desc)
    c.add((C.WindowsPC,RDF.type,OWL.NamedIndividual)); c.add((C.WindowsPC,RDF.type,C.EntornoEjecucion)); label(c,C.WindowsPC,'PC con Windows')
    for uri,title,steam in [(C.app367520,'Hollow Knight','367520'),(C.app504230,'Celeste','504230')]:
        c.add((uri,RDF.type,OWL.NamedIndividual)); c.add((uri,RDF.type,C.JuegoDigital)); label(c,uri,title)
        c.add((uri,C.steamAppId,Literal(steam,datatype=XSD.string)))
        c.add((uri,C.compatibleCon,C.WindowsPC))
        c.add((uri,C.paginaFicha,Literal('https://store.steampowered.com/app/'+steam+'/',datatype=XSD.anyURI)))
    c.serialize(ROOT/'datos/catalogo_prueba.ttl',format='turtle')

    a=graph()
    a.add((N.Alineacion,RDF.type,OWL.Ontology))
    label(a,N.Alineacion,'Alineación de NexoPlay con el catálogo de prueba',
          'Correspondencias manuales basadas en definiciones coincidentes e identidades revisadas. Cargar junto con ambos vocabularios; no descarga imports.')
    axiom(a,N.Videojuego,OWL.equivalentClass,C.JuegoDigital,
          'Ambas clases designan obras digitales de videojuego con la misma extensión prevista; se excluyen fichas web, licencias y DLC como recursos de ejemplo.')
    axiom(a,N.Plataforma,OWL.equivalentClass,C.EntornoEjecucion,
          'Ambas clases designan exactamente entornos de ejecución, no fabricantes ni tiendas.')
    axiom(a,N.disponibleEn,OWL.equivalentProperty,C.compatibleCon,
          'Mismo sentido juego-entorno, dominios y rangos equivalentes, y mismo criterio de ejecutabilidad; no se refiere a crossplay ni a disponibilidad comercial.')
    axiom(a,N.idSteam,OWL.equivalentProperty,C.steamAppId,
          'Ambas propiedades asignan el Steam App ID del mismo juego base como cadena de texto; no son identificadores de RAWG ni de otra tienda.')
    for local,remote,steam in [(N.HollowKnight,C.app367520,'367520'),(N.Celeste,C.app504230,'504230')]:
        axiom(a,local,OWL.sameAs,remote,
              f'Revisión manual: ambos recursos designan el mismo juego base para PC con Steam App ID {steam}, misma ficha oficial y metadatos concordantes; no basta la coincidencia del nombre.')
    axiom(a,N.PCWindows,OWL.sameAs,C.WindowsPC,
          'Ambos recursos designan el mismo entorno PC con Windows por definición explícita del catálogo de prueba; no se identifica con Steam ni con cualquier plataforma PC.')
    a.serialize(ROOT/'datos/correspondencias.ttl',format='turtle')
    print('Generados: ontologia/nexoplay.owl, datos/nexoplay.ttl, datos/catalogo_prueba.ttl y datos/correspondencias.ttl')

if __name__ == '__main__':
    build()
