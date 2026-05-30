import asyncio
import time
from pathlib import Path

from patchright.async_api import async_playwright, BrowserContext

from app.services.cookie import save_cookies
from app.services.browser import CHROME_PATH, get_storage_path

PLATFORM_LOGIN_CONFIG = {
    "zhihu": {
        "url": "https://www.zhihu.com/signin",
        "success_check": "url_not_contains",
        "success_value": "signin",
    },
    "bilibili": {
        "url": "https://passport.bilibili.com/login",
        "success_check": "url_contains",
        "success_value": "bilibili.com",
        "success_exclude": "passport.bilibili.com",
    },
    "weixin": {
        "url": "https://mp.weixin.qq.com/",
        "success_check": "url_contains",
        "success_value": "cgi-bin",
        "success_exclude": "",
    },
    "xiaohongshu": {
        "url": "https://creator.xiaohongshu.com/login",
        "success_check": "url_not_contains",
        "success_value": "login",
    },
}

_login_sessions: dict[str, dict] = {}


async def _detect_login(page, config: dict) -> bool:
    url = page.url
    check = config["success_check"]
    value = config["success_value"]
    exclude = config.get("success_exclude", "")

    if check == "url_not_contains":
        if value not in url and "login" in url:
            return False
        if value not in url:
            return True
    elif check == "url_contains":
        if value in url and exclude and exclude in url:
            return False
        if value in url:
            return True
    return False


async def _login_worker(session_id: str, platform: str):
    config = PLATFORM_LOGIN_CONFIG[platform]
    storage_path = get_storage_path(platform)

    pw = await async_playwright().start()
    try:
        browser = await pw.chromium.launch(
            headless=False,
            executable_path=CHROME_PATH,
        )
        context = await browser.new_context(
            storage_state=str(storage_path) if storage_path.exists() else None,
        )
        page = await context.new_page()
        await page.goto(config["url"], timeout=30000)

        _login_sessions[session_id]["page"] = page
        _login_sessions[session_id]["context"] = context
        _login_sessions[session_id]["status"] = "waiting"

        for _ in range(180):
            await asyncio.sleep(2)
            try:
                if await _detect_login(page, config):
                    await asyncio.sleep(2)
                    cookies = await context.cookies()
                    cookie_list = []
                    for c in cookies:
                        cookie_list.append({
                            "name": c["name"],
                            "value": c["value"],
                            "domain": c.get("domain", ""),
                            "path": c.get("path", "/"),
                            "expires": c.get("expires", -1),
                        })
                    save_cookies(platform, cookie_list)
                    storage_path.parent.mkdir(parents=True, exist_ok=True)
                    await context.storage_state(path=str(storage_path))
                    _login_sessions[session_id]["status"] = "success"
                    return
            except Exception:
                pass

        _login_sessions[session_id]["status"] = "timeout"
    except Exception as e:
        _login_sessions[session_id]["status"] = "error"
        _login_sessions[session_id]["error"] = str(e)
    finally:
        try:
            await browser.close()
        except Exception:
            pass
        await pw.stop()


def start_browser_login(platform: str) -> str:
    session_id = f"{platform}_{int(time.time())}"
    _login_sessions[session_id] = {
        "platform": platform,
        "status": "starting",
        "started_at": time.time(),
    }
    asyncio.get_event_loop().create_task(_login_worker(session_id, platform))
    return session_id


def get_login_status(session_id: str) -> dict | None:
    return _login_sessions.get(session_id)
