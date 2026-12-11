from dataclasses import dataclass, field
import os
from pathlib import Path
from urllib.parse import urlparse
from dotenv import dotenv_values


@dataclass(frozen=True)
class Settings:
    backend_origin: str = 'http://127.0.0.1:3000'
    ollama_origin: str = 'http://127.0.0.1:11435'
    modelo: str = 'lfm3:1.7b'
    timeout: int = 150
    cache_seconds: int = 120
    token: str = field(default='', repr=False)

    def __post_init__(self):
        for origin in (self.backend_origin, self.ollama_origin):
            url = urlparse(origin)
            if (url.scheme not in ('http', 'https') or not url.hostname or url.username or url.password
                    or url.path not in ('', '/') or url.query or url.fragment):
                raise ValueError('Los orígenes deben ser HTTP(S), sin rutas ni credenciales.')
        if not self.modelo.strip() or not 5 <= self.timeout <= 150 or not 0 <= self.cache_seconds <= 600:
            raise ValueError('Modelo o límites de tiempo inválidos.')

    @classmethod
    def cargar(cls, path=None):
        values = {**dotenv_values(path or Path(__file__).with_name('.env'),
                    encoding='utf-8-sig', interpolate=False), **os.environ}
        return cls(
            backend_origin=(values.get('LLM_BACKEND_ORIGIN') or cls.backend_origin).rstrip('/'),
            ollama_origin=(values.get('LLM_OLLAMA_ORIGIN') or cls.ollama_origin).rstrip('/'),
            modelo=values.get('LLM_MODELO') or cls.modelo,
            timeout=int(values.get('LLM_TIMEOUT_SEGUNDOS') or cls.timeout),
            cache_seconds=int(values.get('LLM_CACHE_SEGUNDOS') or cls.cache_seconds),
            token=values.get('INTERPRETADOR_TOKEN') or '',
        )
