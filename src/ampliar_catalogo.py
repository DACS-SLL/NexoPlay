"""Descubre videojuegos en IGDB y amplía el catálogo RDF conservando los ejemplos curados.

python src/ampliar_catalogo.py --total 200
python src/ampliar_catalogo.py --total 200 --sin-red
"""
import argparse
from collections import Counter, defaultdict
from datetime import date, datetime, time, timezone
import json
from pathlib import Path
import re
import sys

from rdflib import Graph, Literal, OWL, RDF, RDFS, URIRef, XSD
from rdflib.namespace import DCTERMS

from clientes_apis import ErrorFuente, HTTP, IGDB, nombre_normalizado
from configuracion import Configuracion, ROOT
from integrar_catalogo import N, PLATAFORMAS, enlazar, triple_con_fuente, validar_grafo

# Traducciones controladas de categorías observadas en IGDB. Indie se omite:
# la independencia de producción no se interpreta como género de jugabilidad.
GENEROS = {
    'pointandclick': ('PointAndClick', 'Point-and-click', 'Aventura'),
    'fighting': ('Lucha', 'Lucha', 'Accion'),
    'shooter': ('Disparos', 'Disparos', 'Accion'),
    'music': ('Musica', 'Música', None),
    'platform': ('Plataformas', 'Plataformas', None),
    'puzzle': ('Rompecabezas', 'Rompecabezas', None),
    'racing': ('Carreras', 'Carreras', None),
    'realtimestrategyrts': ('EstrategiaTiempoReal', 'Estrategia en tiempo real', 'Estrategia'),
    'roleplayingrpg': ('Rol', 'Rol', None),
    'simulator': ('Simulacion', 'Simulación', None),
    'sport': ('Deportes', 'Deportes', None),
    'strategy': ('Estrategia', 'Estrategia', None),
    'turnbasedstrategytbs': ('EstrategiaTurnos', 'Estrategia por turnos', 'Estrategia'),
    'tactical': ('Tactica', 'Táctica', 'Estrategia'),
    'hackandslashbeatemup': ('HackAndSlash', 'Hack and slash / Beat em up', 'Accion'),
    'quiztrivia': ('Trivia', 'Trivia', None),
    'pinball': ('Pinball', 'Pinball', None),
    'adventure': ('Aventura', 'Aventura', None),
    'arcade': ('Arcade', 'Arcade', None),
    'visualnovel': ('NovelaVisual', 'Novela visual', None),
    'cardboardgame': ('CartasTablero', 'Cartas y juegos de tablero', None),
    'moba': ('MOBA', 'MOBA', None),
}
MODOS = {
    'singleplayer': ('UnJugador', 'Un jugador'),
    'multiplayer': ('Multijugador', 'Multijugador'),
    'cooperative': ('Cooperativo', 'Cooperativo'),
    'splitscreen': ('PantallaDividida', 'Pantalla dividida'),
    'massivelymultiplayeronline': ('MMO', 'Multijugador masivo en línea'),
    'battleroyale': ('BattleRoyale', 'Battle royale'),
}
GRUPOS = ['shooter', 'roleplayingrpg', 'platform', 'strategy', 'simulator',
          'racing', 'sport', 'fighting', 'puzzle', 'adventure']
IMPORTADAS = [N.nombre, N.descripcion, N.fechaLanzamiento, N.fechaPrimerLanzamiento, N.idIGDB, N.idSteam,
              N.portada, N.imagenFondo, N.idiomaDescripcion, N.perteneceAGenero,
              N.disponibleEn, N.tieneModo, N.desarrolladoPor, N.publicadoPor]


def individuo(graph, identifier, cls, name):
    uri = N[identifier]
    graph.add((uri, RDF.type, cls))
    graph.add((uri, RDF.type, OWL.NamedIndividual))
    if not any(graph.objects(uri, N.identificador)):
        graph.add((uri, N.identificador, Literal(identifier, datatype=XSD.string)))
    if not any(graph.objects(uri, N.nombre)):
        graph.add((uri, N.nombre, Literal(name, datatype=XSD.string)))
        graph.add((uri, RDFS.label, Literal(name)))
    return uri


def imagen(data, size):
    identifier = (data or {}).get('image_id', '')
    if not isinstance(identifier, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', identifier):
        return None
    return f'https://images.igdb.com/igdb/image/upload/t_{size}/{identifier}.jpg'


def indexar(graph, prop):
    result = defaultdict(set)
    for game in graph.subjects(RDF.type, N.Videojuego):
        for value in graph.objects(game, prop):
            result[str(value)].add(game)
    return result


def pares_steam(rows):
    by_game, by_steam = defaultdict(set), defaultdict(set)
    for row in rows:
        if str(row.get('uid', '')).isdigit() and isinstance(row.get('game'), int):
            by_game[row['game']].add(str(row['uid']))
            by_steam[str(row['uid'])].add(row['game'])
    return by_game, by_steam


def aplicar(graph, links, protected, game, data, steam_id, fecha):
    source = f"https://www.igdb.com/games/{data.get('slug', '')}" if data.get('slug') else data.get('url')
    if not source or not source.startswith('https://www.igdb.com/games/'):
        source = f"https://www.igdb.com/games/{int(data['id'])}"
    source = URIRef(source)
    # Sustituir sólo la información importada; conservar cada afirmación curada.
    for prop in IMPORTADAS:
        for value in list(graph.objects(game, prop)):
            if (game, prop, value) not in protected:
                graph.remove((game, prop, value))
    for statement in list(graph.subjects(RDF.subject, game)):
        if graph.value(statement, DCTERMS.source) == source:
            graph.remove((statement, None, None))

    def add(prop, value, datatype=None):
        term = Literal(value, datatype=datatype) if datatype else value
        if prop in (N.nombre, N.descripcion, N.fechaLanzamiento, N.idSteam) and any(protected.objects(game, prop)):
            return
        triple_con_fuente(graph, game, prop, term, source, fecha)

    add(N.nombre, data['name'], XSD.string)
    add(N.idIGDB, int(data['id']), XSD.integer)
    if steam_id:
        add(N.idSteam, steam_id, XSD.string)
    if data.get('summary'):
        add(N.descripcion, data['summary'], XSD.string)
        if not any(protected.objects(game, N.descripcion)):
            add(N.idiomaDescripcion, 'en', XSD.string)
    if data.get('first_release_date') is not None:
        released = datetime.fromtimestamp(data['first_release_date'], timezone.utc).date().isoformat()
        add(N.fechaPrimerLanzamiento, released, XSD.date)
    cover = imagen(data.get('cover'), 'cover_big_2x')
    screenshots = data.get('screenshots') or []
    background = imagen(screenshots[0], 'screenshot_huge') if screenshots else None
    if cover:
        add(N.portada, cover, XSD.anyURI)
    if background:
        add(N.imagenFondo, background, XSD.anyURI)
    omitted = []
    for item in data.get('genres', []):
        mapped = GENEROS.get(nombre_normalizado(item['name']))
        if not mapped:
            omitted.append({'campo': 'genres', 'valor': item['name']})
            continue
        identifier, name, parent = mapped
        uri = individuo(graph, identifier, N.Genero, name)
        if parent:
            parent_uri = individuo(graph, parent, N.Genero, parent)
            graph.add((uri, N.subgeneroDe, parent_uri))
        add(N.perteneceAGenero, uri)
    for item in data.get('platforms', []):
        mapped = PLATAFORMAS.get(nombre_normalizado(item['name']))
        identifier, name, family = mapped or (f"PlataformaIGDB{int(item['id'])}", item['name'],
            (item.get('platform_family') or {}).get('name', item['name']))
        uri = individuo(graph, identifier, N.Plataforma, name)
        graph.add((uri, N.familia, Literal(family, datatype=XSD.string)))
        add(N.disponibleEn, uri)
    for item in data.get('game_modes', []):
        mapped = MODOS.get(nombre_normalizado(item['name']))
        if not mapped:
            omitted.append({'campo': 'game_modes', 'valor': item['name']})
            continue
        add(N.tieneModo, individuo(graph, mapped[0], N.ModoDeJuego, mapped[1]))
    for involvement in data.get('involved_companies', []):
        company = involvement.get('company', {})
        if not company.get('id') or not company.get('name'):
            continue
        for key, cls, prop in [('developer', N.Desarrollador, N.desarrolladoPor),
                               ('publisher', N.Distribuidor, N.publicadoPor)]:
            if not involvement.get(key):
                continue
            # Una empresa nueva se identifica por ID, nunca por parecido de nombre.
            # En las cinco fichas curadas se conserva la relación ya revisada.
            if any(protected.objects(game, prop)):
                continue
            uri = individuo(graph, f"EmpresaIGDB{int(company['id'])}", cls, company['name'])
            add(prop, uri)
    graph.add((game, DCTERMS.source, source))
    enlazar(links, game, str(source), 'Ficha identificada por ID de IGDB; enlace documental, sin owl:sameAs.', fecha)
    return omitted


def ampliar(base, protected, http, out_dir, *, total=200, fecha_corte=None, progreso=print):
    graph = Graph()
    graph += base
    extension = Graph().parse(ROOT / 'ontologia/catalogo_extension.ttl', format='turtle')
    graph += extension
    graph.bind('nexo', N)
    graph.bind('dcterms', DCTERMS)
    links = Graph()
    client = IGDB(http)
    out_dir = Path(out_dir)
    manifest_path = out_dir / 'seleccion_catalogo.json'
    if fecha_corte is None and http.sin_red and manifest_path.exists():
        fecha_corte = json.loads(manifest_path.read_text(encoding='utf-8'))['fecha_corte']
    fecha_corte = fecha_corte or date.today().isoformat()
    cutoff = int(datetime.combine(date.fromisoformat(fecha_corte), time.max, timezone.utc).timestamp())
    fecha = datetime.now(timezone.utc).isoformat()
    by_steam, by_igdb = indexar(base, N.idSteam), indexar(base, N.idIGDB)
    ambiguities = []
    resolved = client.enlaces_steam(steam_ids=list(by_steam))
    _, reverse = pares_steam(resolved)
    for steam_id, ids in reverse.items():
        if len(ids) == 1 and len(by_steam[steam_id]) == 1:
            by_igdb[str(next(iter(ids)))].update(by_steam[steam_id])
        else:
            ambiguities.append({'steam_id': steam_id, 'motivo': 'Correspondencia no única; no fusionada.'})
    selected = {}
    existing_ids = [int(identifier) for identifier, uris in by_igdb.items() if len(uris) == 1]
    for data in client.fichas(existing_ids):
        selected[data['id']] = data
    original = set(base.subjects(RDF.type, N.Videojuego))
    types = client.consulta('game_types', 'fields type; limit 50;')
    main_types = [row['id'] for row in types if nombre_normalizado(row.get('type', '')) == 'maingame']
    if len(main_types) != 1:
        raise ErrorFuente('igdb: no se identificó el tipo Main Game de forma única.')
    types_id = main_types[0]
    genres = client.consulta('genres', 'fields name; sort id asc; limit 100;')
    genre_ids = {nombre_normalizado(row['name']): row['id'] for row in genres}
    existing_count = len(original)

    def size():
        new = sum(not by_igdb.get(str(identifier)) for identifier in selected)
        return existing_count + new

    # Reservar una cuota a géneros distintos antes de completar por popularidad.
    quota = max(1, (total - existing_count) // (len(GRUPOS) + 1))
    for group in GRUPOS:
        if size() >= total:
            break
        if group not in genre_ids:
            continue
        added = 0
        for offset in range(0, 150, 50):
            page = client.descubrir(types_id, cutoff, genero=genre_ids[group], offset=offset)
            for data in page:
                if data['id'] not in selected:
                    selected[data['id']] = data
                    added += 1
                if added >= quota or size() >= total:
                    break
            if added >= quota or size() >= total or len(page) < 50:
                break
        progreso(f"Selección {group}: {size()} juegos acumulados.")
    for offset in range(0, 2000, 50):
        if size() >= total:
            break
        page = client.descubrir(types_id, cutoff, offset=offset)
        for data in page:
            selected.setdefault(data['id'], data)
            if size() >= total:
                break
        if len(page) < 50:
            break
    if not selected:
        raise ErrorFuente('igdb: no se recuperaron juegos; se conserva la salida anterior.')
    steam_rows = client.enlaces_steam(game_ids=list(selected))
    steam_for_game, _ = pares_steam(steam_rows)
    # Verificar también la dirección inversa: otra edición fuera de la selección
    # podría compartir un App ID. Una consulta sólo por game_ids no lo detectaría.
    candidate_appids = {appid for appids in steam_for_game.values() for appid in appids}
    _, games_for_steam = pares_steam(client.enlaces_steam(steam_ids=list(candidate_appids)))
    records, imported = [], set()
    for identifier, data in sorted(selected.items()):
        candidates = by_igdb.get(str(identifier), set())
        appids = steam_for_game.get(identifier, set())
        steam_id = next(iter(appids)) if len(appids) == 1 else None
        if steam_id and games_for_steam[steam_id] != {identifier}:
            ambiguities.append({'idIGDB': identifier, 'motivo': 'Steam App ID asociado a varias ediciones; omitido.'})
            steam_id = None
        if not candidates and steam_id:
            candidates = by_steam.get(steam_id, set())
        if len(candidates) > 1:
            ambiguities.append({'idIGDB': identifier, 'motivo': 'Varios recursos locales; registro omitido.'})
            continue
        if candidates:
            game = next(iter(candidates))
        else:
            game = individuo(graph, f'JuegoIGDB{identifier}', N.Videojuego, data['name'])
        if game in imported:
            ambiguities.append({'idIGDB': identifier, 'motivo': 'Recurso local ya actualizado; requiere revisión.'})
            continue
        omitted = aplicar(graph, links, protected, game, data, steam_id, fecha)
        imported.add(game)
        records.append({'id': str(graph.value(game, N.identificador)), 'idIGDB': identifier,
            'nombre': str(graph.value(game, N.nombre)), 'idSteam': steam_id,
            'valores_sin_mapeo': omitted})
    graph += links
    validar_grafo(graph, protected)
    # Preservar también todas las afirmaciones curadas aunque se use otra entrada.
    if not all(triple in graph for triple in protected):
        raise ValueError('Se modificó información del catálogo curado.')
    for game in graph.subjects(RDF.type, N.Videojuego):
        for prop in (N.identificador, N.nombre, N.idIGDB, N.idSteam, N.portada,
                     N.imagenFondo, N.fechaPrimerLanzamiento, N.fechaLanzamiento):
            if len(set(graph.objects(game, prop))) > 1:
                raise ValueError('Un videojuego tiene identificadores o atributos escalares ambiguos.')
    for prop in (N.idIGDB, N.idSteam, N.identificador):
        if any(len(uris) > 1 for uris in indexar(graph, prop).values()):
            raise ValueError('Identificador repetido entre videojuegos; no se reemplaza el catálogo anterior.')
    for prop in (N.idIGDB, N.portada, N.imagenFondo, N.idiomaDescripcion, N.fechaPrimerLanzamiento):
        datatype = extension.value(prop, RDFS.range)
        if any(not isinstance(value, Literal) or value.datatype != datatype or value.ill_typed
               for value in graph.objects(None, prop)):
            raise ValueError('Atributo importado incompatible con el esquema RDF.')
    count = len(set(graph.subjects(RDF.type, N.Videojuego)))
    coverage = {}
    for prop, label in [(N.perteneceAGenero, 'generos'), (N.disponibleEn, 'plataformas'), (N.tieneModo, 'modos')]:
        counter = Counter(str(graph.value(value, N.nombre)) for game in graph.subjects(RDF.type, N.Videojuego)
                          for value in graph.objects(game, prop))
        coverage[label] = dict(counter.most_common())
    report = {'estado': 'CORRECTO' if count >= total and not ambiguities else 'PARCIAL',
        'generado_utc': fecha, 'fecha_corte': fecha_corte, 'objetivo': total,
        'juegos_antes': existing_count, 'juegos_total': count, 'juegos_nuevos': count - existing_count,
        'juegos_actualizados': len(imported), 'triples': len(graph), 'cobertura': coverage,
        'con_portada': len(set(graph.subjects(N.portada, None))),
        'sin_steam': sum(not any(graph.objects(game, N.idSteam)) for game in graph.subjects(RDF.type, N.Videojuego)),
        'sin_genero': sum(not any(graph.objects(game, N.perteneceAGenero)) for game in graph.subjects(RDF.type, N.Videojuego)),
        'sin_modo': sum(not any(graph.objects(game, N.tieneModo)) for game in graph.subjects(RDF.type, N.Videojuego)),
        'incidencias': ambiguities, 'juegos': records,
        'identidad': 'IDs de IGDB y correspondencias Steam explícitas. No se fusiona por nombre ni se genera owl:sameAs.',
        'descripcion': 'Se conserva el texto original de IGDB en inglés y las descripciones curadas existentes.'}
    out_dir.mkdir(parents=True, exist_ok=True)
    # Escribir al final: un fallo de red o normalización conserva el catálogo anterior.
    temp = out_dir / 'catalogo_integrado.ttl.tmp'
    graph.serialize(temp, format='turtle')
    temp.replace(out_dir / 'catalogo_integrado.ttl')
    links.serialize(out_dir / 'enlaces_catalogo.ttl', format='turtle')
    (out_dir / 'reporte_catalogo.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    manifest = {'fecha_corte': fecha_corte, 'total': total, 'ids_igdb': sorted(selected)}
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--entrada', type=Path)
    parser.add_argument('--salida', type=Path, default=ROOT / 'resultados/catalogo')
    parser.add_argument('--cache', type=Path, default=ROOT / '.cache/apis')
    parser.add_argument('--total', type=int, default=200, help='Objetivo total, incluyendo juegos existentes (5–1000).')
    parser.add_argument('--fecha-corte', help='Fecha ISO de juegos publicados; se conserva para reproducción sin red.')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--sin-red', action='store_true')
    modes.add_argument('--refrescar', action='store_true')
    args = parser.parse_args(argv)
    try:
        if not 5 <= args.total <= 1000:
            raise ValueError('--total debe estar entre 5 y 1000.')
        config = Configuracion.cargar()
        if not args.sin_red and (not config.igdb_client_id.strip() or not config.igdb_client_secret.strip()):
            raise ValueError('Faltan IGDB_CLIENT_ID o IGDB_CLIENT_SECRET.')
        entrada = args.entrada or ROOT / 'resultados/apis/catalogo_integrado.ttl'
        if args.entrada is None and not entrada.exists():
            entrada = ROOT / 'datos/nexoplay.ttl'
        base = Graph().parse(entrada, format='turtle')
        protected = Graph().parse(ROOT / 'datos/nexoplay.ttl', format='turtle')
        base += protected
        http = HTTP(config, args.cache, sin_red=args.sin_red, refrescar=args.refrescar)
        report = ampliar(base, protected, http, args.salida, total=args.total, fecha_corte=args.fecha_corte)
        print(f"ESTADO: {report['estado']}; total: {report['juegos_total']}; nuevos: {report['juegos_nuevos']}; "
              f"portadas: {report['con_portada']}; incidencias: {len(report['incidencias'])}")
        print('Salida: ' + str(args.salida.resolve()))
        return 0 if report['estado'] == 'CORRECTO' else 1
    except ErrorFuente as exc:
        print('ERROR: ' + str(exc), file=sys.stderr)
        return 2
    except (ValueError, OSError, KeyError, TypeError, OverflowError):
        print('ERROR: revisar configuración, respuesta de IGDB y RDF. Se conserva el catálogo anterior.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
