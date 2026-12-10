import assert from 'node:assert/strict';
import { test } from 'node:test';
import { agruparPerfiles, comparar, puntuar, recomendar } from '../recomendaciones.js';

const opciones = (...ids) => ids.map((id) => ({ id, nombre: id }));
function perfil(id, values = {}) {
  return {
    id, nombre: id, fechaLanzamiento: null, portada: null, idSteam: null,
    generos: [], generosExtendidos: values.generos || [], modos: [], plataformas: [],
    desarrolladores: [], distribuidores: [], ...values,
  };
}

test('perfiles idénticos alcanzan 100 puntos y el origen nunca se recomienda', () => {
  const a = perfil('A', { generos: opciones('Rol'), modos: opciones('Cooperativo'),
    plataformas: opciones('PC'), desarrolladores: opciones('Estudio') });
  const b = { ...a, id: 'B' };
  assert.equal(puntuar(a, b).puntuacion, 100);
  assert.equal(puntuar(a, a), null);
  const result = recomendar(new Map([['A', a], ['B', b]]), a);
  assert.deepEqual(result.items.map((item) => item.id), ['B']);
  assert.equal(result.items[0].motivos.length, 4);
});

test('sólo compartir plataforma y modo no basta para recomendar', () => {
  const a = perfil('A', { modos: opciones('UnJugador'), plataformas: opciones('PC') });
  const b = { ...a, id: 'B' };
  assert.equal(puntuar(a, b), null);
});

test('un estudio común permite recomendar; el parecido de nombres no crea identidad', () => {
  const a = perfil('A', { desarrolladores: [{ id: 'Empresa1', nombre: 'Estudio' }] });
  const b = perfil('B', { desarrolladores: [{ id: 'Empresa1', nombre: 'Estudio' }] });
  const c = perfil('C', { desarrolladores: [{ id: 'Empresa2', nombre: 'Estudio' }] });
  const score = puntuar(a, b);
  assert.equal(score.puntuacion, 15);
  assert.equal(score.detalle.generos.datosDisponibles, false);
  assert.equal(puntuar(a, c), null);
});

test('un ancestro compartido pesa menos que un género directo y no se suma dos veces', () => {
  const a = perfil('A', { generos: opciones('SubA'), generosExtendidos: opciones('SubA', 'Raiz') });
  const b = perfil('B', { generos: opciones('SubB'), generosExtendidos: opciones('SubB', 'Raiz') });
  const same = { ...a, id: 'C' };
  assert.ok(puntuar(a, b).puntuacion > 0);
  assert.ok(puntuar(a, b).puntuacion < puntuar(a, same).puntuacion);
  assert.equal(puntuar(a, same).puntuacion, 55);
  assert.deepEqual(puntuar(a, b).detalle.generos.directas, []);
  assert.deepEqual(puntuar(a, b).detalle.generos.jerarquicas, opciones('Raiz'));
});

test('triples y caminos repetidos no inflan evidencias ni puntuaciones', () => {
  const row = { id: 'A', nombre: 'A', campo: 'generos', valor: 'Rol', etiqueta: 'Rol', directo: 'true' };
  const profiles = agruparPerfiles([row, row, { ...row, directo: 'false' },
    { ...row, id: 'B', nombre: 'B' }, { ...row, id: 'B', nombre: 'B' }]);
  assert.equal(profiles.get('A').generos.length, 1);
  assert.equal(puntuar(profiles.get('A'), profiles.get('B')).puntuacion, 55);
  assert.equal(puntuar(profiles.get('A'), profiles.get('B')).coincidencias.length, 1);
});

test('preferencias obligatorias y paginación no se relajan para llenar resultados', () => {
  const a = perfil('A', { generos: opciones('Rol'), plataformas: opciones('PC'), modos: opciones('Cooperativo') });
  const b = { ...a, id: 'B' };
  const c = { ...a, id: 'C' };
  const d = { ...a, id: 'D', plataformas: opciones('Switch') };
  const profiles = new Map([a, d, c, b].map((game) => [game.id, game]));
  const first = recomendar(profiles, a, { plataforma: 'PC', limite: 1 });
  const second = recomendar(profiles, a, { plataforma: 'PC', limite: 1, offset: 1 });
  assert.equal(first.total, 2);
  assert.equal(first.items[0].id, 'B');
  assert.equal(first.hayMas, true);
  assert.equal(second.items[0].id, 'C');
  assert.equal(second.hayMas, false);
  assert.deepEqual(recomendar(profiles, a, { modo: 'Multijugador' }).items, []);
});

test('comparación diferencia datos desconocidos de diferencias registradas', () => {
  const a = perfil('A', { generos: opciones('Rol'), plataformas: opciones('PC') });
  const b = perfil('B', { generos: opciones('Rol') });
  const result = comparar([a, b]);
  assert.deepEqual(result.ids, ['A', 'B']);
  assert.equal(result.criterios.find((item) => item.campo === 'generos').estado, 'iguales');
  const platforms = result.criterios.find((item) => item.campo === 'plataformas');
  assert.equal(platforms.estado, 'incompleto');
  assert.equal(platforms.porJuego[1].datosDisponibles, false);
  assert.equal(result.criterios.find((item) => item.campo === 'modos').estado, 'sin_datos');
});

test('comparar tres juegos distingue coincidencias de todos y exclusivas de la selección', () => {
  const a = perfil('A', { generos: opciones('Rol', 'Aventura'), generosExtendidos: opciones('Rol', 'Aventura', 'Raiz') });
  const b = perfil('B', { generos: opciones('Rol'), generosExtendidos: opciones('Rol', 'Raiz') });
  const c = perfil('C', { generos: opciones('Disparos'), generosExtendidos: opciones('Disparos', 'Raiz') });
  const result = comparar([a, b, c]);
  const genres = result.criterios.find((item) => item.campo === 'generos');
  assert.deepEqual(genres.comunes, []);
  assert.deepEqual(genres.porJuego[0].exclusivos, opciones('Aventura'));
  assert.deepEqual(result.generosSemanticosComunes, opciones('Raiz'));
  assert.equal(result.juegos[0].generosExtendidos, undefined);
});
