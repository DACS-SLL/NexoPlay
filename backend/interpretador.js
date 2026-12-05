import { ApiError } from './sparql.js';

export async function solicitarInterpretacion(url, texto, token, timeout) {
  const headers = { 'Content-Type': 'application/json', Accept: 'application/json' };
  if (token) headers.Authorization = `Bearer ${token}`;
  const unavailable = () => new ApiError(503, 'INTERPRETADOR_NO_DISPONIBLE',
    'El asistente no está disponible. Inténtalo de nuevo en un momento.');
  try {
    const response = await fetch(url, { method: 'POST', headers,
      body: JSON.stringify({ texto }), signal: AbortSignal.timeout(timeout), redirect: 'error' });
    if ([429, 503].includes(response.status)) throw unavailable();
    if (!response.ok) throw new ApiError(502, 'INTERPRETACION_INVALIDA', 'El intérprete no devolvió una respuesta utilizable.');
    try { return await response.json(); } catch {
      throw new ApiError(502, 'INTERPRETACION_INVALIDA', 'El intérprete no devolvió una respuesta utilizable.');
    }
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw unavailable();
  }
}
