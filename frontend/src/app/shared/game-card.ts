import { Component, computed, input, signal } from '@angular/core';
import { DatePipe } from '@angular/common';
import { RouterLink } from '@angular/router';
import { Juego, JuegoLista, Relacionado } from '../core/models';
import { portada } from '../core/art';
import { Icon } from './icon';

@Component({
  selector: 'np-game-card',
  imports: [RouterLink, DatePipe, Icon],
  template: ` <a
    class="game-card"
    [routerLink]="['/juego', game().id]"
    [attr.aria-label]="'Ver ficha de ' + game().nombre"
  >
    <div class="cover" [class]="'cover cover-' + game().id">
      @if (image() && !failed()) {
        <img
          [src]="image()"
          [alt]="'Carátula de ' + game().nombre"
          width="600"
          height="900"
          loading="lazy"
          (error)="failed.set(true)"
        />
      } @else {
        <span class="cover-fallback"
          ><np-icon name="game" /><strong>{{ game().nombre }}</strong></span
        >
      }
      <span class="cover-action">Abrir ficha</span>
    </div>
    <div class="card-body">
      <div class="card-title">
        <h3>{{ game().nombre }}</h3>
        @if (game().fechaLanzamiento) {
          <span class="mono">{{ game().fechaLanzamiento | date: 'yyyy' }}</span>
        }
      </div>
      @if (matches().length) {
        <div class="match-caption">
          <np-icon name="link" /><span>Comparte {{ matches().join(', ') }}</span>
        </div>
      } @else {
        <p class="card-meta">{{ genres() || 'Consulta la ficha para descubrir más.' }}</p>
      }
    </div>
  </a>`,
  styleUrl: './game-card.scss',
})
export class GameCard {
  game = input.required<JuegoLista | Juego | Relacionado>();
  failed = signal(false);
  image = computed(() => portada(this.game()));
  genres = computed(() =>
    'generos' in this.game()
      ? (this.game() as Juego).generos
          .slice(0, 3)
          .map((g) => g.nombre)
          .join(' · ')
      : '',
  );
  matches = computed(() =>
    'coincidencias' in this.game()
      ? (this.game() as Relacionado).coincidencias.map((g) => g.nombre)
      : [],
  );
}
