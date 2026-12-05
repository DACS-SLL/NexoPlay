import { readFileSync } from 'node:fs';

const files = ['prefijos', 'salud', 'opciones', 'busqueda', 'conteo', 'ficha', 'relacionados', 'perfiles'];
const templates = Object.fromEntries(files.map((name) => [
  name, readFileSync(new URL(`../consultas/${name}.rq`, import.meta.url), 'utf8'),
]));

export class ApiError extends Error {
  constructor(status, code, message) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

export async function requestJson(url, options, timeout, error) {
  try {
    const response = await fetch(url, { ...options, signal: AbortSignal.timeout(timeout) });
    if (!response.ok) throw error;
    return await response.json();
  } catch {
    throw error;
  }
}

export function createSparql(url) {
  return async (name, params = {}) => {
    const query = templates.prefijos + templates[name].replace(
      /# FILTROS|\$\{(\w+)\}/g,
      (marker, key) => marker === '# FILTROS' ? params.filtros : params[key],
    );
    const error = new ApiError(503, 'FUSEKI_NO_DISPONIBLE', 'No se pudo consultar el catálogo en Fuseki.');
    const response = await requestJson(url, {
      method: 'POST',
      headers: { Accept: 'application/sparql-results+json' },
      body: new URLSearchParams({ query }),
    }, 5000, error);
    if (name === 'salud' && typeof response?.boolean === 'boolean') return response.boolean;
    if (!Array.isArray(response?.results?.bindings)) throw error;
    return response.results.bindings.map((row) => Object.fromEntries(
      Object.entries(row).map(([key, term]) => [key, term.value]),
    ));
  };
}
