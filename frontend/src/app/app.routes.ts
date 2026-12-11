import { inject, RESPONSE_INIT } from '@angular/core';
import { ResolveFn, Routes } from '@angular/router';
import { catchError, forkJoin, of, tap } from 'rxjs';
import { Api, filtrosValidos } from './core/api';
import { Busqueda, CatalogoPagina, FichaPagina } from './core/models';

const catalogo: ResolveFn<CatalogoPagina> = (route) => {
  const response = inject(RESPONSE_INIT, { optional: true });
  return inject(Api)
    .catalogo(filtrosValidos(route.queryParams))
    .pipe(
      tap((data) => {
        if (data.error && response) response.status = 503;
      }),
    );
};
const ficha: ResolveFn<FichaPagina> = (route) => {
  const response = inject(RESPONSE_INIT, { optional: true });
  return inject(Api)
    .detalle(route.paramMap.get('id') || '')
    .pipe(
      tap((data) => {
        if (data.error && response) response.status = data.noEncontrado ? 404 : 503;
      }),
    );
};
const conexiones: ResolveFn<{ lista: Busqueda; ficha: FichaPagina }> = (route) => {
  const api = inject(Api);
  const response = inject(RESPONSE_INIT, { optional: true });
  const id = route.queryParamMap.get('juego') || 'HollowKnight';
  return forkJoin({
    lista: api
      .juegosParaSelector()
      .pipe(catchError(() => of({ items: [], limite: 12, offset: 0, hayMas: false }))),
    ficha: api.detalle(id),
  }).pipe(
    tap((data) => {
      if (data.ficha.error && response) response.status = data.ficha.noEncontrado ? 404 : 503;
    }),
  );
};
export const routes: Routes = [
  {
    path: '',
    loadComponent: () => import('./pages/catalog').then((m) => m.Catalog),
    resolve: { catalogo },
    runGuardsAndResolvers: 'always',
  },
  {
    path: 'juego/:id',
    loadComponent: () => import('./pages/detail').then((m) => m.Detail),
    resolve: { ficha },
    runGuardsAndResolvers: 'always',
  },
  {
    path: 'conexiones',
    loadComponent: () => import('./pages/connections').then((m) => m.Connections),
    resolve: { conexiones },
    runGuardsAndResolvers: 'always',
  },
  { path: 'acerca', loadComponent: () => import('./pages/about').then((m) => m.About) },
  { path: 'describir', redirectTo: '', pathMatch: 'full' },
  {
    path: '**',
    loadComponent: () => import('./pages/not-found').then((m) => m.NotFound),
    resolve: {
      status: () => {
        const response = inject(RESPONSE_INIT, { optional: true });
        if (response) response.status = 404;
        return 404;
      },
    },
  },
];
