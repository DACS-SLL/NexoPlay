import { Component, computed, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { toSignal } from '@angular/core/rxjs-interop';
import { map } from 'rxjs';
import { Meta, Title } from '@angular/platform-browser';
import { Busqueda, FichaPagina } from '../core/models';
import { Icon } from '../shared/icon';
import { portada } from '../core/art';

@Component({
  selector: 'np-connections',
  imports: [FormsModule, RouterLink, Icon, DatePipe],
  templateUrl: './connections.html',
  styleUrl: './connections.scss',
})
export class Connections {
  readonly router = inject(Router);
  readonly data = toSignal(
    inject(ActivatedRoute).data.pipe(
      map((d) => d['conexiones'] as { lista: Busqueda; ficha: FichaPagina }),
    ),
  );
  readonly cover = computed(() =>
    this.data()?.ficha.juego ? portada(this.data()!.ficha.juego!) : '',
  );
  readonly shared = computed(() => [
    ...new Map(
      (this.data()?.ficha.relacionados || [])
        .flatMap((game) => game.coincidencias)
        .map((genre) => [genre.id, genre]),
    ).values(),
  ]);
  readonly mapGames = computed(() => (this.data()?.ficha.relacionados || []).slice(0, 4));
  readonly coverFor = portada;
  constructor() {
    inject(Title).setTitle('Explorar conexiones — NexoPlay');
    inject(Meta).updateTag({
      name: 'description',
      content:
        'Explora un mapa de los géneros que conectan a tus videojuegos favoritos y descubre títulos relacionados.',
    });
  }
  change(id: string) {
    this.router.navigate(['/conexiones'], { queryParams: { juego: id } });
  }
  retry() {
    this.router.navigateByUrl(this.router.url, { onSameUrlNavigation: 'reload' });
  }
  mapPosition(index: number) {
    return { left: index < 2 ? '15%' : '85%', top: index % 2 === 0 ? '25%' : '75%' };
  }
}
