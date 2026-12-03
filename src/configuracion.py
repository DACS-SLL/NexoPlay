"""Configuración de la importación; las credenciales nunca se imprimen."""
from dataclasses import dataclass, field
from pathlib import Path
import os
from urllib.parse import urlparse

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Configuracion:
    steam_key: str = field(default="", repr=False)
    igdb_client_id: str = field(default="", repr=False)
    igdb_client_secret: str = field(default="", repr=False)
    rawg_key: str = field(default="", repr=False)
    rawg_enabled: bool = False
    wikidata_enabled: bool = True
    wikidata_endpoint: str = "https://query.wikidata.org/sparql"
    user_agent: str = "NexoPlay/0.1 (https://github.com/DACS-SLL/NexoPlay)"

    @classmethod
    def cargar(cls, archivo=ROOT / ".env"):
        # Las variables del proceso tienen prioridad. No se modifica os.environ.
        values = {**dotenv_values(archivo, encoding="utf-8-sig", interpolate=False), **os.environ}

        def flag(key, default):
            value = str(values.get(key, default)).strip().lower()
            if value not in {"true", "false"}:
                raise ValueError(f"{key} debe ser true o false.")
            return value == "true"

        return cls(
            steam_key=values.get("STEAM_API_KEY") or "",
            igdb_client_id=values.get("IGDB_CLIENT_ID") or "",
            igdb_client_secret=values.get("IGDB_CLIENT_SECRET") or "",
            rawg_key=values.get("RAWG_API_KEY") or "",
            rawg_enabled=flag("RAWG_ENABLED", "false"),
            wikidata_enabled=flag("WIKIDATA_ENABLED", "true"),
            wikidata_endpoint=values.get("WIKIDATA_SPARQL_ENDPOINT") or cls.wikidata_endpoint,
            user_agent=values.get("WIKIDATA_USER_AGENT") or cls.user_agent,
        )

    def validar(self):
        required = [("STEAM_API_KEY", self.steam_key), ("IGDB_CLIENT_ID", self.igdb_client_id),
                    ("IGDB_CLIENT_SECRET", self.igdb_client_secret)]
        if self.rawg_enabled:
            required.append(("RAWG_API_KEY", self.rawg_key))
        missing = [name for name, value in required if not value.strip()]
        if missing:
            raise ValueError("Faltan variables: " + ", ".join(missing))
        if self.wikidata_enabled:
            url = urlparse(self.wikidata_endpoint)
            if url.scheme != "https" or not url.hostname or url.username or url.password:
                raise ValueError("WIKIDATA_SPARQL_ENDPOINT debe ser una URL HTTPS sin credenciales.")
