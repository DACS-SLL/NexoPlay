import {
  afterNextRender,
  Component,
  DestroyRef,
  ElementRef,
  Injector,
  inject,
  signal,
  viewChild,
} from '@angular/core';
import { takeUntilDestroyed } from '@angular/core/rxjs-interop';
import { FormsModule } from '@angular/forms';
import { Api, mensajeError } from '../core/api';
import { Interpretacion, JuegoLista, Relacionado } from '../core/models';
import { GameCard } from './game-card';
import { Icon } from './icon';

interface ChatMessage {
  id: number;
  role: 'user' | 'assistant';
  text: string;
  games?: (JuegoLista | Relacionado)[];
  status?: 'clarify' | 'unavailable' | 'error';
  retryText?: string;
}

@Component({
  selector: 'np-game-chat',
  imports: [FormsModule, GameCard, Icon],
  templateUrl: './game-chat.html',
  styleUrl: './game-chat.scss',
})
export class GameChat {
  private readonly api = inject(Api);
  private readonly destroyRef = inject(DestroyRef);
  private readonly injector = inject(Injector);
  private nextId = 0;
  readonly composer = viewChild<ElementRef<HTMLTextAreaElement>>('composer');
  readonly log = viewChild<ElementRef<HTMLElement>>('chatLog');
  readonly messages = signal<ChatMessage[]>([]);
  readonly pending = signal(false);
  readonly examples = [
    'Quiero un juego cooperativo para PC',
    'Busco algo parecido a Hollow Knight',
    'Muéstrame la ficha de Celeste',
  ];
  texto = '';

  useExample(value: string) {
    this.texto = value;
    this.composer()?.nativeElement.focus();
  }

  clear() {
    if (this.pending()) return;
    this.messages.set([]);
    this.texto = '';
    this.composer()?.nativeElement.focus();
  }

  private append(message: Omit<ChatMessage, 'id'>) {
    this.messages.update((messages) => [...messages, { ...message, id: ++this.nextId }]);
    afterNextRender(
      () => {
        const log = this.log()?.nativeElement;
        if (log) log.scrollTop = log.scrollHeight;
      },
      { injector: this.injector },
    );
  }

  private answer(response: Interpretacion) {
    if (response.intencion === 'aclarar') {
      this.append({ role: 'assistant', text: response.mensaje, status: 'clarify' });
      return;
    }
    if (response.intencion === 'ficha') {
      this.append({
        role: 'assistant',
        text: `Aquí tienes la ficha de ${response.resultado.nombre}. Ábrela para ver sus plataformas, géneros y conexiones.`,
        games: [response.resultado],
      });
      return;
    }
    const games = response.resultado.items;
    const count = games.length;
    const text =
      response.intencion === 'relacionados'
        ? count
          ? `Encontré ${count} ${count === 1 ? 'juego relacionado' : 'juegos relacionados'}. Las tarjetas muestran las coincidencias del catálogo.`
          : 'No encontré juegos relacionados con ese título en el catálogo actual.'
        : count
          ? `Encontré ${count} ${count === 1 ? 'juego para tu búsqueda' : 'juegos para tu búsqueda'}${response.resultado.hayMas ? ' en esta página; hay más resultados disponibles' : ''}.`
          : 'No encontré juegos con esos criterios. Prueba otra plataforma, género o modo de juego.';
    this.append({ role: 'assistant', text, games });
  }

  submit(value = this.texto) {
    const texto = value.trim();
    if (!texto || texto.length > 500 || this.pending()) return;
    this.append({ role: 'user', text: texto });
    this.texto = '';
    this.pending.set(true);
    this.api
      .interpretar(texto)
      .pipe(takeUntilDestroyed(this.destroyRef))
      .subscribe({
        next: (response) => {
          this.answer(response);
          this.pending.set(false);
        },
        error: (error) => {
          const unavailable =
            error.status === 503 && error.error?.error?.codigo === 'INTERPRETADOR_NO_CONFIGURADO';
          this.append({
            role: 'assistant',
            text: unavailable
              ? 'El asistente aún no está conectado. Puedes seguir explorando con los filtros del catálogo que están debajo.'
              : mensajeError(error),
            status: unavailable ? 'unavailable' : 'error',
            retryText: texto,
          });
          this.pending.set(false);
        },
      });
  }
}
