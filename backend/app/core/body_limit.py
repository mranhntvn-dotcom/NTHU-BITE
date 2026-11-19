from fastapi.responses import JSONResponse

from app.core.image_policy import MAX_IMAGE_REQUEST_BYTES


class BodyLimitMiddleware:
    """Bound JSON/base64 and chunk bookkeeping before framework parsing."""

    def __init__(self, app, maximum=MAX_IMAGE_REQUEST_BYTES):
        self.app, self.maximum = app, maximum

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] not in {"POST", "PATCH", "PUT"}:
            return await self.app(scope, receive, send)
        maximum = self.maximum
        body = bytearray()
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > maximum:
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
