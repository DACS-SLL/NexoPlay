import assert from 'node:assert/strict';
import { test } from 'node:test';
import { solicitarInterpretacion } from '../interpretador.js';

test('el cliente del intérprete envía sólo texto y token, con timeout y sin redirecciones', async (t) => {
  const expected = { intencion: 'aclarar', mensaje: '¿Qué te interesa?' };
  t.mock.method(globalThis, 'fetch', async (url, options) => {
    assert.equal(url, 'http://interprete.test/interpretar');
    assert.deepEqual(JSON.parse(options.body), { texto: 'Busco aventuras' });
    assert.equal(options.headers.Authorization, 'Bearer secreto');
    assert.ok(options.signal instanceof AbortSignal);
    assert.equal(options.redirect, 'error');
    return new Response(JSON.stringify(expected));
  });
  assert.deepEqual(await solicitarInterpretacion('http://interprete.test/interpretar', 'Busco aventuras', 'secreto', 1000), expected);
});

test('servicio ocupado o sin conexión devuelve 503 sin exponer detalles', async (t) => {
  for (const status of [429, 503]) {
    t.mock.method(globalThis, 'fetch', async () => new Response('privado', { status }));
    await assert.rejects(solicitarInterpretacion('http://interno.test', 'Juego', null, 1000),
      (error) => error.status === 503 && error.code === 'INTERPRETADOR_NO_DISPONIBLE' && !error.message.includes('privado'));
    t.mock.restoreAll();
  }
  t.mock.method(globalThis, 'fetch', async () => { throw new TypeError('privado'); });
  await assert.rejects(solicitarInterpretacion('http://interno.test', 'Juego', null, 1000),
    (error) => error.status === 503 && !error.message.includes('privado'));
});

test('errores y cuerpos inválidos del intérprete devuelven 502', async (t) => {
  for (const response of [new Response('privado', { status: 401 }), new Response('privado')]) {
    t.mock.method(globalThis, 'fetch', async () => response);
    await assert.rejects(solicitarInterpretacion('http://interno.test', 'Juego', null, 1000),
      (error) => error.status === 502 && error.code === 'INTERPRETACION_INVALIDA' && !error.message.includes('privado'));
    t.mock.restoreAll();
  }
});
