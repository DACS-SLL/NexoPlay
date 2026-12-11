import { Component, DOCUMENT, computed, effect, inject, signal } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { ActivatedRoute, Router, RouterLink } from '@angular/router';
import { toSignal } from '@angular/core/rxjs-interop';
import { map } from 'rxjs';
import { Meta, Title } from '@angular/platform-browser';
import { filtrosValidos } from '../core/api';
import { CatalogoPagina, Filtros, Juego } from '../core/models';
import { panorama } from '../core/art';
import { GameCard } from '../shared/game-card';
import { Icon } from '../shared/icon';
import { GameChat } from '../shared/game-chat';

@Component({
  selector: 'np-catalog',
  imports: [FormsModule, RouterLink, GameCard, Icon, GameChat],
  templateUrl: './catalog.html',
  styleUrl: './catalog.scss',
})
export class Catalog {
  readonly router = inject(Router);
  private readonly route = inject(ActivatedRoute);
  private readonly document = inject(DOCUMENT);
  readonly data = toSignal(this.route.data.pipe(map((d) => d['catalogo'] as CatalogoPagina)));
  readonly params = toSignal(this.route.queryParams, {
    initialValue: {} as Record<string, string>,
  });
  readonly filters = computed(() => filtrosValidos(this.params()));
  readonly active = computed(() =>
    Object.entries(this.filters()).filter(([key]) => key !== 'offset'),
  );
  readonly featured = computed(
    () =>
      (this.data()?.juegos.find((game) => game.id === 'HollowKnight') || this.data()?.juegos[0]) as
        Juego | undefined,
  );
  readonly heroImage = computed(() => (this.featured() ? panorama(this.featured()!) : ''));
  readonly shared = signal(false);
  readonly shareMessage = signal('');
  readonly shareAddress = computed(
    () =>
      new URL(
        this.router.serializeUrl(this.router.createUrlTree(['/'], { queryParams: this.filters() })),
        this.document.location.origin,
      ).href,
  );
  constructor() {
    effect(() => {
      this.params();
      this.shared.set(false);
      this.shareMessage.set('');
    });
    inject(Title).setTitle('NexoPlay — Explorar el catálogo');
    inject(Meta).updateTag({
      name: 'description',
      content:
        'Un buen juego lleva a otro. Explora videojuegos por género, plataforma y modo, y descubre qué conecta a tus favoritos.',
    });
  }
  submit(form: HTMLFormElement) {
    this.router.navigate(['/'], {
      queryParams: filtrosValidos(Object.fromEntries(new FormData(form).entries())),
    });
  }
  label(key: string, value: string): string {
    if (key === 'q') return `Nombre: ${value}`;
    return (
      this.data()?.opciones[key as 'genero' | 'plataforma' | 'modo']?.find(
        (option) => option.id === value,
      )?.nombre || value
    );
  }
  remove(key: string) {
    const values = { ...this.filters() } as Record<string, string>;
    delete values[key];
    delete values['offset'];
    this.router.navigate(['/'], { queryParams: values });
  }
  page(direction: number) {
    this.router.navigate(['/'], {
      queryParams: {
        ...this.filters(),
        offset: Math.max(0, (this.data()?.busqueda.offset || 0) + direction * 12),
      },
    });
  }
  quick(values: Filtros) {
    const selection = { ...this.filters() } as Record<string, string>;
    delete selection['offset'];
    for (const [key, value] of Object.entries(values)) {
      if (selection[key] === value) delete selection[key];
      else if (value) selection[key] = value;
    }
    this.router.navigate(['/'], { queryParams: selection });
  }
  retry() {
    this.router.navigateByUrl(this.router.url, { onSameUrlNavigation: 'reload' });
  }
  selectLink(event: Event) {
    (event.target as HTMLInputElement).select();
  }
  async share() {
    this.shared.set(true);
    try {
      const clipboard = this.document.defaultView?.navigator.clipboard;
      if (!clipboard) throw new Error('clipboard');
      await clipboard.writeText(this.shareAddress());
      this.shareMessage.set('Enlace copiado.');
    } catch {
      this.shareMessage.set('Selecciona y copia el enlace para compartirlo.');
    }
  }
}
