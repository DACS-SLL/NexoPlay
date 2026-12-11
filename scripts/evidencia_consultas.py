"""Ejecuta las consultas SPARQL del informe final contra Fuseki y guarda la evidencia.

Uso (con Fuseki cargado con resultados/catalogo/catalogo_integrado.ttl):
    python scripts/evidencia_consultas.py [--endpoint http://127.0.0.1:3030/nexoplay/query]

Genera resultados/evidencia_consultas.json y resultados/evidencia_consultas.md.
Solo usa la biblioteca estándar.
"""
from __future__ import annotations

import argparse
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONSULTAS = ROOT / "consultas"
PREFIJOS = (CONSULTAS / "prefijos.rq").read_text(encoding="utf-8")


def plantilla(nombre: str, filtros: str = "", **valores: object) -> str:
    texto = (CONSULTAS / f"{nombre}.rq").read_text(encoding="utf-8")
    texto = texto.replace("# FILTROS", filtros)
    for clave, valor in valores.items():
        texto = texto.replace("${" + clave + "}", str(valor))
    return PREFIJOS + texto


FILTRO_COOP_PC = (
    '?juego nexo:disponibleEn ?plataforma . ?plataforma nexo:identificador "PCWindows" .\n'
    '?juego nexo:tieneModo ?modo . ?modo nexo:identificador "Cooperativo" .'
)

CASOS = [
    {
        "id": "C1",
        "titulo": "Búsqueda con filtros: cooperativos para PC con Windows",
        "archivo": "consultas/busqueda.rq",
        "formas": "SELECT, OPTIONAL, BIND/COALESCE, ORDER BY, LIMIT",
        "proposito": "Recuperar los juegos que cumplen los filtros elegidos en el catálogo; la fecha usa la curada y, si falta, la de IGDB.",
        "consulta": plantilla("busqueda", FILTRO_COOP_PC, limite=8, offset=0),
    },
    {
        "id": "C2",
        "titulo": "Conteo de resultados para los mismos filtros",
        "archivo": "consultas/conteo.rq",
        "formas": "SELECT con COUNT (agregación)",
        "proposito": "Mostrar el total de títulos que cumplen los filtros y paginar el listado.",
        "consulta": plantilla("conteo", FILTRO_COOP_PC),
    },
    {
        "id": "C3",
        "titulo": "Ficha de un videojuego (Hollow Knight)",
        "archivo": "consultas/ficha.rq",
        "formas": "SELECT, VALUES, UNION, OPTIONAL",
        "proposito": "Reunir en una sola consulta los atributos del juego, sus relaciones con géneros, plataformas, modos y empresas, y sus enlaces externos.",
        "consulta": plantilla("ficha", id='"HollowKnight"'),
    },
    {
        "id": "C4",
        "titulo": "Juegos relacionados por géneros compartidos (incluye jerarquía)",
        "archivo": "consultas/relacionados.rq",
        "formas": "SELECT, rutas de propiedad (subgeneroDe*), FILTER",
        "proposito": "Explicar recomendaciones: dos juegos se conectan si comparten un género o un género padre en la jerarquía subgeneroDe.",
        "consulta": plantilla("relacionados", id='"HollowKnight"'),
    },
    {
        "id": "C5",
        "titulo": "Comprobación de disponibilidad del catálogo",
        "archivo": "consultas/salud.rq",
        "formas": "ASK",
        "proposito": "Verificar que Fuseki responde y contiene videojuegos antes de atender la aplicación (GET /api/salud).",
        "consulta": plantilla("salud"),
    },
    {
        "id": "C6",
        "titulo": "Géneros más representados (con jerarquía)",
        "archivo": "consultas/analisis_generos.rq",
        "formas": "SELECT, GROUP BY, COUNT, HAVING",
        "proposito": "Analizar la cobertura del catálogo por género, contando cada juego también en sus géneros padre.",
        "consulta": plantilla("analisis_generos"),
    },
    {
        "id": "C7",
        "titulo": "Grafo de afinidad: juegos de plataformas para PC con el mismo modo que Hollow Knight",
        "archivo": "consultas/analisis_afinidad.rq",
        "formas": "CONSTRUCT",
        "proposito": "Generar un grafo RDF nuevo con la relación derivada compartePerfilCon, útil para exportar recomendaciones.",
        "consulta": plantilla("analisis_afinidad"),
    },
]


def ejecutar(endpoint: str, consulta: str) -> tuple[object, float]:
    es_construct = consulta.lstrip().upper().find("CONSTRUCT") != -1 and "CONSTRUCT {" in consulta
    aceptar = "text/turtle" if es_construct else "application/sparql-results+json"
    datos = urllib.parse.urlencode({"query": consulta}).encode()
    peticion = urllib.request.Request(endpoint, data=datos, headers={"Accept": aceptar})
    inicio = time.perf_counter()
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        cuerpo = respuesta.read().decode("utf-8")
    ms = (time.perf_counter() - inicio) * 1000
    if es_construct:
        return cuerpo, ms
    return json.loads(cuerpo), ms


def ejecutar_ntriples(endpoint: str, consulta: str) -> str:
    datos = urllib.parse.urlencode({"query": consulta}).encode()
    peticion = urllib.request.Request(endpoint, data=datos, headers={"Accept": "application/n-triples"})
    with urllib.request.urlopen(peticion, timeout=30) as respuesta:
        return respuesta.read().decode("utf-8")


def filas(resultado: dict) -> list[dict[str, str]]:
    return [{k: v["value"] for k, v in fila.items()} for fila in resultado["results"]["bindings"]]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--endpoint", default="http://127.0.0.1:3030/nexoplay/query")
    args = parser.parse_args()

    salida = {"endpoint": args.endpoint, "fecha_utc": datetime.now(timezone.utc).isoformat(), "consultas": []}
    md = [
        "# Evidencia de ejecución de las consultas SPARQL",
        "",
        f"Endpoint: `{args.endpoint}` (Apache Jena Fuseki con `resultados/catalogo/catalogo_integrado.ttl`).",
        f"Fecha (UTC): {salida['fecha_utc']}. Generado por `scripts/evidencia_consultas.py`.",
        "",
    ]
    for caso in CASOS:
        resultado, ms = ejecutar(args.endpoint, caso["consulta"])
        registro = {k: caso[k] for k in ("id", "titulo", "archivo", "formas", "proposito")}
        registro["ms"] = round(ms, 1)
        md += [f"## {caso['id']}. {caso['titulo']}", "", f"Archivo: `{caso['archivo']}` · Formas: {caso['formas']} · Tiempo: {ms:.0f} ms", ""]
        if isinstance(resultado, str):
            ntriples = ejecutar_ntriples(args.endpoint, caso["consulta"])
            triples = [l for l in ntriples.splitlines() if l.strip()]
            registro["triples"] = len(triples)
            registro["turtle"] = resultado
            md += [f"Triples construidos: **{len(triples)}**", "", "```turtle", resultado.strip(), "```", ""]
        elif "boolean" in resultado:
            registro["boolean"] = resultado["boolean"]
            md += [f"Resultado: **{str(resultado['boolean']).lower()}**", ""]
        else:
            datos = filas(resultado)
            registro["total_filas"] = len(datos)
            registro["filas"] = datos
            md += [f"Filas: **{len(datos)}**", ""]
            if datos:
                columnas = list(resultado["head"]["vars"])
                columnas = [c for c in columnas if c != "portada" and any(c in f for f in datos)]
                md += ["| " + " | ".join(columnas) + " |", "|" + "---|" * len(columnas)]
                for fila in datos[:15]:
                    md.append("| " + " | ".join(fila.get(c, "").replace("|", "\\|")[:70] for c in columnas) + " |")
                if len(datos) > 15:
                    md.append(f"| … {len(datos) - 15} filas más | " + " | " * (len(columnas) - 1))
                md.append("")
        salida["consultas"].append(registro)
        print(f"{caso['id']}: ok ({ms:.0f} ms)")

    (ROOT / "resultados/evidencia_consultas.json").write_text(json.dumps(salida, ensure_ascii=False, indent=2), encoding="utf-8")
    (ROOT / "resultados/evidencia_consultas.md").write_text("\n".join(md), encoding="utf-8")


if __name__ == "__main__":
    main()
