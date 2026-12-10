const STEAM: Record<string, string> = {
  HollowKnight: '367520',
  Celeste: '504230',
  Portal2: '620',
  StardewValley: '413150',
  Terraria: '105600',
};
export function steamId(game: { id: string; idSteam?: string | null }): string | undefined {
  return game.idSteam && /^\d+$/.test(game.idSteam) ? game.idSteam : STEAM[game.id];
}
interface ArteJuego {
  id: string;
  idSteam?: string | null;
  portada?: string | null;
  imagenFondo?: string | null;
}
function imagenIGDB(value: string | null | undefined): string {
  if (!value) return '';
  try {
    const url = new URL(value);
    return url.protocol === 'https:' &&
      url.hostname === 'images.igdb.com' &&
      !url.username &&
      !url.password &&
      /^\/igdb\/image\/upload\/t_[A-Za-z0-9_]+\/[A-Za-z0-9_-]+\.jpg$/.test(url.pathname)
      ? url.href
      : '';
  } catch {
    return '';
  }
}
export function portada(game: ArteJuego): string {
  const image = imagenIGDB(game.portada);
  if (image) return image;
  const id = steamId(game);
  return id
    ? `https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/${id}/library_600x900_2x.jpg`
    : '';
}
export function panorama(game: ArteJuego): string {
  const image = imagenIGDB(game.imagenFondo);
  if (image) return image;
  const id = steamId(game);
  return id
    ? `https://shared.fastly.steamstatic.com/store_item_assets/steam/apps/${id}/library_hero.jpg`
    : '';
}
