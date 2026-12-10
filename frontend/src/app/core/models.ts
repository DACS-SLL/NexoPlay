export interface Opcion {
  id: string;
  nombre: string;
}
export interface JuegoLista {
  id: string;
  nombre: string;
  fechaLanzamiento?: string | null;
  portada?: string | null;
  idSteam?: string | null;
}
export interface Juego extends JuegoLista {
  descripcion: string | null;
  idSteam: string | null;
  idRAWG: string | null;
  idIGDB?: string | null;
  imagenFondo?: string | null;
  idiomaDescripcion?: string | null;
  fechaPrimerLanzamiento?: string | null;
  fuentes: string[];
  enlacesExternos: string[];
  generos: Opcion[];
  plataformas: Opcion[];
  modos: Opcion[];
  desarrolladores: Opcion[];
  distribuidores: Opcion[];
}
export interface Relacionado extends JuegoLista {
  coincidencias: Opcion[];
}
export interface Busqueda {
  items: JuegoLista[];
  limite: number;
  offset: number;
  hayMas: boolean;
  total?: number;
}
export interface Opciones {
  genero: Opcion[];
  plataforma: Opcion[];
  modo: Opcion[];
}
export interface Filtros {
  q?: string;
  genero?: string;
  plataforma?: string;
  modo?: string;
  offset?: string;
}
export type Interpretacion =
  | { intencion: 'aclarar'; mensaje: string }
  | { intencion: 'buscar'; parametros: Filtros; resultado: Busqueda }
  | { intencion: 'ficha'; parametros: { id: string }; resultado: Juego }
  | {
      intencion: 'relacionados';
      parametros: { id: string };
      resultado: { id: string; items: Relacionado[] };
    };
export interface CatalogoPagina {
  opciones: Opciones;
  busqueda: Busqueda;
  juegos: (Juego | JuegoLista)[];
  error: string | null;
}
export interface FichaPagina {
  juego: Juego | null;
  relacionados: Relacionado[];
  error: string | null;
  errorRelacionados: boolean;
  noEncontrado: boolean;
}
