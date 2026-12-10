import { Component, computed, inject } from '@angular/core';
import { DatePipe } from '@angular/common';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { takeUntilDestroyed, toSignal } from '@angular/core/rxjs-interop';
import { map } from 'rxjs';
import { Meta, Title } from '@angular/platform-browser';
import { FichaPagina } from '../core/models';
import { panorama, portada, steamId } from '../core/art';
import { GameCard } from '../shared/game-card';
import { Icon } from '../shared/icon';

@Component({
  selector: 'np-detail',
  imports: [DatePipe, RouterLink, Icon, GameCard],
  templateUrl: './detail.html',
  styleUrl: './detail.scss',
})
export class Detail {
  readonly router = inject(Router);
  readonly data = toSignal(inject(ActivatedRoute).data.pipe(map((d) => d['ficha'] as FichaPagina)));
  readonly image = computed(() => (this.data()?.juego ? panorama(this.data()!.juego!) : ''));
  readonly cover = computed(() => (this.data()?.juego ? portada(this.data()!.juego!) : ''));
  readonly steam = computed(() => (this.data()?.juego ? steamId(this.data()!.juego!) : undefined));
  readonly sources = computed(() =>
    [
      ...new Set([
        ...(this.data()?.juego?.fuentes || []),
        ...(this.data()?.juego?.enlacesExternos || []),
      ]),
    ].filter((url) => /^https?:\/\//.test(url)),
  );
  constructor() {
    const title = inject(Title);
    const meta = inject(Meta);
    inject(ActivatedRoute)
      .data.pipe(takeUntilDestroyed())
      .subscribe((d) => {
        const value = d['ficha'] as FichaPagina;
        title.setTitle(`${value.juego?.nombre || 'Juego no disponible'} — NexoPlay`);
        meta.updateTag({
          name: 'description',
          content: value.juego?.descripcion || 'Descubre videojuegos y sus conexiones en NexoPlay.',
        });
      });
  }
  sourceName(url: string) {
    try {
      const host = new URL(url).hostname;
      return host.includes('steampowered')
        ? 'Steam'
        : host.includes('igdb')
          ? 'IGDB'
          : host.includes('rawg')
            ? 'RAWG'
            : host.includes('wikidata')
              ? 'Wikidata'
              : host;
    } catch {
      return 'Fuente';
    }
  }
  retry() {
    this.router.navigateByUrl(this.router.url, { onSameUrlNavigation: 'reload' });
  }
}
