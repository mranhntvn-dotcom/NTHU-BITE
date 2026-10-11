from fastapi.responses import JSONResponse


class BodyLimitMiddleware:
    """Bound JSON/base64 and chunk bookkeeping before framework parsing."""

    def __init__(self, app, maximum=3_000_000):
        self.app, self.maximum = app, maximum

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in {"POST", "PATCH", "PUT"}:
            return await self.app(scope, receive, send)
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > self.maximum:
                response = JSONResponse(
                    status_code=413,
                    content={"error": {"code": "413", "message": "Request is too large"}},
                    headers={"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff"},
                )
                return await response(scope, receive, send)
            body.extend(chunk)
            if not message.get("more_body", False):
                break
        pending = True

        async def replay():
            nonlocal pending
            if pending:
                pending = False
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        await self.app(scope, replay, send)
