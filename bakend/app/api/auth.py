from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.adapters import registry
from app.services.cookie import save_cookies
from app.services.login_service import start_browser_login, get_login_status

router = APIRouter(prefix="/api/auth", tags=["auth"])


class CookieImport(BaseModel):
    cookies: list[dict]


@router.post("/{platform}/login")
async def import_cookies(platform: str, body: CookieImport):
    adapter = registry.get(platform)
    if not adapter:
        raise HTTPException(404, f"平台 {platform} 不支持")
    save_cookies(platform, body.cookies)
    result = await adapter.check_auth()
    return {"ok": result.ok, "message": result.message, "account_name": result.account_name}


@router.get("/{platform}/status")
async def check_status(platform: str):
    adapter = registry.get(platform)
    if not adapter:
        raise HTTPException(404, f"平台 {platform} 不支持")
    result = await adapter.check_auth()
    return {"ok": result.ok, "message": result.message, "account_name": result.account_name}


@router.post("/{platform}/browser-login")
async def start_login(platform: str):
    adapter = registry.get(platform)
    if not adapter:
        raise HTTPException(404, f"平台 {platform} 不支持")
    session_id = start_browser_login(platform)
    return {"session_id": session_id, "message": "浏览器已打开，请在浏览器中完成登录"}


@router.get("/{platform}/browser-login/{session_id}")
async def poll_login(platform: str, session_id: str):
    session = get_login_status(session_id)
    if not session:
        raise HTTPException(404, "登录会话不存在或已过期")

    status = session["status"]
    if status == "success":
        adapter = registry.get(platform)
        if adapter:
            result = await adapter.check_auth()
            return {"status": "success", "message": "登录成功", "account_name": result.account_name}
        return {"status": "success", "message": "登录成功"}
    elif status == "error":
        return {"status": "error", "message": session.get("error", "登录失败")}
    elif status == "timeout":
        return {"status": "timeout", "message": "登录超时，请重试"}
    else:
        return {"status": "waiting", "message": "请在浏览器中完成登录..."}
