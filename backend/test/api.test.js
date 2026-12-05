import assert from 'node:assert/strict';
import { mkdtemp, rm, writeFile } from 'node:fs/promises';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, before, test } from 'node:test';
import { createApp } from '../app.js';

let api;
let unavailable;
let noInterpreter;
let emptyCatalog;
let interpreterResponse;
let publicDir;
const servers = [];

async function listen(server) {
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  servers.push(server);
  return `http://127.0.0.1:${server.address().port}`;
}

before(async () => {
  assert.ok(process.env.TEST_FUSEKI_QUERY_URL, 'Configura TEST_FUSEKI_QUERY_URL con el dataset de cinco juegos.');
  publicDir = await mkdtemp(join(tmpdir(), 'nexoplay-ui-'));
  await writeFile(join(publicDir, 'index.html'), '<h1>NexoPlay</h1>');
  const interpreterUrl = await listen(createServer(async (req, res) => {
    let body = '';
    for await (const chunk of req) body += chunk;
    assert.equal(req.method, 'POST');
    assert.equal(req.headers.authorization, 'Bearer prueba');
    assert.deepEqual(JSON.parse(body), { texto: 'Busca un juego' });
    res.setHeader('Content-Type', 'application/json');
    res.end(JSON.stringify(interpreterResponse));
  }));
  const fusekiUrl = process.env.TEST_FUSEKI_QUERY_URL;
  api = await listen(createServer(createApp({ fusekiUrl, interpreterUrl, interpreterToken: 'prueba', publicDir })));
  noInterpreter = await listen(createServer(createApp({ fusekiUrl })));
  const offline = await listen(createServer((_req, res) => res.writeHead(503).end()));
  unavailable = await listen(createServer(createApp({ fusekiUrl: offline })));
  const empty = await listen(createServer((_req, res) => res.end(JSON.stringify({ boolean: false }))));
  emptyCatalog = await listen(createServer(createApp({ fusekiUrl: empty })));
});

after(async () => {
  await Promise.all(servers.map((server) => new Promise((resolve) => server.close(resolve))));
  if (publicDir) await rm(publicDir, { recursive: true, force: true });
});

async function json(path, status = 200, options, base = api) {
  const response = await fetch(base + path, options);
  const data = await response.json();
  assert.equal(response.status, status, JSON.stringify(data));
  return data;
}

test('salud comprueba Fuseki y archivos de interfaz se sirven desde la raíz', async () => {
  assert.deepEqual(await json('/api/salud'), { estado: 'ok', catalogo: 'disponible' });
  assert.match(await (await fetch(api)).text(), /<h1>NexoPlay<\/h1>/);
  assert.equal((await json('/api/salud', 503, undefined, unavailable)).error.codigo, 'FUSEKI_NO_DISPONIBLE');
  assert.equal((await json('/api/salud', 503, undefined, emptyCatalog)).error.codigo, 'CATALOGO_VACIO');
});

test('opciones y filtros combinados consultan datos reales y géneros heredados', async () => {
  const options = await json('/api/opciones');
  assert.ok(options.genero.some(({ id }) => id === 'Plataformas'));
  assert.ok(options.plataforma.some(({ id }) => id === 'PCWindows'));
  assert.ok(options.plataforma.some(({ id }) => id === 'NintendoSwitch'));
  assert.ok(options.modo.some(({ id }) => id === 'Cooperativo'));
  const catalog = await json('/api/juegos');
  assert.equal(catalog.items.length, 5);
  const coop = await json('/api/juegos?plataforma=PCWindows&modo=Cooperativo');
  assert.deepEqual(coop.items.map(({ id }) => id), ['Portal2', 'StardewValley', 'Terraria']);
  const genres = await json('/api/juegos?genero=Plataformas&plataforma=PCWindows');
  assert.deepEqual(genres.items.map(({ id }) => id), ['Celeste', 'HollowKnight', 'Portal2', 'Terraria']);
  const mixed = await json('/api/juegos?q=VALLey&modo=Cooperativo&genero=Simulacion&plataforma=PCWindows');
  assert.deepEqual(mixed.items.map(({ id }) => id), ['StardewValley']);
  assert.deepEqual((await json('/api/juegos?q=sin-coincidencias')).items, []);
});

test('paginación y entradas inválidas tienen respuestas predecibles', async () => {
  const page = await json('/api/juegos?limite=1&offset=1');
  assert.deepEqual(page.items.map(({ id }) => id), ['HollowKnight']);
  assert.equal(page.hayMas, true);
  const last = await json('/api/juegos?limite=1&offset=4');
  assert.equal(last.hayMas, false);
  for (const query of ['limite=0', 'offset=-1', 'limite=999', 'q=a&q=b', 'otro=x', 'genero=NoExiste']) {
    assert.equal((await json('/api/juegos?' + query, 400)).error.codigo, 'PARAMETROS_INVALIDOS');
  }
  const quoted = new URLSearchParams({ q: 'a"b\\c' });
  assert.deepEqual((await json('/api/juegos?' + quoted)).items, []);
});

test('ficha y recomendaciones incluyen datos del grafo, motivos y casos vacíos', async () => {
  const game = await json('/api/juegos/HollowKnight');
  assert.equal(game.idSteam, '367520');
  assert.match(game.fechaLanzamiento, /^\d{4}-\d{2}-\d{2}$/);
  assert.equal(game.idRAWG, '9767');
  assert.equal(game.desarrolladores[0].id, 'TeamCherry');
  assert.equal(game.distribuidores[0].id, 'TeamCherry');
  assert.ok(game.fuentes[0].endsWith('/367520/'));
  assert.ok(game.enlacesExternos.includes('https://www.igdb.com/games/hollow-knight'));
  const { items: games } = await json('/api/juegos');
  for (const { id, fechaLanzamiento } of games) {
    assert.equal((await json('/api/juegos/' + id)).fechaLanzamiento, fechaLanzamiento);
  }
  const related = await json('/api/juegos/HollowKnight/relacionados');
  // La afinidad ponderada distingue Terraria de Portal 2; antes empataban por conteo de géneros.
  assert.deepEqual(related.items.map(({ id }) => id), ['Celeste', 'Terraria', 'Portal2', 'StardewValley']);
  assert.ok(related.items.every((game, index) => index === 0 || related.items[index - 1].puntuacion >= game.puntuacion));
  assert.deepEqual(related.items[0].coincidencias.map(({ id }) => id), ['Accion', 'Aventura', 'Plataformas']);
  assert.deepEqual(related.items[3].coincidencias.map(({ id }) => id), ['Aventura']);
  for (const route of ['/api/juegos/Desconocido', '/api/juegos/Desconocido/relacionados']) {
    assert.equal((await json(route, 404)).error.codigo, 'JUEGO_NO_ENCONTRADO');
  }
  assert.equal((await json('/api/juegos/Nombre%20inválido', 400)).error.codigo, 'PARAMETROS_INVALIDOS');
  assert.equal((await json('/api/desconocida', 404)).error.codigo, 'RUTA_NO_ENCONTRADA');
});

test('interpretación ejecuta intenciones válidas, pide aclaración y rechaza formatos inválidos', async () => {
  const options = {
    method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ texto: 'Busca un juego' }),
  };
  const call = (status) => json('/api/interpretar', status, options);
  interpreterResponse = { intencion: 'buscar', parametros: { modo: 'Cooperativo' } };
  assert.equal((await call(200)).resultado.items.length, 3);
  interpreterResponse = { intencion: 'ficha', parametros: { id: 'Celeste' } };
  assert.equal((await call(200)).resultado.nombre, 'Celeste');
  interpreterResponse = { intencion: 'relacionados', parametros: { id: 'HollowKnight' } };
  assert.equal((await call(200)).resultado.items.length, 4);
  interpreterResponse = { intencion: 'ficha', parametros: { id: 'NoExiste' } };
  assert.equal((await call(200)).intencion, 'aclarar');
  interpreterResponse = { intencion: 'buscar', parametros: { plataforma: 'NoExiste' } };
  assert.equal((await call(200)).intencion, 'aclarar');
  interpreterResponse = { intencion: 'aclarar', mensaje: '¿Qué plataforma?' };
  assert.deepEqual(await call(200), interpreterResponse);
  interpreterResponse = { intencion: 'buscar', parametros: { otro: 'valor' } };
  assert.equal((await call(502)).error.codigo, 'INTERPRETACION_INVALIDA');
  assert.equal((await json('/api/interpretar', 503, options, noInterpreter)).error.codigo, 'INTERPRETADOR_NO_CONFIGURADO');
  assert.equal((await json('/api/interpretar', 400, { ...options, body: '{' })).error.codigo, 'PARAMETROS_INVALIDOS');
  assert.equal((await json('/api/interpretar', 413, { ...options, body: JSON.stringify({ texto: 'a'.repeat(9000) }) })).error.codigo, 'CUERPO_DEMASIADO_GRANDE');
});

test('interpretación conecta comparación y recomendaciones con preferencias validadas', async () => {
  const options = { method: 'POST', headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ texto: 'Busca un juego' }) };
  interpreterResponse = { intencion: 'comparar', parametros: { ids: ['Celeste', 'HollowKnight'] } };
  const comparison = await json('/api/interpretar', 200, options);
  assert.deepEqual(comparison.resultado.ids, ['Celeste', 'HollowKnight']);
  interpreterResponse = { intencion: 'relacionados', parametros: { id: 'HollowKnight', modo: 'Cooperativo' } };
  const filtered = await json('/api/interpretar', 200, options);
  assert.equal(filtered.resultado.items.length, 3);
  assert.ok(!filtered.resultado.items.some((game) => game.id === 'Celeste'));
  interpreterResponse = { intencion: 'comparar', parametros: { ids: ['Celeste', 'NoExiste'] } };
  assert.equal((await json('/api/interpretar', 200, options)).intencion, 'aclarar');
  interpreterResponse = { intencion: 'comparar', parametros: { ids: ['Celeste', 'Celeste'] } };
  assert.equal((await json('/api/interpretar', 502, options)).error.codigo, 'INTERPRETACION_INVALIDA');
});
