import { Component, DOCUMENT, ElementRef, inject, signal, viewChild } from '@angular/core';
import { FormsModule } from '@angular/forms';
import {
  NavigationCancel,
  NavigationEnd,
  NavigationError,
  NavigationStart,
  Router,
  RouterLink,
  RouterLinkActive,
  RouterOutlet,
} from '@angular/router';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { Icon } from './shared/icon';

@Component({
  imports: [RouterOutlet, RouterLink, RouterLinkActive, FormsModule, Icon],
  selector: 'app-root',
  styleUrl: './app.scss',
  templateUrl: './shell.html',
  host: {
    '(document:click)': 'outside($event)',
    '(document:keydown.escape)': 'closeHub(true)',
  },
})
export class App {
  readonly router = inject(Router);
  private readonly document = inject(DOCUMENT);
  readonly navigating = signal(false);
  readonly hubOpen = signal(false);
  readonly hubContainer = viewChild<ElementRef<HTMLElement>>('hubContainer');
  readonly hubTrigger = viewChild<ElementRef<HTMLButtonElement>>('hubTrigger');
  headerQuery = '';
  sectionLabel() {
    const url = this.router.url;
    return url.startsWith('/conexiones')
      ? 'Conexiones'
      : url.startsWith('/juego/')
        ? 'Ficha'
        : url.startsWith('/acerca')
          ? 'NexoPlay'
          : 'Catálogo';
  }
  closeHub(focus = false) {
    if (!this.hubOpen()) return;
    this.hubOpen.set(false);
    if (focus) this.hubTrigger()?.nativeElement.focus();
  }
  outside(event: Event) {
    if (this.hubOpen() && !this.hubContainer()?.nativeElement.contains(event.target as Node))
      this.closeHub();
  }
  search() {
    const q = this.headerQuery.trim();
    this.router.navigate(['/'], { queryParams: q ? { q } : {} });
  }
  skip(event: Event) {
    event.preventDefault();
    this.document.getElementById('contenido')?.focus();
  }
  constructor() {
    inject(Router)
      .events.pipe(takeUntilDestroyed())
      .subscribe((event) => {
        if (event instanceof NavigationEnd) this.closeHub();
        if (event instanceof NavigationStart) this.navigating.set(true);
        if (
          event instanceof NavigationEnd ||
          event instanceof NavigationCancel ||
          event instanceof NavigationError
        )
          this.navigating.set(false);
      });
  }
}
