import assert from 'node:assert/strict';
import { after, before, test } from 'node:test';
import { createServer } from 'node:http';
import { createApp } from '../app.js';

let origin;
let server;
before(async () => {
  assert.ok(process.env.TEST_FUSEKI_QUERY_URL, 'Configura TEST_FUSEKI_QUERY_URL con el catálogo de 200 juegos.');
  server = createServer(createApp({ fusekiUrl: process.env.TEST_FUSEKI_QUERY_URL }));
  await new Promise((resolve) => server.listen(0, '127.0.0.1', resolve));
  origin = `http://127.0.0.1:${server.address().port}`;
});
after(async () => { if (server) await new Promise((resolve) => server.close(resolve)); });
async function json(path, status = 200) {
  const response = await fetch(origin + path);
  const data = await response.json();
  assert.equal(response.status, status, JSON.stringify(data).slice(0, 500));
  return data;
}

test('el catálogo de 200 juegos se pagina completo sin duplicados y expone portadas', async () => {
  const ids = new Set();
  for (let offset = 0; offset < 200; offset += 50) {
    const page = await json(`/api/juegos?limite=50&offset=${offset}`);
    assert.equal(page.total, 200);
    assert.equal(page.items.length, 50);
    assert.equal(page.hayMas, offset < 150);
    for (const game of page.items) {
      assert.ok(!ids.has(game.id));
      ids.add(game.id);
      assert.match(game.portada, /^https:\/\/images\.igdb\.com\//);
      assert.match(game.fechaLanzamiento, /^\d{4}-\d{2}-\d{2}$/);
    }
  }
  assert.equal(ids.size, 200);
  assert.ok(ids.has('HollowKnight'));
  const portal = await json('/api/juegos?q=Portal');
  assert.ok(portal.total > 0 && portal.total < 200);
  assert.ok(portal.items.every((game) => /portal/i.test(game.nombre)));
});

test('las fichas sin Steam conservan imágenes y fecha global sin perder datos curados', async () => {
  const page = await json('/api/juegos?limite=50');
  const candidate = page.items.find((game) => !game.idSteam);
  assert.ok(candidate);
  const game = await json(`/api/juegos/${candidate.id}`);
  assert.equal(game.idSteam, null);
  assert.ok(game.idIGDB);
  assert.equal(game.idiomaDescripcion, 'en');
  assert.equal(game.fechaLanzamiento, game.fechaPrimerLanzamiento);
  assert.ok(game.generos.length && game.plataformas.length && game.modos.length);
  const hollow = await json('/api/juegos/HollowKnight');
  assert.equal(hollow.fechaLanzamiento, '2017-02-24');
  assert.equal(hollow.idSteam, '367520');
  assert.match(hollow.descripcion, /Aventura de exploración/);
});

test('recomendaciones reales están ordenadas, explicadas, filtradas y sin origen repetido', async () => {
  const related = await json('/api/juegos/HollowKnight/relacionados?limite=5');
  assert.equal(related.items.length, 5);
  assert.ok(related.total > 5);
  assert.equal(related.hayMas, true);
  const next = await json('/api/juegos/HollowKnight/relacionados?limite=5&offset=5');
  assert.ok(next.items.every((game) => !related.items.some((other) => game.id === other.id)));
  let last = Infinity;
  for (const game of [...related.items, ...next.items]) {
    assert.notEqual(game.id, 'HollowKnight');
    assert.ok(game.puntuacion <= last && game.puntuacion > 0 && game.puntuacion <= 100);
    assert.ok(game.motivos.length);
    const sum = Object.values(game.detalle).reduce((total, criterion) => total + criterion.puntos, 0);
    assert.ok(Math.abs(sum - game.puntuacion) < 0.001);
    assert.ok(game.coincidencias.length || game.detalle.desarrolladores.coincidencias.length);
    last = game.puntuacion;
  }
  const filtered = await json('/api/juegos/HollowKnight/relacionados?plataforma=PCWindows&modo=Cooperativo&limite=5');
  assert.ok(filtered.items.length);
  for (const game of filtered.items) {
    const detail = await json(`/api/juegos/${game.id}`);
    assert.ok(detail.plataformas.some((item) => item.id === 'PCWindows'));
    assert.ok(detail.modos.some((item) => item.id === 'Cooperativo'));
  }
});

test('comparación de dos y tres juegos conserva el orden y las evidencias del grafo', async () => {
  for (const ids of [['Celeste', 'HollowKnight'], ['Terraria', 'Portal2', 'StardewValley']]) {
    const result = await json('/api/comparar?ids=' + ids.join(','));
    assert.deepEqual(result.ids, ids);
    assert.deepEqual(result.juegos.map((game) => game.id), ids);
    assert.equal(result.criterios.length, 5);
    for (const criterion of result.criterios) {
      for (const common of criterion.comunes) {
        assert.ok(criterion.porJuego.every((game) => game.valores.some((item) => item.id === common.id)));
      }
      for (const game of criterion.porJuego) {
        for (const exclusive of game.exclusivos) {
          assert.ok(criterion.porJuego.filter((other) => other.id !== game.id)
            .every((other) => !other.valores.some((item) => item.id === exclusive.id)));
        }
      }
    }
  }
});

test('IDs inválidos, duplicados, cantidades incorrectas y filtros desconocidos se rechazan', async () => {
  for (const query of ['', '?ids=Celeste', '?ids=Celeste,Celeste',
    '?ids=Celeste,HollowKnight,Portal2,Terraria', '?ids=Celeste,%22or%22',
    '?ids=Celeste,HollowKnight&otro=x', '?ids=Celeste,HollowKnight&ids=Portal2,Terraria']) {
    assert.equal((await json('/api/comparar' + query, 400)).error.codigo, 'PARAMETROS_INVALIDOS');
  }
  assert.equal((await json('/api/comparar?ids=Celeste,NoExiste', 404)).error.codigo, 'JUEGO_NO_ENCONTRADO');
  for (const query of ['limite=0', 'limite=51', 'offset=-1', 'modo=NoExiste', 'plataforma=NoExiste', 'q=Portal']) {
    assert.equal((await json('/api/juegos/HollowKnight/relacionados?' + query, 400)).error.codigo, 'PARAMETROS_INVALIDOS');
  }
});
