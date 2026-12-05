import { fileURLToPath } from 'node:url';
import express from 'express';
import { z } from 'zod';
import { createCatalogo, gameParams, interpretation, searchParams, recommendationParams, comparisonParams, text } from './catalogo.js';
import { ApiError, createSparql } from './sparql.js';
import { solicitarInterpretacion } from './interpretador.js';

const input = z.strictObject({ texto: text });

function parse(schema, value) {
  const result = schema.safeParse(value);
  if (result.success) return result.data;
  const fields = result.error.issues.flatMap((issue) => issue.keys ?? [issue.path.join('.')]).filter(Boolean);
  const detail = fields.length ? ` Revisa: ${[...new Set(fields)].join(', ')}.` : '';
  throw new ApiError(400, 'PARAMETROS_INVALIDOS', `Hay parámetros inválidos.${detail}`);
}

export function createApp({
  fusekiUrl = 'http://127.0.0.1:3030/nexoplay/query',
  interpreterUrl,
  interpreterToken,
  interpreterTimeoutMs = 180000,
  publicDir = fileURLToPath(new URL('../public', import.meta.url)),
} = {}) {
  const app = express();
  app.disable('x-powered-by');
  const api = express.Router();
  const sparql = createSparql(fusekiUrl);
  const catalog = createCatalogo(sparql);

  api.get('/salud', async (_req, res) => {
    if (!(await sparql('salud'))) {
      throw new ApiError(503, 'CATALOGO_VACIO', 'El dataset de Fuseki no contiene videojuegos.');
    }
    res.json({ estado: 'ok', catalogo: 'disponible' });
  });
  api.get('/opciones', async (_req, res) => res.json(await catalog.opciones()));
  api.get('/juegos', async (req, res) => res.json(await catalog.buscar(parse(searchParams, req.query))));
  api.get('/comparar', async (req, res) => {
    res.json(await catalog.comparacion(parse(comparisonParams, req.query).ids));
  });
  api.get('/juegos/:id', async (req, res) => res.json(await catalog.ficha(parse(gameParams, req.params).id)));
  api.get('/juegos/:id/relacionados', async (req, res) => {
    res.json(await catalog.relacionados(parse(gameParams, req.params).id, parse(recommendationParams, req.query)));
  });

  api.post('/interpretar', express.json({ limit: '8kb' }), async (req, res) => {
    const { texto } = parse(input, req.body);
    if (!interpreterUrl) {
      throw new ApiError(503, 'INTERPRETADOR_NO_CONFIGURADO', 'La búsqueda en lenguaje natural no está disponible.');
    }
    const error = new ApiError(502, 'INTERPRETACION_INVALIDA', 'El intérprete no devolvió una respuesta utilizable.');
    const output = await solicitarInterpretacion(interpreterUrl, texto, interpreterToken, interpreterTimeoutMs);
    const result = interpretation.safeParse(output);
    if (!result.success) throw error;
    const command = result.data;
    if (command.intencion === 'aclarar') return res.json(command);

    try {
      const { intencion, parametros } = command;
      let resultado;
      if (intencion === 'buscar') resultado = await catalog.buscar(parametros);
      else if (intencion === 'comparar') resultado = await catalog.comparacion(parametros.ids);
      else if (intencion === 'relacionados') {
        const { id, ...preferencias } = parametros;
        resultado = await catalog.relacionados(id, preferencias);
      } else resultado = await catalog.ficha(parametros.id);
      return res.json({ ...command, resultado });
    } catch (cause) {
      if (cause instanceof ApiError && [400, 404].includes(cause.status)) {
        return res.json({ intencion: 'aclarar', mensaje: 'No encontré esa opción o videojuego. ¿Puedes precisarlo?' });
      }
      throw cause;
    }
  });

  api.use((_req, _res, next) => next(new ApiError(404, 'RUTA_NO_ENCONTRADA', 'Ruta de API desconocida.')));
  app.use('/api', api);
  app.use(express.static(publicDir));
  app.use((_req, _res, next) => next(new ApiError(404, 'RUTA_NO_ENCONTRADA', 'Página no encontrada.')));
  app.use((error, _req, res, _next) => {
    if (error.type === 'entity.too.large') {
      error = new ApiError(413, 'CUERPO_DEMASIADO_GRANDE', 'El cuerpo supera los 8 KB.');
    } else if (error.status === 400 && !(error instanceof ApiError)) {
      error = new ApiError(400, 'PARAMETROS_INVALIDOS', 'El cuerpo JSON o la URL son inválidos.');
    }
    if (!(error instanceof ApiError)) {
      console.error(error);
      error = new ApiError(500, 'ERROR_INTERNO', 'Ocurrió un error inesperado.');
    }
    res.status(error.status).json({ error: { codigo: error.code, mensaje: error.message } });
  });
  return app;
}
