import { Component } from '@angular/core';
import { RouterLink } from '@angular/router';
@Component({
  selector: 'np-not-found',
  imports: [RouterLink],
  template:
    '<div class="empty-state"><p class="eyebrow">PÁGINA NO ENCONTRADA</p><h1>Esta ruta no lleva a una partida.</h1><p>Vuelve al catálogo para explorar los juegos disponibles.</p><a routerLink="/" class="button">Volver a explorar</a></div>',
})
export class NotFound {}
