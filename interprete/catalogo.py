import asyncio
from dataclasses import dataclass
import re
import time
import unicodedata
import httpx


class ServiceError(Exception):
    def __init__(self, codigo, mensaje, status=503):
        self.codigo, self.mensaje, self.status = codigo, mensaje, status


def normalizar(value):
    value = ''.join(c for c in unicodedata.normalize('NFKD', value.casefold())
                    if not unicodedata.combining(c))
    return re.sub(r'[\W_]+', ' ', value).strip()


ALIAS = {
    'Accion': ['action', 'acciones'], 'Aventura': ['adventure'],
    'Disparos': ['shooter', 'shooters'], 'Rol': ['rpg', 'role playing'],
    'Rompecabezas': ['puzzle', 'puzzles'], 'Plataformas': ['platformer', 'platformers'],
    'EstrategiaTiempoReal': ['rts'], 'EstrategiaTurnos': ['tbs'],
    'Simulacion': ['simulation', 'simulator'], 'Deportes': ['sports', 'sport'],
    'Lucha': ['fighting'], 'Carreras': ['racing'], 'Estrategia': ['strategy'],
    'UnJugador': ['single player', 'singleplayer', 'solitario'],
    'Multijugador': ['multiplayer', 'multi player'],
    'Cooperativo': ['coop', 'co op', 'cooperacion', 'cooperativa', 'cooperativas'],
    'PantallaDividida': ['split screen'], 'MMO': ['mmo', 'mmorpg'],
    'PCWindows': ['pc', 'windows', 'ordenador', 'computadora'],
    'PCLinux': ['linux'], 'Mac': ['macos'],
    'NintendoSwitch': ['switch'], 'PlayStation4': ['ps4'], 'PlayStation5': ['ps5'],
}


def coincidencias_alias(text, aliases):
    spans = []
    for identifier, names in aliases.items():
        for name in names:
            alias = normalizar(name)
            if not alias:
                continue
            for match in re.finditer(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', text):
                spans.append((match.start(), match.end(), identifier))
    return {identifier for start, end, identifier in spans if not any(
        a <= start and b >= end and b - a > end - start for a, b, _ in spans)}


@dataclass
class Snapshot:
    opciones: dict
    juegos: dict

    def solo_preferencias(self, referencia, explicit):
        remaining, seen = normalizar(referencia), False
        for field, options in self.opciones.items():
            for option in options:
                if option['id'] not in explicit[field]:
                    continue
                name = normalizar(option['nombre'])
                variants = [option['id'], name, *ALIAS.get(option['id'], [])]
                if ' ' not in name:
                    variants.append(name[:-1] if name.endswith('s') else name + ('s' if name[-1:] in 'aeiou' else 'es'))
                for alias in sorted(map(normalizar, variants), key=len, reverse=True):
                    new = re.sub(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', ' ', remaining)
                    seen = seen or new != remaining
                    remaining = new
        words = set(remaining.split()) - {'de', 'para', 'en', 'con', 'y', 'and', 'juego', 'juegos'}
        return seen and not words

    def filtros_explicitos(self, texto):
        text = normalizar(texto)
        # Un género mencionado dentro del nombre de un juego no es una preferencia.
        titles = {normalizar(value) for game in self.juegos.values() for value in (game['nombre'], game['id'])
                  if len(normalizar(value)) >= 3}
        for title in sorted(titles, key=len, reverse=True):
            text = re.sub(r'(?<!\w)' + re.escape(title) + r'(?!\w)', ' ', text)
        result = {}
        for field, options in self.opciones.items():
            aliases = {}
            for option in options:
                name = normalizar(option['nombre'])
                variants = [name, option['id'], *ALIAS.get(option['id'], [])]
                if ' ' not in name:
                    variants += [name[:-1] if name.endswith('s') else name + ('s' if name[-1:] in 'aeiou' else 'es')]
                if field == 'plataforma':
                    match = re.fullmatch(r'playstation (\d+)', name)
                    if match:
                        variants.append('ps' + match[1])
                    if name.startswith('nintendo '):
                        variants.append(name.removeprefix('nintendo '))
                aliases[option['id']] = variants
            found = coincidencias_alias(text, aliases)
            if field == 'plataforma' and found & {'PCLinux', 'Mac'} and not re.search(r'\bwindows\b', text):
                found.discard('PCWindows')
            result[field] = found
        return result

    def candidatos(self, texto):
        """Referencias textuales acotadas; el modelo decide la intención."""
        text, spans = normalizar(texto), []
        for game in self.juegos.values():
            for alias in {normalizar(game['nombre']), normalizar(game['id'])}:
                if len(alias) < 3:
                    continue
                for match in re.finditer(r'(?<!\w)' + re.escape(alias) + r'(?!\w)', text):
                    spans.append((match.start(), match.end(), game['id']))
        # "Portal" dentro de "Portal 2" no equivale a mencionar ambos títulos.
        exact = {identifier for start, end, identifier in spans if not any(
            a <= start and b >= end and b - a > end - start for a, b, _ in spans)}
        if exact:
            ordered = sorted(exact, key=lambda key: min(start for start, _, identifier in spans if identifier == key))
            return [self.juegos[key] for key in ordered][:8]
        words = set(text.split()) - {'juego', 'juegos', 'de', 'la', 'el', 'the', 'a', 'un', 'una', 'para', 'con'}
        scored = []
        for game in self.juegos.values():
            tokens = set(normalizar(game['nombre']).split()) - {'the', 'of', 'a', 'and'}
            hits = tokens & words
            if hits:
                scored.append((len(hits) / max(1, len(tokens)), game['id']))
        return [self.juegos[key] for _, key in sorted(scored, key=lambda item: (-item[0], item[1]))[:8]]


class Catalogo:
    def __init__(self, client, settings):
        self.client, self.settings = client, settings
        self.value, self.expires = None, 0
        self.lock = asyncio.Lock()

    async def obtener(self):
        if self.value and time.monotonic() < self.expires:
            return self.value
        async with self.lock:
            if self.value and time.monotonic() < self.expires:
                return self.value
            try:
                async with asyncio.timeout(10):
                    response = await self.client.get(self.settings.backend_origin + '/api/opciones')
                    response.raise_for_status()
                    opciones = response.json()
                    for key in ('genero', 'plataforma', 'modo'):
                        if not isinstance(opciones.get(key), list) or any(
                                not isinstance(item.get('id'), str) or not isinstance(item.get('nombre'), str)
                                for item in opciones[key]):
                            raise ValueError('Opciones inválidas.')
                    games = {}
                    for offset in range(0, 1000, 50):
                        response = await self.client.get(self.settings.backend_origin + '/api/juegos',
                            params={'limite': 50, 'offset': offset})
                        response.raise_for_status()
                        page = response.json()
                        if not isinstance(page.get('items'), list) or not isinstance(page.get('hayMas'), bool):
                            raise ValueError('Página inválida.')
                        for game in page['items']:
                            if not isinstance(game.get('id'), str) or not isinstance(game.get('nombre'), str):
                                raise ValueError('Juego inválido.')
                            games[game['id']] = {'id': game['id'], 'nombre': game['nombre']}
                        if not page['hayMas']:
                            break
                    else:
                        raise ValueError('El catálogo supera el límite del intérprete.')
                    if not games:
                        raise ValueError('Catálogo vacío.')
            except (httpx.HTTPError, TimeoutError, ValueError, KeyError, TypeError, AttributeError):
                raise ServiceError('CATALOGO_NO_DISPONIBLE', 'No pude recuperar el catálogo para interpretar la consulta.') from None
            self.value = Snapshot(opciones, games)
            self.expires = time.monotonic() + self.settings.cache_seconds
            return self.value
