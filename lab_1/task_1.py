#!/usr/bin/env python3
#-*- coding: utf-8 -*-


import asyncio


store = {}
lock = asyncio.Lock()


async def set_value(key: str, value: str) -> str:
    async with lock:
        store[key] = value
    return "OK"


async def get_value(key: str) -> str:
    async with lock:
        return store.get(key, "NOT_FOUND")


async def handle_request(request: str) -> str:
    request_parts = request.split()

    print(f"Processing request: {request_parts}")

    match request_parts[0].upper():
        case "PING":
            return "PONG"
        case "ECHO":
            return request.lstrip("ECHO ")
        case "SET":
            if len(request_parts) < 3:
                return "ERR"
            return await set_value(request_parts[1], " ".join(request_parts[2:]))
        case "GET":
            if len(request_parts) != 2:
                return "ERR"
            return await get_value(request_parts[1])
        case _:
            return "ERR"

        
async def main(reader, writer):
    try:
        while True:
            request = await reader.readline()
            print(request.hex())
            if not request:
                break
            request = request.decode('ascii').rstrip("\n\r")
            
            response = await handle_request(request) + "\n"
            print(f"Sending response: {response}")

            writer.write(response.encode('ascii'))
            print(response.encode('ascii').hex())
            await writer.drain()
    except Exception as e:
        print(f"Error occurred: {e}")
    finally:
        writer.close()
        await writer.wait_closed()

async def app():
    server = await asyncio.start_server(
        main, 
        "0.0.0.0",
        9001
    )

    print(f"Server started on {server.sockets[0].getsockname()}")
          
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    asyncio.run(app())