"""Minimal ASGI request helper: exercises HTTP without an external test client."""
import asyncio
import json


def request(app, method, path, data=None, token=None, body=None, content_type=None):
    async def run():
        payload = body if body is not None else json.dumps(data).encode() if data is not None else b""
        headers = [(b"content-type", (content_type or "application/json").encode())]
        if token:
            headers.append((b"authorization", f"Bearer {token}".encode()))
        headers.append((b"content-length", str(len(payload)).encode()))
        messages = []
        delivered = False

        async def receive():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {"type": "http.request", "body": payload, "more_body": False}
            return {"type": "http.disconnect"}

        async def send(message):
            messages.append(message)

        scope = {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
            "method": method, "scheme": "http", "path": path, "raw_path": path.encode(),
            "query_string": b"", "root_path": "", "headers": headers,
            "client": ("127.0.0.1", 1234), "server": ("test", 80),
        }
        await app(scope, receive, send)
        start = next(item for item in messages if item["type"] == "http.response.start")
        result = b"".join(item.get("body", b"") for item in messages if item["type"] == "http.response.body")
        return start["status"], json.loads(result) if result else None
    return asyncio.run(run())
