import { mergeApplicationConfig, ApplicationConfig, inject, REQUEST } from '@angular/core';
import { HTTP_TRANSFER_CACHE_ORIGIN_MAP } from '@angular/common/http';
import { API_BASE } from './core/api';
import { provideServerRendering, withRoutes } from '@angular/ssr';
import { appConfig } from './app.config';
import { serverRoutes } from './app.routes.server';

const serverConfig: ApplicationConfig = {
  providers: [
    provideServerRendering(withRoutes(serverRoutes)),
    {
      provide: API_BASE,
      useFactory: () =>
        (process.env['BACKEND_ORIGIN'] || 'http://127.0.0.1:3000').replace(/\/$/, '') + '/api',
    },
    {
      provide: HTTP_TRANSFER_CACHE_ORIGIN_MAP,
      useFactory: () => {
        const request = inject(REQUEST, { optional: true });
        const backend = new URL(process.env['BACKEND_ORIGIN'] || 'http://127.0.0.1:3000').origin;
        const frontend = request ? new URL(request.url).origin : 'http://localhost:4000';
        return { [backend]: frontend };
      },
    },
  ],
};

export const config = mergeApplicationConfig(appConfig, serverConfig);
