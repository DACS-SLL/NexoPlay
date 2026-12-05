// Los pesos son una decisión explícita del proyecto, no probabilidades aprendidas.
export const PESOS = Object.freeze({ generos: 0.55, modos: 0.20, desarrolladores: 0.15, plataformas: 0.10 });
const CAMPOS = {
  generos: 'Géneros', modos: 'Modos de juego', plataformas: 'Plataformas',
  desarrolladores: 'Desarrolladores', distribuidores: 'Distribuidores',
};
const ordenar = (items) => [...items].sort((a, b) => a.id.localeCompare(b.id, 'es'));
const unico = (items) => [...new Map(items.map((item) => [item.id, item])).values()];
const redondear = (value) => Number(value.toFixed(4));

function comunes(left, right) {
  const ids = new Set(right.map((item) => item.id));
  return ordenar(unico(left).filter((item) => ids.has(item.id)));
}
function jaccard(left, right) {
  const union = new Set([...left, ...right].map((item) => item.id));
  return union.size ? comunes(left, right).length / union.size : 0;
}

export function agruparPerfiles(rows) {
  const games = new Map();
  for (const row of rows) {
    if (!games.has(row.id)) games.set(row.id, {
      id: row.id, nombre: row.nombre, fechaLanzamiento: row.fechaLanzamiento || null,
      fechaPrimerLanzamiento: row.fechaPrimerLanzamiento || null,
      portada: row.portada || null, idSteam: row.idSteam || null,
      generos: [], generosExtendidos: [], modos: [], plataformas: [],
      desarrolladores: [], distribuidores: [],
    });
    const game = games.get(row.id);
    if (!row.valor || !Object.hasOwn(CAMPOS, row.campo)) continue;
    const value = { id: row.valor, nombre: row.etiqueta };
    if (row.campo === 'generos') {
      game.generosExtendidos.push(value);
      if (row.directo === 'true' || row.directo === true) game.generos.push(value);
    } else game[row.campo].push(value);
  }
  for (const game of games.values()) {
    for (const campo of [...Object.keys(CAMPOS), 'generosExtendidos']) {
      game[campo] = ordenar(unico(game[campo]));
    }
  }
  return games;
}

export function puntuar(origen, candidato) {
  if (origen.id === candidato.id) return null;
  const directos = comunes(origen.generos, candidato.generos);
  const generos = comunes(origen.generosExtendidos, candidato.generosExtendidos);
  const desarrolladores = comunes(origen.desarrolladores, candidato.desarrolladores);
  // Una plataforma o modalidad por sí sola no constituye una recomendación.
  if (!generos.length && !desarrolladores.length) return null;
  const directIds = new Set(directos.map((genre) => genre.id));
  const jerarquicos = generos.filter((genre) => !directIds.has(genre.id));
  const detalle = {};
  const motivos = [];
  let score = 0;
  for (const [campo, peso] of Object.entries(PESOS)) {
    // Se elige el mejor de los dos caminos; no se suman padres para inflar puntos.
    const similitud = campo === 'generos'
      ? Math.max(jaccard(origen.generos, candidato.generos),
        0.5 * jaccard(origen.generosExtendidos, candidato.generosExtendidos))
      : jaccard(origen[campo], candidato[campo]);
    const matches = campo === 'generos' ? generos : comunes(origen[campo], candidato[campo]);
    const puntos = 100 * peso * similitud;
    score += puntos;
    detalle[campo] = {
      peso, similitud: redondear(similitud), puntos: redondear(puntos),
      datosDisponibles: origen[campo].length > 0 && candidato[campo].length > 0,
      coincidencias: matches,
      ...(campo === 'generos' ? { directas: directos, jerarquicas: jerarquicos } : {}),
    };
    if (matches.length) motivos.push({
      criterio: campo,
      texto: `${CAMPOS[campo]} en común: ${matches.map((match) => match.nombre).join(', ')}.`,
    });
  }
  return {
    id: candidato.id, nombre: candidato.nombre, fechaLanzamiento: candidato.fechaLanzamiento,
    portada: candidato.portada, idSteam: candidato.idSteam,
    // Compatibilidad con el consumidor existente: esta lista sigue conteniendo géneros.
    coincidencias: generos, puntuacion: redondear(score), motivos, detalle,
  };
}

export function recomendar(perfiles, origen, { genero, plataforma, modo, limite = 12, offset = 0 } = {}) {
  const items = [...perfiles.values()]
    .filter((game) => (!genero || game.generosExtendidos.some((item) => item.id === genero))
      && (!plataforma || game.plataformas.some((item) => item.id === plataforma))
      && (!modo || game.modos.some((item) => item.id === modo)))
    .map((game) => puntuar(origen, game)).filter(Boolean)
    .sort((a, b) => b.puntuacion - a.puntuacion || a.id.localeCompare(b.id, 'es'));
  return {
    id: origen.id, items: items.slice(offset, offset + limite), total: items.length,
    limite, offset, hayMas: offset + limite < items.length,
    metodo: { version: 'relaciones-v1', pesos: PESOS,
      escala: '0–100 puntos de afinidad según evidencia conocida; no es una probabilidad.',
      generos: 'max(Jaccard de géneros directos, 0.5 × Jaccard de géneros con ancestros)',
      candidatos: 'Al menos un género relacionado o un desarrollador identificado en común.' },
  };
}

export function comparar(perfiles) {
  const criterios = Object.entries(CAMPOS).map(([campo, etiqueta]) => {
    const porJuego = perfiles.map((game) => ({
      id: game.id, valores: game[campo], datosDisponibles: game[campo].length > 0,
      exclusivos: game[campo].filter((item) => !perfiles.some((other) => other.id !== game.id
        && other[campo].some((value) => value.id === item.id))),
    }));
    const shared = perfiles.map((game) => game[campo]).reduce(comunes);
    const disponibles = porJuego.filter((game) => game.datosDisponibles).length;
    const iguales = porJuego.every((game) => game.valores.length === shared.length);
    return {
      campo, etiqueta, comunes: shared, porJuego,
      estado: disponibles === 0 ? 'sin_datos'
        : disponibles < perfiles.length ? 'incompleto' : iguales ? 'iguales' : 'diferentes',
    };
  });
  const directos = criterios.find((item) => item.campo === 'generos').comunes;
  const directIds = new Set(directos.map((item) => item.id));
  return {
    ids: perfiles.map((game) => game.id),
    juegos: perfiles.map(({ generosExtendidos, ...game }) => game),
    criterios,
    generosSemanticosComunes: perfiles.map((game) => game.generosExtendidos)
      .reduce(comunes).filter((genre) => !directIds.has(genre.id)),
    advertencias: [
      'Un dato ausente es desconocido; no demuestra que una característica no exista.',
      'Exclusivos significa registrado sólo en ese juego dentro de esta selección y depende de la cobertura de los otros registros.',
      'Compartir plataforma y multijugador no garantiza juego cruzado ni cooperativo entre estos títulos.',
      'Las plataformas son referencias del catálogo; no garantizan disponibilidad comercial actual.',
    ],
  };
}
