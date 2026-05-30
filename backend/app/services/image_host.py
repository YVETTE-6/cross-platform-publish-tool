import json
import httpx
from pathlib import Path

from app.config import COOKIES_DIR


async def upload_to_bilibili(image_path: str) -> str:
    cookie_path = COOKIES_DIR / "bilibili.json"
    if not cookie_path.exists():
        raise ValueError("未找到B站Cookie")
    
    cookies = json.loads(cookie_path.read_text(encoding="utf-8"))
    cookie_header = "; ".join([f"{c['name']}={c['value']}" for c in cookies])
    csrf = None
    for c in cookies:
        if c["name"] == "bili_jct":
            csrf = c["value"]
            break
    if not csrf:
        raise ValueError("未找到bili_jct")
    
    path = Path(image_path)
    async with httpx.AsyncClient() as client:
        resp = await client.post(
            "https://api.bilibili.com/x/article/creative/article/upcover",
            headers={
                "Origin": "https://member.bilibili.com",
                "Referer": "https://member.bilibili.com/",
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Cookie": cookie_header,
            },
            data={"csrf": csrf},
            files={"binary": (path.name, path.read_bytes(), "image/png")},
            timeout=30,
        )
        resp.raise_for_status()
        result = resp.json()
        if result.get("code") != 0:
            raise ValueError(result.get("message", "上传失败"))
        return result["data"]["url"]
