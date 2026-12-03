"""Pruebas sin red: identidad, normalización, fallos y confidencialidad."""
from io import BytesIO
from pathlib import Path
import json
import os
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError

from rdflib import Graph, Literal, OWL, RDF, RDFS, XSD

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from configuracion import Configuracion, ROOT
from clientes_apis import ErrorFuente, HTTP, IGDB, RAWG, steam_id_url
from integrar_catalogo import N, aplicar_igdb, integrar, validar_grafo


class ConfigTests(unittest.TestCase):
    def test_flags_y_prioridad_del_entorno(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"STEAM_API_KEY": "proceso"}, clear=True):
            env = Path(folder) / ".env"
            env.write_text('STEAM_API_KEY="archivo"\nRAWG_ENABLED=false\nWIKIDATA_ENABLED=false\n')
            config = Configuracion.cargar(env)
            self.assertEqual(config.steam_key, "proceso")
            self.assertFalse(config.rawg_enabled)
            self.assertFalse(config.wikidata_enabled)
            self.assertNotIn("proceso", repr(config))

    def test_no_exige_rawg_desactivado_y_no_imprime_secretos(self):
        config = Configuracion(steam_key="secreto-steam", igdb_client_id="cliente",
                              igdb_client_secret="secreto-twitch")
        config.validar()
        self.assertNotIn("secreto", repr(config))
        with self.assertRaisesRegex(ValueError, "RAWG_API_KEY"):
            Configuracion(steam_key="a", igdb_client_id="b", igdb_client_secret="c",
                          rawg_enabled=True).validar()

    def test_flag_invalido(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {}, clear=True):
            env = Path(folder) / ".env"
            env.write_text("RAWG_ENABLED=quizas\n")
            with self.assertRaisesRegex(ValueError, "RAWG_ENABLED"):
                Configuracion.cargar(env)


class ClienteTests(unittest.TestCase):
    def test_no_confunde_url_tienda_con_dominio_parecido(self):
        self.assertEqual(steam_id_url("https://store.steampowered.com/app/367520/Hollow_Knight/"), "367520")
        self.assertIsNone(steam_id_url("https://store.steampowered.com.ejemplo.org/app/367520/"))
        self.assertIsNone(steam_id_url("https://store.steampowered.com/sub/367520/"))

    def test_igdb_rechaza_dos_juegos_para_el_mismo_appid(self):
        client = IGDB(Mock())
        client.consulta = Mock(side_effect=[[{"id": 1, "name": "Steam"}],
            [{"uid": "367520", "game": 100}, {"uid": "367520", "game": 200}]])
        with self.assertRaisesRegex(ErrorFuente, "única"):
            client.juego("367520")
        self.assertEqual(client.consulta.call_count, 2)

    def test_igdb_resuelve_por_id_en_lugar_de_buscar_por_nombre(self):
        client = IGDB(Mock())
        client.consulta = Mock(side_effect=[[{"id": 1}], [{"uid": "367520", "game": 7331}],
                                            [{"id": 7331, "name": "Hollow Knight"}]])
        self.assertEqual(client.juego("367520")["id"], 7331)
        self.assertIn('uid = "367520"', client.consulta.call_args_list[1].args[1])
        self.assertNotIn("search", client.consulta.call_args_list[2].args[1])

    def test_rawg_exige_appid_en_url_no_solo_nombre(self):
        client = RAWG(Mock())
        client.consulta = Mock(side_effect=[{"results": [{"id": 1, "name": "Hollow Knight"}]},
            {"results": [{"url": "https://store.steampowered.com/app/999/"}], "next": None}])
        with self.assertRaisesRegex(ErrorFuente, "coincidencia única"):
            client.juego("367520", "Hollow Knight")

    def test_rawg_sigue_paginacion_de_enlaces(self):
        client = RAWG(Mock())
        client.consulta = Mock(side_effect=[{"results": [{"id": 9767}]},
            {"results": [], "next": "siguiente"},
            {"results": [{"url": "https://store.steampowered.com/app/367520/"}], "next": None},
            {"id": 9767, "slug": "hollow-knight", "name": "Hollow Knight"}])
        self.assertEqual(client.juego("367520", "Hollow Knight")["id"], 9767)

    def test_error_http_no_expone_url_clave_ni_cuerpo(self):
        with tempfile.TemporaryDirectory() as folder:
            http = HTTP(Configuracion(), folder)
            error = HTTPError("https://ejemplo.org?key=SECRETO", 401, "SECRETO", {}, BytesIO(b"SECRETO"))
            with patch("clientes_apis.urlopen", side_effect=error):
                with self.assertRaises(ErrorFuente) as raised:
                    http.json("rawg", "juego:1", "https://ejemplo.org?key=SECRETO")
            self.assertNotIn("SECRETO", str(raised.exception))
            self.assertIn("401", str(raised.exception))
            self.assertEqual(list(Path(folder).glob("*.json")), [])

    def test_cache_y_reproduccion_sin_credenciales(self):
        with tempfile.TemporaryDirectory() as folder:
            online = HTTP(Configuracion(rawg_key="SECRETO"), folder)
            response = Mock()
            response.__enter__ = Mock(return_value=BytesIO(b'{"id": 9767, "next": "https://ejemplo.org?page=2&key=SECRETO", "nested": [{"previous": "SECRETO"}]}'))
            response.__exit__ = Mock(return_value=False)
            with patch("clientes_apis.urlopen", return_value=response):
                self.assertEqual(online.json("rawg", "juego:1", "https://ejemplo.org?key=SECRETO")["id"], 9767)
            self.assertNotIn("SECRETO", next(Path(folder).glob("*.json")).read_text())
            with patch("clientes_apis.urlopen", side_effect=AssertionError("No debe conectarse")):
                offline = HTTP(Configuracion(), folder, sin_red=True)
                self.assertEqual(offline.json("rawg", "juego:1", "https://ejemplo.org")["id"], 9767)
                with self.assertRaisesRegex(ErrorFuente, "falta respuesta"):
                    offline.json("rawg", "otro", "https://ejemplo.org")

    def test_reintenta_429(self):
        with tempfile.TemporaryDirectory() as folder:
            response = Mock()
            response.__enter__ = Mock(return_value=BytesIO(b'{"ok": true}'))
            response.__exit__ = Mock(return_value=False)
            error = HTTPError("https://ejemplo.org", 429, "limited", {}, None)
            with patch("clientes_apis.urlopen", side_effect=[error, response]) as send, patch("clientes_apis.time.sleep"):
                self.assertTrue(HTTP(Configuracion(), folder).json("igdb", "test", "https://ejemplo.org")["ok"])
                self.assertEqual(send.call_count, 2)


class GrafoTests(unittest.TestCase):
    def setUp(self):
        self.base = Graph().parse(ROOT / "datos/nexoplay.ttl", format="turtle")

    def test_no_mapea_simulacion_a_agricultura_ni_indie_a_genero(self):
        graph = Graph()
        graph += self.base
        data = {"id": 7331, "url": "https://www.igdb.com/games/hollow-knight",
                "genres": [{"name": "Simulator"}, {"name": "Indie"}],
                "game_modes": [{"name": "Single player"}]}
        omitted = aplicar_igdb(graph, Graph(), N.HollowKnight, data, "2026-12-03T00:00:00+00:00")
        self.assertEqual({row["valor"] for row in omitted}, {"Simulator", "Indie"})
        self.assertNotIn((N.HollowKnight, N.perteneceAGenero, N.SimulacionAgricola), graph)
        validar_grafo(graph, self.base)

    def test_integracion_parcial_preserva_base_y_ejecuta_sparql(self):
        original_size = len(self.base)
        cfg = Configuracion(rawg_enabled=False, wikidata_enabled=False)
        http = Mock(config=cfg, sin_red=False)
        steam = Mock()
        steam.juego.return_value = {"name": "Celeste", "release_date": {"date": "Jan 25, 2018"}}
        igdb = Mock()
        igdb.juego.side_effect = ErrorFuente("igdb: HTTP 503.")
        with tempfile.TemporaryDirectory() as folder, patch("integrar_catalogo.Steam", return_value=steam), \
                patch("integrar_catalogo.IGDB", return_value=igdb):
            report = integrar(self.base, http, folder, limite=1)
            graph = Graph().parse(Path(folder) / "catalogo_integrado.ttl")
            self.assertEqual(report["estado"], "PARCIAL")
            self.assertEqual(report["fuentes_pendientes"], 1)
            self.assertEqual(len(report["consulta_sparql"]), 5)
            self.assertEqual(len(self.base), original_size)
            self.assertTrue(all(triple in graph for triple in self.base))
            self.assertFalse(list(graph.triples((None, OWL.sameAs, None))))

    def test_integracion_completa_reconcilia_generos_y_rawg(self):
        cfg = Configuracion(rawg_enabled=True, wikidata_enabled=True)
        http = Mock(config=cfg, sin_red=False)
        steam = Mock()
        steam.juego.return_value = {"name": "Celeste"}
        igdb = Mock()
        igdb.juego.return_value = {"id": 1, "name": "Celeste", "url": "https://www.igdb.com/games/celeste",
            "genres": [{"name": "Platform"}], "platforms": [{"name": "PC (Microsoft Windows)"}],
            "game_modes": [{"name": "Single player"}]}
        rawg = Mock()
        rawg.juego.return_value = {"id": 26243, "name": "Celeste", "slug": "celeste", "genres": []}
        wikidata = Mock()
        wikidata.juegos.return_value = {"504230": [{"uri": "http://www.wikidata.org/entity/QTEST", "nombre": "Celeste"}]}
        with tempfile.TemporaryDirectory() as folder, patch("integrar_catalogo.Steam", return_value=steam), \
                patch("integrar_catalogo.IGDB", return_value=igdb), patch("integrar_catalogo.RAWG", return_value=rawg), \
                patch("integrar_catalogo.Wikidata", return_value=wikidata):
            report = integrar(self.base, http, folder, limite=1)
            graph = Graph().parse(Path(folder) / "catalogo_integrado.ttl")
            self.assertEqual(report["estado"], "CORRECTO")
            self.assertIn((N.Celeste, N.idRAWG, Literal(26243, datatype=XSD.integer)), graph)
            self.assertIn((N.Celeste, N.perteneceAGenero, N.Plataformas), graph)
            self.assertEqual(len(list(graph.objects(N.Celeste, RDFS.seeAlso))), 4)
            self.assertFalse(list(graph.triples((None, OWL.sameAs, None))))


if __name__ == "__main__":
    unittest.main()
