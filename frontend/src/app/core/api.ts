import { DOCUMENT, InjectionToken, inject, Injectable } from '@angular/core';
import { HttpClient, HttpErrorResponse, HttpParams } from '@angular/common/http';
import { EMPTY, catchError, expand, forkJoin, map, of, reduce, switchMap } from 'rxjs';
import {
  Busqueda,
  CatalogoPagina,
  FichaPagina,
  Filtros,
  Interpretacion,
  Juego,
  Opciones,
  Relacionado,
} from './models';

export const API_BASE = new InjectionToken<string>('NexoPlay API base', {
  providedIn: 'root',
  factory: () => new URL('/api', inject(DOCUMENT).location.origin).href.replace(/\/$/, ''),
});
const VACIO: Busqueda = { items: [], limite: 12, offset: 0, hayMas: false };
const OPCIONES: Opciones = { genero: [], plataforma: [], modo: [] };

export function filtrosValidos(values: Record<string, unknown>): Filtros {
  const clean: Record<string, string> = {};
  for (const key of ['q', 'genero', 'plataforma', 'modo', 'offset']) {
    const value = values[key];
    if (typeof value !== 'string' || !value.trim()) continue;
    if (key === 'q' && value.trim().length <= 120) clean[key] = value.trim();
    else if (key === 'offset' && /^\d+$/.test(value) && Number(value) <= 10000) clean[key] = value;
    else if (key !== 'q' && key !== 'offset' && /^[A-Za-z0-9][A-Za-z0-9_-]{0,79}$/.test(value))
      clean[key] = value;
  }
  return clean;
}

export function mensajeError(error: unknown): string {
  if (error instanceof HttpErrorResponse) {
    if (error.status === 404) return 'No encontramos ese juego en el catálogo.';
    if (error.status === 503 || error.status === 0)
      return 'No podemos conectar con el catálogo. Inténtalo de nuevo en un momento.';
    return error.error?.error?.mensaje || 'No pudimos completar la consulta. Vuelve a intentarlo.';
  }
  return 'No pudimos completar la consulta. Vuelve a intentarlo.';
}

@Injectable({ providedIn: 'root' })
export class Api {
  private readonly http = inject(HttpClient);
  private readonly base = inject(API_BASE);
  opciones() {
    return this.http.get<Opciones>(`${this.base}/opciones`);
  }
  buscar(filtros: Filtros = {}, limite = 12) {
    const params = new HttpParams({
      fromObject: { ...filtrosValidos(filtros as Record<string, unknown>), limite: String(limite) },
    });
    return this.http.get<Busqueda>(`${this.base}/juegos`, { params });
  }
  juegosParaSelector() {
    // Recuperar las páginas del catálogo para no limitar Conexiones a doce juegos.
    return this.buscar({}, 50).pipe(
      expand((page) =>
        page.hayMas && page.offset + page.limite <= 10000
          ? this.buscar({ offset: String(page.offset + page.limite) }, 50)
          : EMPTY,
      ),
      reduce(
        (all, page) => ({
          ...page,
          offset: 0,
          hayMas: false,
          items: [...all.items, ...page.items],
        }),
        { items: [], limite: 50, offset: 0, hayMas: false } as Busqueda,
      ),
    );
  }
  ficha(id: string) {
    return this.http.get<Juego>(`${this.base}/juegos/${encodeURIComponent(id)}`);
  }
  relacionados(id: string) {
    return this.http.get<{ id: string; items: Relacionado[] }>(
      `${this.base}/juegos/${encodeURIComponent(id)}/relacionados`,
    );
  }
  interpretar(texto: string) {
    return this.http.post<Interpretacion>(`${this.base}/interpretar`, { texto });
  }
  catalogo(filtros: Filtros) {
    return forkJoin({ opciones: this.opciones(), busqueda: this.buscar(filtros) }).pipe(
      // El contrato de listado es compacto; completar como máximo 12 fichas por página.
      // HttpClient las transfiere al navegador durante la hidratación.
      map(({ opciones, busqueda }) => ({ opciones, busqueda })),
      switchJuegos(this),
      catchError((error) =>
        of<CatalogoPagina>({
          opciones: OPCIONES,
          busqueda: VACIO,
          juegos: [],
          error: mensajeError(error),
        }),
      ),
    );
  }
  detalle(id: string) {
    return forkJoin({
      juego: this.ficha(id),
      relacionados: this.relacionados(id).pipe(
        map((value) => ({ items: value.items, error: false })),
        catchError(() => of({ items: [] as Relacionado[], error: true })),
      ),
    }).pipe(
      map(({ juego, relacionados }): FichaPagina => ({
        juego,
        relacionados: relacionados.items,
        errorRelacionados: relacionados.error,
        error: null,
        noEncontrado: false,
      })),
      catchError((error) =>
        of<FichaPagina>({
          juego: null,
          relacionados: [],
          errorRelacionados: false,
          error: mensajeError(error),
          noEncontrado: error instanceof HttpErrorResponse && error.status === 404,
        }),
      ),
    );
  }
}

function switchJuegos(api: Api) {
  return switchMap(({ opciones, busqueda }: { opciones: Opciones; busqueda: Busqueda }) => {
    const details = busqueda.items.map((item) =>
      api.ficha(item.id).pipe(catchError(() => of(item))),
    );
    return (details.length ? forkJoin(details) : of([])).pipe(
      map((juegos) => ({ opciones, busqueda, juegos, error: null }) as CatalogoPagina),
    );
  });
}
