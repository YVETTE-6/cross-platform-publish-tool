import json
from datetime import datetime, timezone
from pathlib import Path

from app.config import COOKIES_DIR


def _cookie_path(platform: str) -> Path:
    return COOKIES_DIR / f"{platform}.json"


def save_cookies(platform: str, cookies: list[dict]) -> None:
    path = _cookie_path(platform)
    path.write_text(json.dumps(cookies, ensure_ascii=False, indent=2), encoding="utf-8")


def load_cookies(platform: str) -> list[dict] | None:
    path = _cookie_path(platform)
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def cookies_to_header(cookies: list[dict]) -> str:
    return "; ".join(f"{c['name']}={c['value']}" for c in cookies)


def is_cookies_expired(cookies: list[dict], platform: str) -> bool:
    if platform == "zhihu":
        for c in cookies:
            if c["name"] == "z_c0":
                exp = c.get("expires", 0)
                if exp and exp < datetime.now(timezone.utc).timestamp():
                    return True
                return False
        return True
    return False
