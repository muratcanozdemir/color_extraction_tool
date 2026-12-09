"""The web app: upload an image, then view its palette."""

import hashlib
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request, UploadFile
from fastapi import Path as PathParam
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from .extraction import MAX_COLORS
from .settings import Settings
from .storage import Storage, get_storage, image_key
from .worker import process_image

app = FastAPI(title="color-extraction-tool")
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")

ImageId = PathParam(pattern="^[0-9a-f]{64}$")
NColors = PathParam(ge=1, le=MAX_COLORS)


def sniff_content_type(data: bytes) -> str | None:
    """Identify a JPEG, PNG or WebP by its first bytes; the client's claim is not trusted."""
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def get_max_upload_bytes() -> int:
    return Settings.from_env().max_upload_bytes


def find_result(storage: Storage, image_id: str, n_colors: int) -> dict:
    result = storage.get_result(image_id, n_colors)
    if result:
        return result
    if storage.get(image_key(image_id)) is None:
        raise HTTPException(404, "unknown image")
    return {"status": "pending"}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(request, "index.html", {"max_colors": MAX_COLORS})


@app.get("/health")
def health(storage: Storage = Depends(get_storage)):
    if not storage.client.bucket_exists(storage.bucket):
        raise HTTPException(503, "bucket is missing")
    return {"status": "healthy"}


@app.post("/extract", status_code=202)
def extract(
    request: Request,
    file: UploadFile,
    n_colors: int = Form(3, ge=1, le=MAX_COLORS),
    storage: Storage = Depends(get_storage),
    max_upload_bytes: int = Depends(get_max_upload_bytes),
):
    data = file.file.read(max_upload_bytes + 1)
    if len(data) > max_upload_bytes:
        raise HTTPException(413, f"image is larger than {max_upload_bytes} bytes")
    content_type = sniff_content_type(data)
    if content_type is None:
        raise HTTPException(415, "upload a JPEG, PNG or WebP image")

    image_id = hashlib.sha256(data).hexdigest()
    result = storage.get_result(image_id, n_colors)
    if not result or result["status"] != "done":
        storage.put(image_key(image_id), data, content_type)
        process_image.delay(image_id, n_colors)

    page = f"/results/{image_id}/{n_colors}"
    if "text/html" in request.headers.get("accept", ""):
        return RedirectResponse(page, status_code=303)
    body = {"image_id": image_id, "result_url": f"/api{page}", "page_url": page}
    return JSONResponse(body, status_code=202)


@app.get("/api/results/{image_id}/{n_colors}")
def result_json(
    image_id: str = ImageId,
    n_colors: int = NColors,
    storage: Storage = Depends(get_storage),
):
    return find_result(storage, image_id, n_colors)


@app.get("/results/{image_id}/{n_colors}", response_class=HTMLResponse)
def result_page(
    request: Request,
    image_id: str = ImageId,
    n_colors: int = NColors,
    storage: Storage = Depends(get_storage),
):
    result = find_result(storage, image_id, n_colors)
    context = {"image_id": image_id, "result": result}
    return templates.TemplateResponse(request, "results.html", context)


@app.get("/assets/{image_id}")
def asset(image_id: str = ImageId, storage: Storage = Depends(get_storage)):
    found = storage.get(image_key(image_id))
    if found is None:
        raise HTTPException(404, "unknown image")
    data, content_type = found
    headers = {
        "Cache-Control": "public, max-age=31536000, immutable",
        "X-Content-Type-Options": "nosniff",
    }
    return Response(data, media_type=content_type, headers=headers)
