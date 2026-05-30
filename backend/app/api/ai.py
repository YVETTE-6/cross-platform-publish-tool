from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.services.ai_service import get_api_key, set_api_key, polish_content

router = APIRouter(prefix="/api/ai", tags=["ai"])


class ApiKeyRequest(BaseModel):
    api_key: str


class PolishRequest(BaseModel):
    content: str
    platform: str


@router.get("/config")
async def get_config():
    key = get_api_key()
    return {"configured": bool(key), "api_key_preview": f"{key[:8]}...{key[-4:]}" if key and len(key) > 12 else "***"}


@router.post("/config")
async def save_config(body: ApiKeyRequest):
    set_api_key(body.api_key.strip())
    return {"ok": True, "message": "API Key 已保存"}


@router.post("/polish")
async def polish(body: PolishRequest):
    if not body.content.strip():
        raise HTTPException(400, "内容不能为空")
    try:
        result = await polish_content(body.content, body.platform)
        return {"ok": True, "content": result}
    except ValueError as e:
        raise HTTPException(400, str(e))
    except Exception as e:
        raise HTTPException(500, f"AI 润色失败: {str(e)}")
