from contextlib import asynccontextmanager
import secrets
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
import httpx
from .catalogo import ServiceError
from .config import Settings
from .servicio import Entrada, Interprete


class LimiteCuerpo:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http' or scope['method'] != 'POST':
            return await self.app(scope, receive, send)
        messages, size = [], 0
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect':
                return
            size += len(message.get('body', b''))
            if size > 8192:
                response = JSONResponse({'error': {'codigo': 'CUERPO_DEMASIADO_GRANDE',
                    'mensaje': 'El cuerpo supera los 8 KB.'}}, status_code=413)
                return await response(scope, receive, send)
            messages.append(message)
            if not message.get('more_body', False):
                break
        async def replay():
            return messages.pop(0) if messages else await receive()
        await self.app(scope, replay, send)


def create_app(settings=None, client_factory=None):
    settings = settings or Settings.cargar()

    @asynccontextmanager
    async def lifespan(app):
        client = client_factory() if client_factory else httpx.AsyncClient(trust_env=False,
            timeout=settings.timeout, follow_redirects=False)
        async with client:
            app.state.interprete = Interprete(client, settings)
            yield

    app = FastAPI(title='Intérprete de NexoPlay', version='0.1.0', lifespan=lifespan)
    app.add_middleware(LimiteCuerpo)

    @app.exception_handler(ServiceError)
    async def service_error(_request, error):
        return JSONResponse({'error': {'codigo': error.codigo, 'mensaje': error.mensaje}}, status_code=error.status)

    @app.exception_handler(RequestValidationError)
    async def validation_error(_request, _error):
        return JSONResponse({'error': {'codigo': 'PARAMETROS_INVALIDOS',
            'mensaje': 'Envía sólo texto de 1 a 500 caracteres, sin caracteres de control.'}}, status_code=400)

    def autenticar(request):
        if settings.token and not secrets.compare_digest(request.headers.get('authorization', ''), 'Bearer ' + settings.token):
            raise ServiceError('NO_AUTORIZADO', 'No autorizado.', 401)

    @app.get('/salud')
    async def salud(request: Request):
        autenticar(request)
        return await request.app.state.interprete.salud()

    @app.post('/interpretar')
    async def interpretar(entrada: Entrada, request: Request):
        autenticar(request)
        return await request.app.state.interprete.interpretar(entrada.texto)

    return app


app = create_app()
