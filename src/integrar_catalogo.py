"""Enriquece el catálogo RDF a partir de identificadores Steam ya curados.

python src/integrar_catalogo.py --refrescar
python src/integrar_catalogo.py --sin-red
"""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import json
import sys

from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef, XSD
from rdflib.namespace import DCTERMS

from clientes_apis import ErrorFuente, HTTP, IGDB, RAWG, Steam, Wikidata, nombre_normalizado
from configuracion import Configuracion, ROOT

N = Namespace("https://example.org/nexoplay#")

# Correspondencias de valores para la normalización, no equivalencias OWL de esquemas.
GENEROS = {"platform": N.Plataformas, "platformer": N.Plataformas,
           "adventure": N.Aventura, "action": N.Accion,
           "roleplayingrpg": N.Rol, "rpg": N.Rol, "puzzle": N.Rompecabezas}
MODOS = {"singleplayer": N.UnJugador, "multiplayer": N.Multijugador, "cooperative": N.Cooperativo}
PLATAFORMAS = {
    "pc(microsoft windows)": ("PCWindows", "PC con Windows", "PC"),
    "linux": ("PCLinux", "PC con Linux", "PC"),
    "mac": ("Mac", "Mac", "Mac"),
    "nintendo switch": ("NintendoSwitch", "Nintendo Switch", "Nintendo"),
    "playstation 4": ("PlayStation4", "PlayStation 4", "PlayStation"),
    "playstation 5": ("PlayStation5", "PlayStation 5", "PlayStation"),
    "xbox one": ("XboxOne", "Xbox One", "Xbox"),
    "xbox series x|s": ("XboxSeries", "Xbox Series X|S", "Xbox"),
}
PLATAFORMAS = {nombre_normalizado(key): value for key, value in PLATAFORMAS.items()}


def triple_con_fuente(graph, subject, predicate, obj, source, fecha):
    """La procedencia se asocia al triple, también cuando el valor ya existía."""
    from hashlib import sha256
    graph.add((subject, predicate, obj))
    # URI estable: repetir una importación no multiplica las afirmaciones iguales.
    digest = sha256((subject.n3() + predicate.n3() + obj.n3() + str(source)).encode()).hexdigest()
    statement = URIRef(str(N) + "afirmacion-" + digest)
    for pred, value in ((RDF.type, RDF.Statement), (RDF.subject, subject),
                        (RDF.predicate, predicate), (RDF.object, obj),
                        (DCTERMS.source, source), (DCTERMS.modified, Literal(fecha, datatype=XSD.dateTime))):
        graph.add((statement, pred, value))


def enlazar(links, game, url, motivo, fecha):
    # Una página de ficha describe el juego: no es idéntica al videojuego.
    triple_con_fuente(links, game, RDFS.seeAlso, URIRef(url), URIRef(url), fecha)
    links.add((game, RDFS.comment, Literal(motivo, lang="es")))


def aplicar_igdb(graph, links, game, data, fecha):
    source = URIRef(data.get("url") or f"https://www.igdb.com/games/{data['id']}")
    enlazar(links, game, source, "Ficha IGDB localizada mediante el Steam App ID; enlace documental, sin owl:sameAs.", fecha)
    omitidos = []
    for field, mapping, prop in (("genres", GENEROS, N.perteneceAGenero), ("game_modes", MODOS, N.tieneModo)):
        for item in data.get(field, []):
            uri = mapping.get(nombre_normalizado(item["name"]))
            if uri is None:
                omitidos.append({"campo": field, "valor": item["name"]})
                continue
            triple_con_fuente(graph, game, prop, uri, source, fecha)
    for item in data.get("platforms", []):
        mapped = PLATAFORMAS.get(nombre_normalizado(item["name"]))
        if mapped is None:
            omitidos.append({"campo": "platforms", "valor": item["name"]})
            continue
        identifier, name, family = mapped
        uri = N[identifier]
        graph.add((uri, RDF.type, N.Plataforma))
        graph.add((uri, RDF.type, OWL.NamedIndividual))
        if not any(graph.objects(uri, N.nombre)):
            graph.add((uri, N.nombre, Literal(name, datatype=XSD.string)))
            graph.add((uri, N.identificador, Literal(identifier, datatype=XSD.string)))
        graph.add((uri, N.familia, Literal(family, datatype=XSD.string)))
        triple_con_fuente(graph, game, N.disponibleEn, uri, source, fecha)
    for involvement in data.get("involved_companies", []):
        company = involvement.get("company", {})
        if not company.get("id") or not company.get("name"):
            continue
        # Reutilizar empresas curadas sólo si el nombre normalizado es único.
        candidates = {s for s, name in graph.subject_objects(N.nombre)
                      if nomeq(str(name), company["name"]) and
                      ((s, RDF.type, N.Desarrollador) in graph or (s, RDF.type, N.Distribuidor) in graph)}
        if len(candidates) > 1:
            omitidos.append({"campo": "company", "valor": company["name"]})
            continue
        uri = next(iter(candidates)) if candidates else N[f"EmpresaIGDB{int(company['id'])}"]
        for key, cls, prop in (("developer", N.Desarrollador, N.desarrolladoPor),
                               ("publisher", N.Distribuidor, N.publicadoPor)):
            if involvement.get(key):
                graph.add((uri, RDF.type, cls))
                graph.add((uri, RDF.type, OWL.NamedIndividual))
                if not any(graph.objects(uri, N.nombre)):
                    graph.add((uri, N.nombre, Literal(company["name"], datatype=XSD.string)))
                    graph.add((uri, N.identificador, Literal(uri.split("#")[-1], datatype=XSD.string)))
                triple_con_fuente(graph, game, prop, uri, source, fecha)
    return omitidos


def nomeq(left, right):
    return nombre_normalizado(left) == nombre_normalizado(right)


def aplicar_rawg(graph, links, game, data, fecha):
    source = URIRef("https://rawg.io/games/" + data["slug"])
    triple_con_fuente(graph, game, N.idRAWG, Literal(int(data["id"]), datatype=XSD.integer), source, fecha)
    enlazar(links, game, source, "Ficha RAWG cuyo enlace a Steam coincide exactamente con el App ID local.", fecha)
    # No importar todas las etiquetas: Indie o una tienda no se asumen géneros del modelo.
    for item in data.get("genres", []):
        uri = GENEROS.get(nombre_normalizado(item["name"]))
        if uri:
            triple_con_fuente(graph, game, N.perteneceAGenero, uri, source, fecha)


CONSULTA = '''PREFIX nexo: <https://example.org/nexoplay#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT DISTINCT ?nombre ?steam ?rawg WHERE {
  ?juego a nexo:Videojuego; nexo:nombre ?nombre; nexo:idSteam ?steam.
  OPTIONAL { ?juego nexo:idRAWG ?rawg }
} ORDER BY ?nombre'''


def validar_grafo(graph, base):
    """Garantías específicas de la importación: preservación, tipos y SPARQL."""
    if not all(triple in graph for triple in base):
        raise ValueError("La importación eliminó información curada.")
    for prop in base.subjects(RDF.type, OWL.ObjectProperty):
        domain, range_ = base.value(prop, RDFS.domain), base.value(prop, RDFS.range)
        for subject, obj in graph.subject_objects(prop):
            if (subject, RDF.type, domain) not in graph or (obj, RDF.type, range_) not in graph:
                raise ValueError("Relación importada sin dominio o rango esperado.")
    for prop in base.subjects(RDF.type, OWL.DatatypeProperty):
        range_ = base.value(prop, RDFS.range)
        for obj in graph.objects(None, prop):
            # Protégé también puede serializar xsd:string como literal simple RDF 1.1.
            if not isinstance(obj, Literal) or obj.ill_typed or not (
                    obj.datatype == range_ or (range_ == XSD.string and not obj.datatype and not obj.language)):
                raise ValueError("Literal importado incompatible con la ontología.")
    return [{str(key): str(value) if value is not None else None
             for key, value in zip(result.vars, row)}
            for result in [graph.query(CONSULTA)] for row in result]


def integrar(base, http, out_dir, *, limite=None):
    fecha = datetime.now(timezone.utc).isoformat()
    graph = Graph()
    graph += base
    for prefix, ns in base.namespaces():
        graph.bind(prefix, ns)
    links = Graph()
    links.bind("nexo", N)
    links.bind("dcterms", DCTERMS)
    games = sorted(base.subjects(RDF.type, N.Videojuego), key=str)
    if limite:
        games = games[:limite]
    records = []
    steam, igdb, rawg = Steam(http), IGDB(http), RAWG(http)
    steam_error = None
    try:
        steam.verificar()
    except ErrorFuente as exc:
        steam_error = str(exc)
    for game in games:
        identifier = str(base.value(game, N.idSteam) or "")
        name = str(base.value(game, N.nombre) or "")
        if not identifier.isdigit() or not name:
            raise ValueError("Cada juego de entrada debe tener nombre y un Steam App ID numérico.")
        record = {"recurso": str(game), "nombre": name, "steam_id": identifier, "fuentes": {}}
        for fuente in ("steam", "igdb", "rawg"):
            if fuente == "rawg" and not http.config.rawg_enabled:
                record["fuentes"][fuente] = {"estado": "desactivado"}
                continue
            try:
                if fuente == "steam":
                    if steam_error:
                        raise ErrorFuente(steam_error)
                    data = steam.juego(identifier)
                    if not nomeq(name, data["name"]):
                        raise ErrorFuente("steam: nombre discordante con el App ID local; requiere revisión.")
                    source = f"https://store.steampowered.com/app/{identifier}/"
                    enlazar(links, game, source, "Ficha Steam verificada por App ID, tipo game y nombre concordante.", fecha)
                    # La fecha Store es regional: no sustituir la fecha curada ni convertir un texto ambiguo.
                    info = {"estado": "correcto", "url": source,
                            "fecha_store_observada": data.get("release_date", {}).get("date"),
                            "region_store": "US", "idioma_store": "english"}
                elif fuente == "igdb":
                    data = igdb.juego(identifier)
                    if not nomeq(name, data["name"]):
                        raise ErrorFuente("igdb: nombre discordante con el App ID; requiere revisión.")
                    omitidos = aplicar_igdb(graph, links, game, data, fecha)
                    info = {"estado": "correcto", "id": data["id"], "url": data.get("url"),
                            "valores_sin_mapeo": omitidos}
                else:
                    data = rawg.juego(identifier, name)
                    if not nomeq(name, data["name"]):
                        raise ErrorFuente("rawg: nombre discordante con el App ID; requiere revisión.")
                    aplicar_rawg(graph, links, game, data, fecha)
                    info = {"estado": "correcto", "id": data["id"],
                            "url": "https://rawg.io/games/" + data["slug"]}
                record["fuentes"][fuente] = info
            except ErrorFuente as exc:
                record["fuentes"][fuente] = {"estado": "pendiente", "motivo": str(exc)}
        records.append(record)
    if http.config.wikidata_enabled:
        try:
            matches = Wikidata(http).juegos([row["steam_id"] for row in records])
            for row in records:
                candidates = matches.get(row["steam_id"], [])
                if len(candidates) == 1:
                    data = candidates[0]
                    enlazar(links, URIRef(row["recurso"]), data["uri"],
                        "Candidato Wikidata localizado por P1733; revisar entidad y edición antes de owl:sameAs.", fecha)
                    row["fuentes"]["wikidata"] = {"estado": "candidato", **data}
                else:
                    row["fuentes"]["wikidata"] = {"estado": "pendiente",
                        "motivo": "Sin candidato único por P1733; no se genera identidad.", "candidatos": candidates}
        except ErrorFuente as exc:
            for row in records:
                row["fuentes"]["wikidata"] = {"estado": "pendiente", "motivo": str(exc)}
    else:
        for row in records:
            row["fuentes"]["wikidata"] = {"estado": "desactivado"}
    graph += links
    consultas = validar_grafo(graph, base)
    pendientes = sum(info["estado"] == "pendiente" for row in records for info in row["fuentes"].values())
    report = {"estado": "PARCIAL" if pendientes else "CORRECTO", "generado_utc": fecha,
              "modo": "cache_sin_red" if http.sin_red else "red_y_cache",
              "nota_cache": "Las respuestas conservan su fecha de consulta en .cache/apis; usar --refrescar para actualizarlas.",
              "juegos_procesados": len(records), "triples_base": len(base), "triples_integrados": len(graph),
              "fuentes_pendientes": pendientes, "juegos": records, "consulta_sparql": consultas,
              "identidad": "Sólo rdfs:seeAlso. No se declaran equivalencias ni owl:sameAs automáticamente."}
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    graph.serialize(out_dir / "catalogo_integrado.ttl", format="turtle")
    links.serialize(out_dir / "enlaces_externos.ttl", format="turtle")
    (out_dir / "reporte_importacion.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entrada", type=Path, default=ROOT / "datos/nexoplay.ttl")
    parser.add_argument("--salida", type=Path, default=ROOT / "resultados/apis")
    parser.add_argument("--cache", type=Path, default=ROOT / ".cache/apis")
    parser.add_argument("--limite", type=int, help="Número máximo de juegos a procesar.")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--sin-red", action="store_true", help="Reutilizar exclusivamente respuestas previamente guardadas.")
    mode.add_argument("--refrescar", action="store_true", help="Actualizar respuestas aunque exista caché.")
    args = parser.parse_args(argv)
    try:
        if args.limite is not None and args.limite < 1:
            raise ValueError("--limite debe ser mayor que cero.")
        config = Configuracion.cargar()
        if not args.sin_red:
            config.validar()
        base = Graph().parse(args.entrada, format="turtle")
        http = HTTP(config, args.cache, sin_red=args.sin_red, refrescar=args.refrescar)
        report = integrar(base, http, args.salida, limite=args.limite)
        print(f"ESTADO: {report['estado']}; juegos: {report['juegos_procesados']}; "
              f"triples: {report['triples_integrados']}; pendientes: {report['fuentes_pendientes']}")
        for row in report["juegos"]:
            print(row["nombre"] + ": " + ", ".join(f"{key}={value['estado']}" for key, value in row["fuentes"].items()))
        print("Salida: " + str(args.salida.resolve()))
        return 1 if report["fuentes_pendientes"] else 0
    except (ValueError, OSError):
        print("ERROR: revisar configuración, archivo Turtle y permisos de salida. No se muestran valores sensibles.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
