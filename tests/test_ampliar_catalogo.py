"""Casos de identidad, fechas y actualización del catálogo; sin servicios externos."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

from rdflib import Graph, Literal, OWL, RDF, XSD

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from ampliar_catalogo import N, ampliar
from configuracion import ROOT


class CatalogoAmpliadoTests(unittest.TestCase):
    def setUp(self):
        self.base = Graph().parse(ROOT / 'datos/nexoplay.ttl', format='turtle')
        self.client = Mock()
        self.originals = []
        self.links = []
        for identifier, game in enumerate(sorted(self.base.subjects(RDF.type, N.Videojuego), key=str), 1):
            self.originals.append({'id': identifier, 'name': str(self.base.value(game, N.nombre)),
                'cover': {'image_id': f'co{identifier}'}, 'genres': [{'id': 5, 'name': 'Shooter'}]})
            self.links.append({'game': identifier, 'uid': str(self.base.value(game, N.idSteam))})
        self.new = {'id': 9000, 'name': 'Juego de prueba', 'url': 'https://www.igdb.com/games/prueba',
            'first_release_date': 1577836800, 'summary': 'Original summary.',
            'cover': {'image_id': 'co9000'}, 'genres': [{'id': 13, 'name': 'Simulator'}],
            'platforms': [{'id': 130, 'name': 'Nintendo Switch'}],
            'game_modes': [{'id': 1, 'name': 'Single player'}]}
        self.client.consulta.side_effect = lambda endpoint, body: (
            [{'id': 0, 'type': 'Main Game'}] if endpoint == 'game_types'
            else [{'id': 13, 'name': 'Simulator'}])
        self.client.fichas.return_value = self.originals
        self.client.descubrir.return_value = [self.new]
        self.client.enlaces_steam.side_effect = lambda **kwargs: self.links
        self.http = Mock(sin_red=False)

    def run_import(self, base, folder):
        with patch('ampliar_catalogo.IGDB', return_value=self.client):
            return ampliar(base, self.base, self.http, folder, total=6,
                fecha_corte='2026-12-04', progreso=lambda _: None)

    def test_juego_sin_steam_y_fecha_global_no_alteran_los_ejemplos(self):
        with tempfile.TemporaryDirectory() as folder:
            report = self.run_import(self.base, folder)
            graph = Graph().parse(Path(folder) / 'catalogo_integrado.ttl')
            self.assertEqual(report['juegos_total'], 6)
            self.assertTrue(all(triple in graph for triple in self.base))
            self.assertFalse(list(graph.objects(N.JuegoIGDB9000, N.idSteam)))
            self.assertIn((N.JuegoIGDB9000, N.fechaPrimerLanzamiento,
                Literal('2020-01-01', datatype=XSD.date)), graph)
            self.assertFalse(list(graph.objects(N.JuegoIGDB9000, N.fechaLanzamiento)))
            self.assertIn((N.JuegoIGDB9000, N.perteneceAGenero, N.Simulacion), graph)
            self.assertNotIn((N.JuegoIGDB9000, N.perteneceAGenero, N.SimulacionAgricola), graph)
            self.assertFalse(list(graph.triples((None, OWL.sameAs, None))))

    def test_actualizar_por_id_no_duplica_ni_sustituye_nombres_curados(self):
        with tempfile.TemporaryDirectory() as folder:
            self.run_import(self.base, folder)
            path = Path(folder) / 'catalogo_integrado.ttl'
            first = Graph().parse(path)
            self.client.fichas.return_value = [*self.originals,
                {**self.new, 'name': 'Nombre actualizado', 'cover': {'image_id': 'co9001'}}]
            report = self.run_import(first, folder)
            graph = Graph().parse(path)
            self.assertEqual(report['juegos_total'], 6)
            self.assertEqual(report['juegos_nuevos'], 0)
            self.assertEqual(list(graph.objects(N.JuegoIGDB9000, N.nombre)),
                [Literal('Nombre actualizado', datatype=XSD.string)])
            self.assertEqual(len(list(graph.objects(N.JuegoIGDB9000, N.portada))), 1)
            self.assertTrue(all(triple in graph for triple in self.base))

    def test_appid_compartido_con_otra_edicion_no_se_asigna(self):
        def links(**kwargs):
            rows = [*self.links, {'game': 9000, 'uid': '999999'}]
            if 'steam_ids' in kwargs and '999999' in kwargs['steam_ids']:
                rows.append({'game': 9999, 'uid': '999999'})
            return rows
        self.client.enlaces_steam.side_effect = links
        with tempfile.TemporaryDirectory() as folder:
            report = self.run_import(self.base, folder)
            graph = Graph().parse(Path(folder) / 'catalogo_integrado.ttl')
            self.assertEqual(report['estado'], 'PARCIAL')
            self.assertFalse(list(graph.objects(N.JuegoIGDB9000, N.idSteam)))
            self.assertTrue(report['incidencias'])


if __name__ == '__main__':
    unittest.main()
