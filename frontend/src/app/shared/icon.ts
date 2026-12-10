import { Component, input } from '@angular/core';
const paths: Record<string, string> = {
  radar: 'M12 3a9 9 0 1 0 9 9 M12 7a5 5 0 1 0 5 5 M12 12l8-8 M14 12a2 2 0 1 1-4 0 2 2 0 0 1 4 0',
  grid: 'M3 3h7v7H3Z M14 3h7v7h-7Z M3 14h7v7H3Z M14 14h7v7h-7Z',
  chat: 'M21 11a8 8 0 0 1-8 8H6l-4 3V11a9 9 0 0 1 19 0Z M7 10h10 M7 14h6',
  copy: 'M9 9h12v12H9Z M15 9V3H3v12h6',
  link: 'm10 13 4-4 M8 16l-1 1a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0 M16 8l1-1a4 4 0 0 1 6 6l-5 5a4 4 0 0 1-6 0',
  reload: 'M21 3v6h-6 M21 9a9 9 0 1 0 0 7',
  gem: 'm12 2 8 7-8 13L4 9Z M4 9h16 M12 2 9 9l3 13 3-13Z',
  sword: 'm4 20 5-5 M3 15l6 6 M7 17 19 3l2 2L9 19 M15 6l3 3',
  heart: 'M12 21 3 12a5 5 0 0 1 7-7l2 2 2-2a5 5 0 0 1 7 7Z',
  play: 'm9 5 11 7-11 7Z',
  search: 'm21 21-4.35-4.35 M19 11a8 8 0 1 1-16 0 8 8 0 0 1 16 0',
  compass: 'm16.24 7.76-2.12 6.36-6.36 2.12 2.12-6.36Z M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0',
  nodes:
    'M9 5h6 M6.5 8l-2 8 M17.5 8l2 8 M8 19h8 M9 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0 M21 5a3 3 0 1 1-6 0 3 3 0 0 1 6 0 M8 19a3 3 0 1 1-6 0 3 3 0 0 1 6 0 M22 19a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
  nexo: 'M5 16V8 M7 7l10 10 M19 8v8 M7 5a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M7 19a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M21 5a2 2 0 1 1-4 0 2 2 0 0 1 4 0 M21 19a2 2 0 1 1-4 0 2 2 0 0 1 4 0',
  send: 'm21 3-7 18-4-7-7-4Z M10 14 21 3',
  game: 'M6 7h12a3 3 0 0 1 3 2l1 8a2 2 0 0 1-3.4 1.7L16 16H8l-2.6 2.7A2 2 0 0 1 2 17l1-8a3 3 0 0 1 3-2 M7 10v5 M4.5 12.5h5 M16 11h.01 M19 14h.01',
  chevron: 'm9 5 7 7-7 7',
  close: 'm6 6 12 12 M6 18 18 6',
  external: 'M14 3h7v7 M21 3 10 14 M10 3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-5',
  filter: 'M4 7h16 M7 12h10 M10 17h4',
  menu: 'M3 6h18 M3 12h18 M3 18h18',
  clock: 'M12 8v5l3 2 M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0',
  check: 'm5 12 4 4L19 6',
  book: 'M4 4h6a2 2 0 0 1 2 2v15a4 4 0 0 0-4-2H3V4Z M12 6a2 2 0 0 1 2-2h7v15h-5a4 4 0 0 0-4 2',
};
@Component({
  selector: 'np-icon',
  template:
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path [attr.d]="path()"/></svg>',
  styles:
    ':host{display:inline-flex;width:1.25em;height:1.25em;flex-shrink:0;vertical-align:middle}svg{width:100%;height:100%}',
})
export class Icon {
  name = input('game');
  path = () => paths[this.name()] || paths['game'];
}
