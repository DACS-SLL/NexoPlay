"""Prueba reproducible: carga, recorrido, SPARQL, edición e integración OWL-RL.

Ejecutar desde cualquier carpeta: python ruta/a/src/prueba_rdflib.py
No consulta servicios externos ni usa un modelo de lenguaje.
"""
from pathlib import Path
from datetime import datetime, timezone
import json
import platform
import sys
from importlib.metadata import version
from html import escape
from rdflib import Graph, Namespace, RDF, RDFS, OWL, Literal, XSD, URIRef
from rdflib.compare import isomorphic
from owlrl import DeductiveClosure, OWLRL_Semantics

ROOT = Path(__file__).resolve().parents[1]
N = Namespace('https://example.org/nexoplay#')
C = Namespace('https://example.org/catalogo-prueba#')
PREFIX = ('PREFIX nexo: <https://example.org/nexoplay#>\nPREFIX cat: <https://example.org/catalogo-prueba#>\n'
          'PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\n')

QUERIES = {
    'Q1_catalogo': '''SELECT ?nombre ?fecha WHERE {
        ?juego a nexo:Videojuego; nexo:nombre ?nombre;
               nexo:fechaLanzamiento ?fecha.
    } ORDER BY ?nombre''',
    'Q2_cooperativos_pc': '''SELECT DISTINCT ?nombre WHERE {
        ?juego a nexo:Videojuego; nexo:nombre ?nombre;
               nexo:disponibleEn nexo:PCWindows;
               nexo:tieneModo nexo:Cooperativo.
    } ORDER BY ?nombre''',
    'Q3_jerarquia_generos': '''SELECT DISTINCT ?nombre WHERE {
        ?juego a nexo:Videojuego; nexo:nombre ?nombre;
               nexo:perteneceAGenero/nexo:subgeneroDe* nexo:Plataformas.
    } ORDER BY ?nombre''',
    'Q4_relacionados_hollow_knight': '''SELECT ?nombre
        (GROUP_CONCAT(DISTINCT ?generoNombre; separator=", ") AS ?coincidencias)
        WHERE {
            nexo:HollowKnight nexo:perteneceAGenero/nexo:subgeneroDe* ?genero.
            ?juego a nexo:Videojuego; nexo:nombre ?nombre;
                   nexo:disponibleEn nexo:PCWindows;
                   nexo:perteneceAGenero/nexo:subgeneroDe* ?genero.
            ?genero nexo:nombre ?generoNombre.
            FILTER(?juego != nexo:HollowKnight)
        } GROUP BY ?nombre ORDER BY ?nombre''',
    'Q5_integracion_identidad': '''SELECT DISTINCT ?nombre ?ficha WHERE {
        VALUES ?juego { nexo:HollowKnight nexo:Celeste }
        ?juego nexo:nombre ?nombre; cat:paginaFicha ?ficha.
    } ORDER BY ?nombre''',
    # Juegos digitales del grafo integrado e indicación de si también son videojuegos.
    'Q6_jerarquia_alineacion': '''SELECT DISTINCT ?nombre ?esVideojuego WHERE {
        ?juego a cat:JuegoDigital.
        OPTIONAL { ?juego nexo:nombre ?n }
        OPTIONAL { ?juego rdfs:label ?l }
        BIND(STR(COALESCE(?n, ?l)) AS ?nombre)
        BIND(EXISTS { ?juego a nexo:Videojuego } AS ?esVideojuego)
    } ORDER BY ?nombre'''
}
INTEGRACION = ('Q5', 'Q6')

def require(condition, message):
    if not condition:
        raise AssertionError(message)

def copy_graph(g):
    other = Graph()
    for prefix, uri in g.namespaces():
        other.bind(prefix, uri)
    other += g
    return other

def normalizar_literales(g):
    """RDF 1.1: texto sin idioma/tipo explícito tiene el tipo xsd:string.

    Protégé puede omitir ese tipo al guardar RDF/XML. Se explicita para
    comparar los grafos y comprobar los rangos de forma uniforme en RDFLib.
    """
    normalized = Graph()
    for prefix, uri in g.namespaces():
        normalized.bind(prefix, uri)
    for subject, predicate, obj in g:
        if isinstance(obj, Literal) and obj.language is None and obj.datatype is None:
            obj = Literal(str(obj), datatype=XSD.string)
        normalized.add((subject, predicate, obj))
    return normalized

def query(g, body):
    result = g.query(PREFIX + body)
    keys = [str(v) for v in result.vars]
    return [{k: str(v) if v is not None else None for k,v in zip(keys,row)} for row in result]

def main():
    out = ROOT/'resultados'
    out.mkdir(exist_ok=True)
    base = normalizar_literales(Graph().parse(ROOT/'datos/nexoplay.ttl',format='turtle'))
    owl = normalizar_literales(Graph().parse(ROOT/'ontologia/nexoplay.owl',format='xml'))
    require(isomorphic(base, owl), 'OWL y Turtle deben representar el mismo grafo inicial.')
    named = set(base.subjects(RDF.type, OWL.NamedIndividual))
    local_classes = {s for s in base.subjects(RDF.type,OWL.Class) if str(s).startswith(str(N))}
    object_props = {s for s in base.subjects(RDF.type,OWL.ObjectProperty) if str(s).startswith(str(N))}
    data_props = {s for s in base.subjects(RDF.type,OWL.DatatypeProperty) if str(s).startswith(str(N))}
    games = set(base.subjects(RDF.type,N.Videojuego))
    require(len(local_classes)==6 and len(object_props)==6 and len(data_props)==8, 'Revisar el esquema.')
    require(len(games)==5 and len(named)>=5, 'Se requieren cinco juegos y al menos cinco individuos.')
    require(all(isinstance(s,URIRef) for s in named), 'Los individuos deben tener URI.')

    # Recuperación de datos y verificación de los dominios y rangos explícitos.
    for prop in object_props:
        dom, ran = base.value(prop,RDFS.domain), base.value(prop,RDFS.range)
        for subject,obj in base.subject_objects(prop):
            require((subject,RDF.type,dom) in base and (obj,RDF.type,ran) in base,
                    f'Relación sin tipos esperados: {subject} {prop} {obj}')
    for prop in data_props:
        ran = base.value(prop,RDFS.range)
        for subject,obj in base.subject_objects(prop):
            require(isinstance(obj,Literal) and obj.datatype==ran and obj.ill_typed is not True,
                    f'Literal incorrecto: {subject} {prop} {obj}')
    for game in games:
        for prop in [N.nombre,N.idSteam,N.fechaLanzamiento,N.perteneceAGenero,N.disponibleEn,N.desarrolladoPor,N.publicadoPor,N.tieneModo]:
            require(any(base.objects(game,prop)),f'Falta información en {game}: {prop}')
    visited = sorted((str(p).split('#')[-1],str(o)) for p,o in base.predicate_objects(N.HollowKnight))

    # Manipulación sobre una copia: añadir, recuperar y eliminar una anotación.
    edited = copy_graph(base)
    temporary = (N.HollowKnight,RDFS.comment,Literal('Anotación temporal de la prueba',lang='es'))
    edited.add(temporary)
    require(temporary in edited and len(edited)==len(base)+1,'Falló la inserción.')
    require(edited.value(N.HollowKnight,N.idSteam)==Literal('367520',datatype=XSD.string),'Falló la recuperación.')
    edited.remove(temporary)
    require(isomorphic(base,edited),'La copia debe volver a su estado inicial.')

    results={name:query(base,body) for name,body in QUERIES.items() if not name.startswith(INTEGRACION)}
    require(len(results['Q1_catalogo'])==5,'Q1: se esperaban cinco juegos.')
    expected = {
        'Q2_cooperativos_pc': {'Portal 2','Stardew Valley','Terraria'},
        'Q3_jerarquia_generos': {'Celeste','Hollow Knight'},
        'Q4_relacionados_hollow_knight': {'Celeste','Terraria'}}
    for key,names in expected.items():
        require({r['nombre'] for r in results[key]}==names,f'Resultado inesperado: {key}')

    external=Graph().parse(ROOT/'datos/catalogo_prueba.ttl',format='turtle')
    links=Graph().parse(ROOT/'datos/correspondencias.ttl',format='turtle')
    equiv_classes=list(links.triples((None,OWL.equivalentClass,None)))
    equiv_props=list(links.triples((None,OWL.equivalentProperty,None)))
    sub_classes=list(links.triples((None,RDFS.subClassOf,None)))
    sub_props=list(links.triples((None,RDFS.subPropertyOf,None)))
    same_as=list(links.triples((None,OWL.sameAs,None)))
    require(len(equiv_classes)==1 and len(equiv_props)==0 and len(sub_classes)==1
            and len(sub_props)==2 and len(same_as)==3,'Revisar las correspondencias explícitas.')
    require((N.Videojuego,OWL.equivalentClass,C.JuegoDigital) not in links,
            'Videojuego y JuegoDigital no son equivalentes: se espera subClassOf.')

    # Verificar los criterios de identidad de los dos juegos antes del razonamiento.
    for local,remote,identifier in [(N.HollowKnight,C.app367520,'367520'),(N.Celeste,C.app504230,'504230')]:
        require(str(base.value(local,N.idSteam))==identifier==str(external.value(remote,C.steamAppId)),
                'Steam App ID no concordante: no es válido el enlace de identidad.')

    # Aislar la prueba de alineación del efecto de sameAs.
    schema_only=copy_graph(base)
    schema_only += external
    schema_only += links
    for triple in same_as:
        schema_only.remove(triple)
    DeductiveClosure(OWLRL_Semantics).expand(schema_only)
    # Sentido permitido: lo local se vuelve visible en el vocabulario más amplio.
    require((N.HollowKnight,RDF.type,C.JuegoDigital) in schema_only,'No se aplicó subClassOf.')
    require((N.HollowKnight,C.compatibleCon,N.PCWindows) in schema_only,'No se aplicó subPropertyOf (disponibleEn).')
    require((N.HollowKnight,C.steamAppId,Literal('367520',datatype=XSD.string)) in schema_only,'No se aplicó subPropertyOf (idSteam).')
    require((C.WindowsPC,RDF.type,N.Plataforma) in schema_only,'No se aplicó equivalentClass.')
    # Sentido no permitido: un juego digital cualquiera no se convierte en videojuego.
    require((C.ajedrezDigital,RDF.type,N.Videojuego) not in schema_only,'El ejemplo de control no debe ser videojuego.')
    require((C.app367520,RDF.type,N.Videojuego) not in schema_only,'Sin sameAs, la ficha externa no debe ser videojuego.')

    # Contraejemplo: con las equivalencias descartadas, el razonador clasificaría mal el ejemplo de control.
    rechazada=copy_graph(base)
    rechazada += external
    rechazada.add((N.Videojuego,OWL.equivalentClass,C.JuegoDigital))
    rechazada.add((N.disponibleEn,OWL.equivalentProperty,C.compatibleCon))
    DeductiveClosure(OWLRL_Semantics).expand(rechazada)
    require((C.ajedrezDigital,RDF.type,N.Videojuego) in rechazada,
            'El contraejemplo debía mostrar el error de la equivalencia descartada.')

    merged=copy_graph(base)
    merged += external
    merged += links
    explicit_size=len(merged)
    before=query(merged,QUERIES['Q5_integracion_identidad'])
    require(before==[],'Q5 debe tener cero filas antes de aplicar razonamiento.')
    jerarquia_antes=query(merged,QUERIES['Q6_jerarquia_alineacion'])
    inferred=copy_graph(merged)
    DeductiveClosure(OWLRL_Semantics).expand(inferred)
    after=query(inferred,QUERIES['Q5_integracion_identidad'])
    require({r['nombre'] for r in after}=={'Celeste','Hollow Knight'},'Q5 debe recuperar las dos fichas integradas.')
    require((C.ajedrezDigital,RDF.type,N.Videojuego) not in inferred,'El ejemplo de control no debe ser videojuego.')
    jerarquia=query(inferred,QUERIES['Q6_jerarquia_alineacion'])
    videojuegos={r['nombre'] for r in jerarquia if r['esVideojuego']=='true'}
    require(len(jerarquia_antes)==3 and len(jerarquia)==6,'Q6: se esperaban 3 juegos digitales antes y 6 después.')
    require(videojuegos=={'Celeste','Hollow Knight','Portal 2','Stardew Valley','Terraria'},'Q6: videojuegos inesperados.')
    results['Q5_antes_OWL_RL']=before
    results['Q5_despues_OWL_RL']=after
    results['Q6_antes_OWL_RL']=jerarquia_antes
    results['Q6_despues_OWL_RL']=jerarquia
    inferred.serialize(out/'grafo_integrado_inferido.ttl',format='turtle')

    report={
        'estado':'CORRECTO', 'fecha_utc':datetime.now(timezone.utc).isoformat(),
        'entorno':{'python':platform.python_version(),'rdflib':version('rdflib'),'owlrl':version('owlrl')},
        'resumen':{'clases':len(local_classes),'propiedades_objeto':len(object_props),
                   'propiedades_datos':len(data_props),'individuos_locales':len(named),
                   'videojuegos':len(games),'triples_locales':len(base),
                   'triples_catalogo_prueba':len(external),'triples_correspondencias':len(links),
                   'equivalentClass':len(equiv_classes),'equivalentProperty':len(equiv_props),
                   'subClassOf':len(sub_classes),'subPropertyOf':len(sub_props),
                   'sameAs_explicitos':len(same_as),'triples_integrados_antes':explicit_size,
                   'triples_integrados_despues':len(inferred)},
        'verificaciones':{'owl_ttl_isomorfos':True,'dominios_y_rangos_explicitos':True,
                          'literales_tipados':True,'insercion_recuperacion_eliminacion':True,
                          'alineacion_sin_sameAs':True,'identidad_con_id_revisado':True,
                          'jerarquia_en_un_solo_sentido':True,'contraejemplo_equivalencia_descartada':True},
        'consultas':results,'recorrido_HollowKnight':visited,
        'nota':'RDFLib no aplica inferencias OWL automáticamente. El cierre se calcula explícitamente con owlrl; no es una comprobación general de consistencia OWL DL.'}
    (out/'validacion.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    lines=['NEXOPLAY | PRUEBA PYTHON + RDFLIB','ESTADO: CORRECTO',
           f"Python {report['entorno']['python']} | RDFLib {version('rdflib')} | OWL-RL {version('owlrl')}"]
    for key,value in report['resumen'].items(): lines.append(f'{key}: {value}')
    lines += ['','Verificaciones: todas correctas.','Edición: añadir -> recuperar -> eliminar; grafo original intacto.',
              'Alineación: Videojuego subClassOf JuegoDigital; el ejemplo de control no se clasifica como videojuego.']
    resumen_fin=len(lines)
    for name,rows in results.items():
        lines += ['',f'{name}: {len(rows)} fila(s)']
        lines += [' | '.join(f'{k}={v}' for k,v in row.items()) for row in rows]
    output='\n'.join(lines)+'\n'
    (out/'salida_prueba.txt').write_text(output,encoding='utf-8')
    html=['<!doctype html><html lang="es"><meta charset="utf-8"><title>NexoPlay - ejecución RDFLib</title>',
          '<style>body{font:18px Segoe UI,Arial;margin:38px;color:#172b45;max-width:1180px}h1{font-size:30px}h2{font-size:22px;margin-top:28px}pre{font:16px Consolas,monospace;background:#f1f5f9;padding:20px;white-space:pre-wrap;border-radius:10px}.ok{background:#e5f4ed;padding:16px;border-left:5px solid #147d58}table{border-collapse:collapse;width:100%;font-size:17px}td,th{border:1px solid #ccd7e3;padding:10px;text-align:left}th{background:#eaf0f8}small{color:#536579}</style>',
          '<h1>NexoPlay | evidencia de ejecución de Python</h1>',
          '<p class="ok"><b>ESTADO: CORRECTO.</b> Carga, recorrido, SPARQL, edición e integración verificadas.</p>',
          '<p>Este reporte se genera únicamente después de superar las comprobaciones del script.</p>',
          '<pre>'+escape('\n'.join(lines[:resumen_fin]))+'</pre>']
    for name,rows in results.items():
        html.append('<h2>'+escape(name)+f' ({len(rows)} filas)</h2>')
        if rows:
            keys=list(rows[0])
            html.append('<table><tr>'+''.join('<th>'+escape(k)+'</th>' for k in keys)+'</tr>')
            for row in rows:
                html.append('<tr>'+''.join('<td>'+escape(str(row[k]))+'</td>' for k in keys)+'</tr>')
            html.append('</table>')
        else: html.append('<p>Sin coincidencias antes del cierre OWL-RL.</p>')
    html.append('<h2>Nota metodológica</h2><p>'+escape(report['nota'])+'</p><small>Fecha UTC de ejecución: '+escape(report['fecha_utc'])+'</small></html>')
    (out/'reporte_ejecucion.html').write_text('\n'.join(html),encoding='utf-8')
    print(output)
    return report

if __name__=='__main__':
    try:
        main()
    except Exception as error:
        print(f'ERROR: {error}',file=sys.stderr)
        raise
