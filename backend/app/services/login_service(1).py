import asyncio
import time
import traceback
from pathlib import Path
from threading import Thread

from patchright.async_api import async_playwright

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


async def _login_coroutine(session_id: str, platform: str):
    config = PLATFORM_LOGIN_CONFIG[platform]
    storage_path = get_storage_path(platform)

    pw = await async_playwright().start()
    try:
        launch_kwargs = {"headless": False}
        if CHROME_PATH:
            launch_kwargs["executable_path"] = CHROME_PATH
        browser = await pw.chromium.launch(**launch_kwargs)
        context = await browser.new_context(
            storage_state=str(storage_path) if storage_path.exists() else None,
        )
        page = await context.new_page()
        await page.goto(config["url"], timeout=30000)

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
    finally:
        try:
            await browser.close()
        except Exception:
            pass
        await pw.stop()


def _login_thread(session_id: str, platform: str):
    loop = asyncio.ProactorEventLoop()
    try:
        loop.run_until_complete(_login_coroutine(session_id, platform))
    except Exception as e:
        tb = traceback.format_exc()
        _login_sessions[session_id]["status"] = "error"
        _login_sessions[session_id]["error"] = f"{repr(e)}\n{tb}"
    finally:
        loop.close()


def start_browser_login(platform: str) -> str:
    session_id = f"{platform}_{int(time.time())}"
    _login_sessions[session_id] = {
        "platform": platform,
        "status": "starting",
        "started_at": time.time(),
    }
    t = Thread(target=_login_thread, args=(session_id, platform), daemon=True)
    t.start()
    return session_id


def get_login_status(session_id: str) -> dict | None:
    session = _login_sessions.get(session_id)
    if session:
        return {k: v for k, v in session.items() if k not in ("page", "context")}
    return None
