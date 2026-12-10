import assert from 'node:assert/strict';
import { test } from 'node:test';

const origin = process.env.TEST_FRONTEND_ORIGIN || 'http://127.0.0.1:4000';
async function page(path, status = 200) {
  const response = await fetch(new URL(path, origin));
  const html = await response.text();
  assert.equal(response.status, status, html.slice(0, 300));
  return html;
}
function cards(html) {
  return [...html.matchAll(/<np-game-card\b[^>]*>([\s\S]*?)<\/np-game-card>/g)].map(
    (match) => match[1].match(/<h3[^>]*>([^<]*)<\/h3>/)?.[1],
  );
}

test('SSR devuelve los cinco juegos en HTML antes de ejecutar JavaScript', async () => {
  const html = await page('/');
  assert.match(html, /<html lang="es"/);
  assert.deepEqual(cards(html), [
    'Celeste',
    'Hollow Knight',
    'Portal 2',
    'Stardew Valley',
    'Terraria',
  ]);
  assert.match(html, /ngh=/); // Marcadores de hidratación: no es sólo una página vacía.
  assert.match(html, /ng-state/); // Estado transferido para evitar repetir las consultas iniciales.
});
test('filtros compartibles por URL consultan los datos reales', async () => {
  assert.deepEqual(cards(await page('/?modo=Cooperativo&plataforma=PCWindows')), [
    'Portal 2',
    'Stardew Valley',
    'Terraria',
  ]);
  assert.deepEqual(cards(await page('/?q=Portal')), ['Portal 2']);
  assert.deepEqual(cards(await page('/?q=&genero=')), [
    'Celeste',
    'Hollow Knight',
    'Portal 2',
    'Stardew Valley',
    'Terraria',
  ]);
});
test('una búsqueda vacía se distingue de un error', async () => {
  const html = await page('/?q=ningun-juego-coincide-12345');
  assert.deepEqual(cards(html), []);
  assert.match(html, /Ningún juego coincide con estos filtros/);
});
test('ficha y recomendaciones llegan renderizadas en la primera respuesta', async () => {
  const html = await page('/juego/HollowKnight');
  assert.match(html, /<title>Hollow Knight/);
  assert.match(html, /24 feb 2017/);
  assert.match(html, /Team Cherry/);
  assert.match(html, /Comparte/);
  assert.equal(cards(html).length, 4);
});
test('conexiones y rutas inexistentes tienen contenido y estado adecuados', async () => {
  const connections = await page('/conexiones?juego=HollowKnight');
  assert.equal([...connections.matchAll(/<article\b[^>]*class="connection-row"[^>]*>/g)].length, 4);
  assert.match(await page('/juego/NoExiste', 404), /Este juego aún no está aquí/);
  assert.match(await page('/ruta-inexistente', 404), /Esta ruta no lleva a una partida/);
});
test('el proxy del navegador respeta el contrato español del backend', async () => {
  const response = await fetch(new URL('/api/juegos?modo=Cooperativo', origin));
  assert.equal(response.status, 200);
  assert.deepEqual(
    (await response.json()).items.map((g) => g.id),
    ['Portal2', 'StardewValley', 'Terraria'],
  );
  const nl = await fetch(new URL('/api/interpretar', origin), {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ texto: 'Quiero jugar en PC' }),
  });
  assert.ok([200, 503].includes(nl.status));
  const data = await nl.json();
  if (nl.status === 503) assert.equal(data.error.codigo, 'INTERPRETADOR_NO_CONFIGURADO');
  else assert.ok(['buscar', 'ficha', 'relacionados', 'aclarar'].includes(data.intencion));
});
