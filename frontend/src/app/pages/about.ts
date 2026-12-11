import { Component, inject } from '@angular/core';
import { RouterLink } from '@angular/router';
import { Title } from '@angular/platform-browser';
import { Icon } from '../shared/icon';
@Component({
  selector: 'np-about',
  imports: [RouterLink, Icon],
  template: `
    <p class="eyebrow">DESCUBRIR CON SENTIDO</p>
    <h1 class="page-title">Un buen juego lleva a otro.</h1>
    <p class="page-intro">
      NexoPlay te ayuda a encontrar qué jugar a partir de lo que ya te gusta. Los géneros, las
      plataformas y los modos de juego se convierten en caminos para descubrir.
    </p>
    <div class="about-grid">
      <article>
        <np-icon name="compass" />
        <h2>Empieza por lo que te apetece.</h2>
        <p>
          Combina nombre, género, plataforma y modo de juego. Los filtros viajan en la URL para que
          puedas guardar o compartir tu búsqueda.
        </p>
      </article>
      <article>
        <np-icon name="nodes" />
        <h2>Encuentra el porqué.</h2>
        <p>
          Cada recomendación muestra los géneros que comparte con el juego de origen, incluidas
          categorías más generales. El orden depende de cuántas coincidencias encontramos.
        </p>
      </article>
      <article>
        <np-icon name="book" />
        <h2>Conoce las fuentes.</h2>
        <p>
          Las fichas reúnen información curada y referencias de Steam, IGDB, RAWG y Wikidata. Puedes
          abrir esas fuentes y contrastar lo que aparece.
        </p>
      </article>
    </div>
    <section class="about-note">
      <h2>Un catálogo que está creciendo.</h2>
      <p>
        Esta es la primera muestra de NexoPlay. La ausencia de una plataforma o de una
        característica significa que todavía no está registrada aquí, no que el juego no la tenga.
        No calculamos porcentajes de similitud ni inventamos puntuaciones.
      </p>
      <p>
        Las imágenes pertenecen a sus respectivos titulares y se muestran desde los recursos
        públicos de las fichas de Steam. Las referencias de Wikidata están pendientes de revisión de
        identidad.
      </p>
      <a class="button" routerLink="/">Explorar los juegos</a>
    </section>
  `,
  styles: `
    .about-grid {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 20px;
      margin: 40px 0;
    }
    .about-grid article {
      padding: 28px;
      background: #1b2028;
      border: 1px solid var(--line);
      border-radius: 12px;
    }
    .about-grid np-icon {
      font-size: 28px;
      color: var(--lime);
    }
    .about-grid h2 {
      font-size: 22px;
      line-height: 1.35;
      letter-spacing: -0.6px;
      margin: 22px 0 15px;
    }
    .about-grid p,
    .about-note p {
      color: var(--muted);
      font-size: 15px;
      line-height: 1.9;
    }
    .about-note {
      max-width: 780px;
      padding: 30px 0;
    }
    .about-note h2 {
      font-size: 29px;
      letter-spacing: -1px;
    }
    .about-note .button {
      margin-top: 20px;
    }
    @media (max-width: 1000px) {
      .about-grid {
        grid-template-columns: 1fr;
      }
      .about-grid article {
        padding: 25px;
      }
    }
  `,
})
export class About {
  constructor() {
    inject(Title).setTitle('Cómo funciona — NexoPlay');
  }
}
