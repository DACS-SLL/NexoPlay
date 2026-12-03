import { z } from 'zod';
import { ApiError } from './sparql.js';

const facets = {
  genero: 'nexo:perteneceAGenero/nexo:subgeneroDe*',
  plataforma: 'nexo:disponibleEn',
  modo: 'nexo:tieneModo',
};
const id = z.string().regex(/^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$/);
export const gameParams = z.strictObject({ id });
export const text = z.string().trim().min(1).max(500).regex(/^[^\p{Cc}\p{Cs}]+$/u);
const search = {
  q: text.max(120).optional(),
  genero: id.optional(),
  plataforma: id.optional(),
  modo: id.optional(),
};

function integer(min, max, fallback) {
  return z.string().regex(/^\d+$/).transform(Number).pipe(
    z.number().int().min(min).max(max),
  ).default(fallback);
}

export const searchParams = z.strictObject({
  ...search,
  limite: integer(1, 50, 20),
  offset: integer(0, 10000, 0),
});

export const interpretation = z.discriminatedUnion('intencion', [
  z.strictObject({ intencion: z.literal('buscar'), parametros: z.strictObject(search) }),
  z.strictObject({ intencion: z.literal('ficha'), parametros: gameParams }),
  z.strictObject({ intencion: z.literal('relacionados'), parametros: gameParams }),
  z.strictObject({ intencion: z.literal('aclarar'), mensaje: text }),
]);

const missingGame = () => new ApiError(404, 'JUEGO_NO_ENCONTRADO', 'No se encontró el videojuego.');
const term = JSON.stringify;

export function createCatalogo(sparql) {
  async function opciones() {
    const rows = await sparql('opciones');
    const result = { genero: [], plataforma: [], modo: [] };
    for (const { campo, id, nombre } of rows) result[campo].push({ id, nombre });
    return result;
  }

  async function buscar({ q, limite = 20, offset = 0, ...params }) {
    const selected = Object.entries(facets).filter(([field]) => params[field] !== undefined);
    const filters = [];
    if (selected.length) {
      const options = await opciones();
      for (const [field, path] of selected) {
        if (!options[field].some(({ id }) => id === params[field])) {
          throw new ApiError(400, 'PARAMETROS_INVALIDOS', `Opción desconocida para ${field}.`);
        }
        filters.push(`?juego ${path} ?${field} . ?${field} nexo:identificador ${term(params[field])} .`);
      }
    }
    if (q) filters.push(`FILTER CONTAINS(LCASE(STR(?nombre)), LCASE(${term(q)}))`);
    const rows = await sparql('busqueda', { filtros: filters.join('\n'), limite: limite + 1, offset });
    const items = rows.slice(0, limite).map((row) => ({ fechaLanzamiento: null, ...row }));
    return { items, limite, offset, hayMas: rows.length > limite };
  }

  async function ficha(id) {
    const rows = await sparql('ficha', { id: term(id) });
    if (!rows.length) throw missingGame();
    const game = {
      id, nombre: rows[0].nombre, descripcion: null, fechaLanzamiento: null,
      idSteam: null, idRAWG: null, fuentes: [], enlacesExternos: [],
      generos: [], plataformas: [], modos: [], desarrolladores: [], distribuidores: [],
    };
    for (const { campo, valor, recursoId } of rows) {
      if (!campo) continue;
      if (Array.isArray(game[campo])) {
        game[campo].push(recursoId === undefined ? valor : { id: recursoId, nombre: valor });
      } else if (game[campo] === null) {
        game[campo] = valor;
      }
    }
    return game;
  }

  async function relacionados(id) {
    await ficha(id);
    const rows = await sparql('relacionados', { id: term(id) });
    const byId = new Map();
    for (const { id, nombre, generoId, genero } of rows) {
      if (!byId.has(id)) byId.set(id, { id, nombre, coincidencias: [] });
      byId.get(id).coincidencias.push({ id: generoId, nombre: genero });
    }
    const items = [...byId.values()].sort((a, b) =>
      b.coincidencias.length - a.coincidencias.length || a.id.localeCompare(b.id, 'es'));
    return { id, items };
  }

  return { opciones, buscar, ficha, relacionados };
}
