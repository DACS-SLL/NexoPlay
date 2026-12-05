"""Clientes HTTP de lectura, caché sin credenciales y errores sanitizados."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import json
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

from configuracion import Configuracion


class ErrorFuente(RuntimeError):
    pass


def sin_credenciales(value, config):
    """RAWG puede devolver la API key dentro de next/previous; no persistirla."""
    if isinstance(value, dict):
        return {key: sin_credenciales(item, config) for key, item in value.items()}
    if isinstance(value, list):
        return [sin_credenciales(item, config) for item in value]
    if isinstance(value, str):
        for secret in (config.steam_key, config.igdb_client_id, config.igdb_client_secret, config.rawg_key):
            if secret:
                value = value.replace(secret, "[REDACTED]")
    return value


class HTTP:
    def __init__(self, config, cache_dir, *, sin_red=False, refrescar=False):
        self.config = config
        self.cache_dir = Path(cache_dir)
        self.sin_red = sin_red
        self.refrescar = refrescar
        self.ultima_peticion = {}

    def json(self, fuente, clave, url, *, headers=None, data=None, cache=True):
        # La clave de caché es lógica, nunca una URL con API key ni un token.
        path = self.cache_dir / (sha256(f"{fuente}:{clave}".encode()).hexdigest() + ".json")
        if cache and path.exists() and (self.sin_red or not self.refrescar):
            try:
                return json.loads(path.read_text(encoding="utf-8"))["datos"]
            except (ValueError, KeyError):
                raise ErrorFuente(f"{fuente}: caché inválida; ejecutar con --refrescar.") from None
        if self.sin_red:
            raise ErrorFuente(f"{fuente}: falta respuesta en caché para la ejecución sin red.")
        request = Request(url, data=data, headers={
            "Accept": "application/json", "User-Agent": self.config.user_agent, **(headers or {}),
        })
        # Máximo aproximado de tres solicitudes por segundo, también para IGDB.
        for intento in range(3):
            wait = 0.35 - (time.monotonic() - self.ultima_peticion.get(fuente, 0))
            if wait > 0:
                time.sleep(wait)
            self.ultima_peticion[fuente] = time.monotonic()
            try:
                with urlopen(request, timeout=25) as response:
                    payload = json.load(response)
                break
            except HTTPError as exc:
                exc.close()
                if exc.code == 429 or 500 <= exc.code <= 599:
                    if intento < 2:
                        # Esperas cortas y acotadas; nunca copiar el cuerpo de error.
                        time.sleep(1 + intento)
                        continue
                raise ErrorFuente(f"{fuente}: HTTP {exc.code}.") from None
            except (URLError, TimeoutError, OSError):
                raise ErrorFuente(f"{fuente}: error de conexión o tiempo agotado.") from None
            except (ValueError, UnicodeError):
                raise ErrorFuente(f"{fuente}: respuesta JSON inválida.") from None
        if cache:
            self.cache_dir.mkdir(parents=True, exist_ok=True)
            document = {"fuente": fuente, "consultado_utc": datetime.now(timezone.utc).isoformat(),
                        "datos": sin_credenciales(payload, self.config)}
            path.write_text(json.dumps(document, ensure_ascii=False, indent=2), encoding="utf-8")
        return payload


def nombre_normalizado(value):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", value).casefold() if c.isalnum())


def steam_id_url(url):
    parsed = urlparse(url)
    parts = parsed.path.strip("/").split("/")
    if parsed.hostname == "store.steampowered.com" and len(parts) >= 2 and parts[0] == "app":
        return parts[1] if parts[1].isdigit() else None
    return None


class Steam:
    def __init__(self, http):
        self.http = http

    def verificar(self):
        result = self.http.json("steam", "webapi-catalogo-v1",
            "https://api.steampowered.com/IStoreService/GetAppList/v1/?max_results=1",
            headers={"x-webapi-key": self.http.config.steam_key})
        if not result.get("response", {}).get("apps"):
            raise ErrorFuente("steam: no se pudo verificar Steam Web API.")

    def juego(self, steam_id):
        # Store appdetails es un servicio adicional, sin contrato documentado en Steamworks.
        payload = self.http.json("steam", f"appdetails:{steam_id}:en:us",
            "https://store.steampowered.com/api/appdetails?" +
            urlencode({"appids": steam_id, "l": "english", "cc": "us"}))
        result = payload.get(steam_id, {})
        data = result.get("data", {})
        if not result.get("success") or str(data.get("steam_appid")) != steam_id or data.get("type") != "game":
            raise ErrorFuente("steam: el App ID no corresponde a un juego verificable.")
        return data


class IGDB:
    CAMPOS_CATALOGO = (
        "name,url,summary,first_release_date,game_type,cover.image_id,screenshots.image_id,"
        "genres.name,platforms.name,platforms.platform_family.name,game_modes.name,"
        "involved_companies.company.name,involved_companies.developer,involved_companies.publisher"
    )

    def __init__(self, http):
        self.http = http
        self.token = None
        self.steam_source = None
        self.expira = 0

    def consulta(self, endpoint, body):
        # Consultar primero la caché; la reproducción sin red no necesita credenciales.
        if self.http.sin_red:
            return self.http.json("igdb", endpoint + ":" + body, "https://api.igdb.com/v4/" + endpoint)
        if not self.token or time.monotonic() >= self.expira:
            cfg = self.http.config
            response = self.http.json("twitch", "token", "https://id.twitch.tv/oauth2/token",
                data=urlencode({"client_id": cfg.igdb_client_id, "client_secret": cfg.igdb_client_secret,
                                "grant_type": "client_credentials"}).encode(),
                headers={"Content-Type": "application/x-www-form-urlencoded"}, cache=False)
            self.token = response.get("access_token")
            if not self.token:
                raise ErrorFuente("igdb: no se pudo obtener el token de Twitch.")
            self.expira = time.monotonic() + max(0, response.get("expires_in", 0) - 60)
        return self.http.json("igdb", endpoint + ":" + body, "https://api.igdb.com/v4/" + endpoint,
            data=body.encode(), headers={"Client-ID": self.http.config.igdb_client_id,
                "Authorization": "Bearer " + self.token, "Content-Type": "text/plain"})

    def juego(self, steam_id):
        if self.steam_source is None:
            sources = self.consulta("external_game_sources", 'fields id,name; where name = "Steam"; limit 10;')
            if len(sources) != 1:
                raise ErrorFuente("igdb: no se identificó una fuente Steam única.")
            self.steam_source = int(sources[0]["id"])
        records = self.consulta("external_games",
            f'fields uid,game; where external_game_source = {self.steam_source} & uid = "{steam_id}"; limit 100;')
        ids = {int(row["game"]) for row in records if str(row.get("uid")) == steam_id and row.get("game")}
        if len(ids) != 1:
            raise ErrorFuente("igdb: App ID sin correspondencia única; requiere revisión.")
        identifier = ids.pop()
        games = self.consulta("games", "fields name,url,summary,genres.name,platforms.name,game_modes.name,"
            "involved_companies.company.name,involved_companies.developer,involved_companies.publisher; "
            f"where id = {identifier}; limit 1;")
        if len(games) != 1:
            raise ErrorFuente("igdb: no se recuperó la ficha verificada.")
        return games[0]

    def fichas(self, ids):
        """Fichas por ID de IGDB, en lotes acotados; no identifica juegos por nombre."""
        ids = sorted({int(value) for value in ids})
        games = []
        for start in range(0, len(ids), 50):
            values = ",".join(map(str, ids[start:start + 50]))
            games.extend(self.consulta("games",
                f"fields {self.CAMPOS_CATALOGO}; where id = ({values}); limit 50;"))
        return games

    def descubrir(self, tipo, fecha_corte, *, genero=None, offset=0, limite=50):
        if not 1 <= limite <= 50 or offset < 0:
            raise ValueError("Paginación de IGDB inválida.")
        filters = (f"game_type = {int(tipo)} & first_release_date <= {int(fecha_corte)}"
                   " & cover != null & genres != null & platforms != null & summary != null")
        if genero is not None:
            filters += f" & genres = ({int(genero)})"
        return self.consulta("games", f"fields {self.CAMPOS_CATALOGO}; where {filters}; "
            f"sort total_rating_count desc; limit {limite}; offset {offset};")

    def enlaces_steam(self, *, steam_ids=None, game_ids=None):
        """Correspondencias explícitas de external_games, conservando ambigüedades."""
        if self.steam_source is None:
            sources = self.consulta("external_game_sources", 'fields id,name; where name = "Steam"; limit 10;')
            if len(sources) != 1:
                raise ErrorFuente("igdb: no se identificó una fuente Steam única.")
            self.steam_source = int(sources[0]["id"])
        values = sorted(set(steam_ids if steam_ids is not None else game_ids or []), key=str)
        records = []
        for start in range(0, len(values), 50):
            batch = values[start:start + 50]
            if steam_ids is not None:
                # Sólo IDs numéricos; no interpolar texto del usuario en APICalypse.
                if any(not str(value).isdigit() for value in batch):
                    raise ValueError("Steam App ID inválido.")
                clause = "uid = (" + ",".join(json.dumps(str(value)) for value in batch) + ")"
            else:
                clause = "game = (" + ",".join(str(int(value)) for value in batch) + ")"
            for offset in range(0, 5000, 500):
                page = self.consulta("external_games", "fields uid,game; "
                    f"where external_game_source = {self.steam_source} & {clause}; "
                    f"sort id asc; limit 500; offset {offset};")
                records.extend(page)
                if len(page) < 500:
                    break
            else:
                raise ErrorFuente("igdb: demasiadas correspondencias Steam; requiere revisión.")
        return records


class RAWG:
    def __init__(self, http):
        self.http = http

    def consulta(self, endpoint, params=None):
        params = params or {}
        logical = endpoint + ":" + json.dumps(params, sort_keys=True)
        return self.http.json("rawg", logical, "https://api.rawg.io/api/" + endpoint + "?" +
            urlencode({**params, "key": self.http.config.rawg_key}))

    def juego(self, steam_id, nombre):
        candidates = self.consulta("games", {"search": nombre, "search_exact": "true", "page_size": 5})
        matches = []
        for candidate in candidates.get("results", []):
            identifier = int(candidate["id"])
            found = False
            for page in range(1, 4):
                stores = self.consulta(f"games/{identifier}/stores", {"page": page, "page_size": 20})
                if any(steam_id_url(row.get("url", "")) == steam_id for row in stores.get("results", [])):
                    found = True
                    break
                if not stores.get("next"):
                    break
            if found:
                matches.append(identifier)
        if len(set(matches)) != 1:
            raise ErrorFuente("rawg: búsqueda sin coincidencia única de URL Steam; requiere revisión.")
        return self.consulta(f"games/{matches[0]}")


class Wikidata:
    def __init__(self, http):
        self.http = http

    def juegos(self, ids):
        values = " ".join(json.dumps(value) for value in sorted(ids))
        query = ('PREFIX wdt: <http://www.wikidata.org/prop/direct/> '
            'PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> '
            'SELECT ?item ?steam ?nombre WHERE { VALUES ?steam { ' + values + ' } '
            '?item wdt:P1733 ?steam . OPTIONAL { ?item rdfs:label ?nombre . FILTER(LANG(?nombre) = "en") } }')
        payload = self.http.json("wikidata", self.http.config.wikidata_endpoint + ":" + query,
            self.http.config.wikidata_endpoint + "?" + urlencode({"query": query, "format": "json"}),
            headers={"Accept": "application/sparql-results+json"})
        result = {identifier: [] for identifier in ids}
        for binding in payload.get("results", {}).get("bindings", []):
            identifier = binding["steam"]["value"]
            uri = binding["item"]["value"]
            if identifier in result and uri.startswith("http://www.wikidata.org/entity/Q"):
                result[identifier].append({"uri": uri, "nombre": binding.get("nombre", {}).get("value", "")})
        return result
