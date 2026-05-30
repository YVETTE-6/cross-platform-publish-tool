import uuid
from pathlib import Path

from fastapi import APIRouter, UploadFile, HTTPException
from fastapi.responses import FileResponse

from app.config import IMAGES_DIR

router = APIRouter(prefix="/api/images", tags=["images"])


@router.post("/upload")
async def upload_image(file: UploadFile):
    if not file.filename:
        raise HTTPException(400, "无文件")
    ext = Path(file.filename).suffix or ".png"
    filename = f"{uuid.uuid4().hex}{ext}"
    dest = IMAGES_DIR / filename
    dest.parent.mkdir(parents=True, exist_ok=True)
    content = await file.read()
    dest.write_bytes(content)
    return {"path": str(dest), "filename": filename}


@router.get("/file")
async def get_image(path: str):
    p = Path(path)
    if not p.exists() or not p.is_file():
        raise HTTPException(404, "图片不存在")
    return FileResponse(p)
