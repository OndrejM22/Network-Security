import hashlib
from starlette.applications import Starlette
from starlette.responses import PlainTextResponse
from starlette.routing import Route


async def index(request):
    headers = {}
    if request.scope["http_version"] != "3":
        headers["Alt-Svc"] = 'h3=":4433"'
    return PlainTextResponse(headers=headers)


async def proto(request):
    ver = request.scope["http_version"]
    if ver == "3":
        return PlainTextResponse("HTTP/3")
    if ver == "2":
        return PlainTextResponse("HTTP/2")
    return PlainTextResponse("HTTP/1.1")


async def hash_body(request):
    body = await request.body() 
    digest = hashlib.sha256(body).hexdigest()
    return PlainTextResponse(digest)


app = Starlette(routes=[
    Route("/", index, methods=["GET"]),
    Route("/proto", proto, methods=["GET"]),
    Route("/hash", hash_body, methods=["POST"]),
])

# To run this app, use the command:
# uv run hypercorn task_4:app --bind 0.0.0.0:4433 --quic-bind 0.0.0.0:4433 --certfile server.crt --keyfile server.key