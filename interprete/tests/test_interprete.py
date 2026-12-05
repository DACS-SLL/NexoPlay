import json
from pathlib import Path
import sys
import unittest

import httpx
from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from interprete.app import create_app
from interprete.catalogo import Snapshot
from interprete.config import Settings

OPCIONES = {
    'genero': [{'id': 'Aventura', 'nombre': 'Aventura'}],
    'plataforma': [{'id': 'PCWindows', 'nombre': 'PC con Windows'}],
    'modo': [{'id': 'Cooperativo', 'nombre': 'Cooperativo'}],
}
JUEGOS = [{'id': 'HollowKnight', 'nombre': 'Hollow Knight'}, {'id': 'Celeste', 'nombre': 'Celeste'},
          {'id': 'Portal', 'nombre': 'Portal'}, {'id': 'Portal2', 'nombre': 'Portal 2'}]


class InterpreteTests(unittest.TestCase):
    def setUp(self):
        self.raw = {'intencion': 'buscar', 'referencias': []}
        self.model_calls = []
        self.catalog_calls = 0
        self.failure = None

    def handler(self, request):
        if request.url.host == 'ollama.test':
            if request.url.path == '/api/tags':
                return httpx.Response(200, json={'models': [{'name': Settings().modelo}]})
            self.model_calls.append(json.loads(request.content))
            if self.failure == 'timeout':
                raise httpx.ReadTimeout('privado', request=request)
            if self.failure == 'modelo':
                return httpx.Response(404, json={'error': 'privado'})
            if self.failure == 'json':
                return httpx.Response(200, json={'done': True, 'message': {'content': 'privado-no-json'}})
            if self.failure == 'truncado':
                return httpx.Response(200, json={'done': True, 'done_reason': 'length',
                    'message': {'content': json.dumps(self.raw)}})
            return httpx.Response(200, json={'done': True, 'done_reason': 'stop',
                'message': {'content': json.dumps(self.raw)}})
        self.catalog_calls += 1
        if self.failure == 'catalogo':
            return httpx.Response(503, json={'error': 'privado'})
        if request.url.path == '/api/opciones':
            return httpx.Response(200, json=OPCIONES)
        if request.url.path == '/api/juegos':
            return httpx.Response(200, json={'items': JUEGOS, 'hayMas': False})
        raise AssertionError('Ruta inesperada: ' + str(request.url))

    def client(self, **kwargs):
        settings = Settings(backend_origin='http://backend.test', ollama_origin='http://ollama.test', **kwargs)
        return TestClient(create_app(settings,
            client_factory=lambda: httpx.AsyncClient(transport=httpx.MockTransport(self.handler))))

    def output(self, **kwargs):
        self.raw = {'intencion': 'buscar', 'referencias': [], **kwargs}

    def test_busqueda_restringe_json_al_vocabulario_real_y_reutiliza_cache(self):
        with self.client() as client:
            for _ in range(2):
                response = client.post('/interpretar', json={'texto': 'Quiero un cooperativo para PC'})
                self.assertEqual(response.json(), {'intencion': 'buscar',
                    'parametros': {'plataforma': 'PCWindows', 'modo': 'Cooperativo'}})
        self.assertEqual(self.catalog_calls, 2)
        self.assertEqual(self.model_calls[0]['think'], False)
        self.assertFalse(self.model_calls[0]['stream'])
        self.assertEqual(set(self.model_calls[0]['format']['properties']), {'intencion', 'referencias'})
        self.assertIn('PCWindows', self.model_calls[0]['messages'][0]['content'])

    def test_ficha_y_relacionados_resuelven_id_y_no_pierden_preferencias(self):
        with self.client() as client:
            self.output(intencion='ficha', referencias=['HollowKnight'])
            self.assertEqual(client.post('/interpretar', json={'texto': 'Ficha de Hollow Knight'}).json(),
                {'intencion': 'ficha', 'parametros': {'id': 'HollowKnight'}})
            self.output(intencion='relacionados', referencias=['HollowKnight'])
            result = client.post('/interpretar', json={'texto': 'Similares a Hollow Knight pero cooperativos'}).json()
            self.assertEqual(result['parametros'], {'id': 'HollowKnight', 'modo': 'Cooperativo'})

    def test_comparacion_y_duplicados(self):
        with self.client() as client:
            self.output(intencion='comparar', referencias=['HollowKnight', 'Celeste'])
            result = client.post('/interpretar', json={'texto': 'Compara Hollow Knight y Celeste'}).json()
            self.assertEqual(result, {'intencion': 'comparar', 'parametros': {'ids': ['HollowKnight', 'Celeste']}})
            self.raw['referencias'] = ['Celeste', 'Celeste']
            self.assertEqual(client.post('/interpretar', json={'texto': 'Compara Celeste y Celeste'}).json()['intencion'], 'aclarar')

    def test_id_y_filtro_inventados_no_se_envian_al_backend(self):
        with self.client() as client:
            self.output(intencion='ficha', referencias=['Inventado'])
            self.assertEqual(client.post('/interpretar', json={'texto': 'Ficha de Hollow Knight'}).json()['intencion'], 'aclarar')
            self.output(intencion='buscar', plataforma='ConsolaInventada')
            self.assertEqual(client.post('/interpretar', json={'texto': 'Quiero aventuras'}).status_code, 502)

    def test_precios_no_se_ignoran_ni_necesitan_generacion(self):
        with self.client() as client:
            response = client.post('/interpretar', json={'texto': 'Quiero juegos gratis para PC'})
            self.assertEqual(response.json()['intencion'], 'aclarar')
            self.assertEqual(self.model_calls, [])

    def test_contexto_exclusiones_y_alternativas_piden_aclaracion(self):
        with self.client() as client:
            for text in ['¿Y para Switch?', 'Quiero juegos sin violencia', 'Acción o aventura']:
                self.assertEqual(client.post('/interpretar', json={'texto': text}).json()['intencion'], 'aclarar')
            self.assertEqual(self.model_calls, [])

    def test_entrada_invalida_extras_y_limite_de_cuerpo(self):
        with self.client() as client:
            for body in [{'texto': ''}, {'texto': ' '}, {'texto': 'a' * 501}, {'texto': 1},
                {'texto': 'juegos\nprivado'}, {'texto': 'juegos', 'sql': 'privado'}, {}]:
                with self.subTest(body_type=list(body)):
                    response = client.post('/interpretar', json=body)
                    self.assertEqual(response.status_code, 400)
                    self.assertNotIn('privado', response.text)
            self.assertEqual(client.post('/interpretar', content=b'a' * 9000).status_code, 413)
            self.assertEqual(self.model_calls, [])

    def test_token_y_salud(self):
        with self.client(token='secreto-local') as client:
            self.assertEqual(client.post('/interpretar', json={'texto': 'Juegos'}).status_code, 401)
            response = client.get('/salud', headers={'Authorization': 'Bearer secreto-local'})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['juegos'], 4)

    def test_fallos_de_red_modelo_json_y_truncamiento_no_filtran_detalles(self):
        for failure, expected in [('catalogo', 503), ('timeout', 503), ('modelo', 503), ('json', 502), ('truncado', 502)]:
            with self.subTest(failure=failure), self.client() as client:
                self.failure = failure
                response = client.post('/interpretar', json={'texto': 'Busco cooperativos para PC'})
                self.assertEqual(response.status_code, expected)
                self.assertNotIn('privado', response.text)
                self.failure = None

    def test_salida_extra_del_modelo_se_rechaza(self):
        self.raw['sparql'] = 'SELECT * WHERE {}'
        with self.client() as client:
            self.assertEqual(client.post('/interpretar', json={'texto': 'Busco aventuras'}).status_code, 502)

    def test_una_aclaracion_no_afirma_resultados_que_no_se_consultaron(self):
        self.output(intencion='aclarar')
        with self.client() as client:
            response = client.post('/interpretar', json={'texto': 'Recomiéndame algo'}).json()
            self.assertEqual(response, {'intencion': 'aclarar', 'mensaje': '¿Qué género, plataforma o videojuego te interesa?'})
            self.raw['mensaje'] = 'No hay juegos'
            self.assertEqual(client.post('/interpretar', json={'texto': 'Recomiéndame algo'}).status_code, 502)

    def test_fragmentos_de_titulos_y_candidatos_preservan_menciones(self):
        snapshot = Snapshot(OPCIONES, {game['id']: game for game in JUEGOS})
        self.assertEqual([game['id'] for game in snapshot.candidatos('Ficha de Portal 2')], ['Portal2'])
        self.assertEqual([game['id'] for game in snapshot.candidatos('Compara Hollow Knight con Celeste')], ['HollowKnight', 'Celeste'])
        self.assertEqual({game['id'] for game in snapshot.candidatos('Compara Portal 2 con Portal')}, {'Portal2', 'Portal'})

    def test_no_se_inventan_preferencias_y_los_sinonimos_estan_ligados_a_ids_reales(self):
        snapshot = Snapshot(OPCIONES, {game['id']: game for game in JUEGOS})
        explicit = snapshot.filtros_explicitos('Quiero aventuras cooperativas para PC')
        self.assertEqual(explicit, {'genero': {'Aventura'}, 'plataforma': {'PCWindows'}, 'modo': {'Cooperativo'}})
        with self.client() as client:
            self.raw['genero'] = 'Aventura'
            self.assertEqual(client.post('/interpretar', json={'texto': 'Cooperativo para PC'}).status_code, 502)

    def test_configuracion_rechaza_origen_con_credenciales_y_oculta_token(self):
        with self.assertRaises(ValueError):
            Settings(ollama_origin='http://usuario:secreto@host/api/chat')
        self.assertNotIn('secreto', repr(Settings(token='secreto')))

    def test_referencias_a_filtros_no_se_confunden_con_titulos(self):
        with self.client() as client:
            for reference in ['Adventure', 'Aventura_PCWindows']:
                self.output(referencias=[reference])
                result = client.post('/interpretar', json={'texto': 'Quiero juegos de aventura para PC'}).json()
                self.assertEqual(result['parametros'], {'genero': 'Aventura', 'plataforma': 'PCWindows'})
            self.output(referencias=['Halo Adventure'])
            result = client.post('/interpretar', json={'texto': 'Busca Halo Adventure'}).json()
            self.assertEqual(result['parametros']['q'], 'Halo Adventure')


if __name__ == '__main__':
    unittest.main()
