import asyncio
import os
import sys
from pathlib import Path
from threading import Thread

from patchright.async_api import async_playwright, Browser, BrowserContext

from app.config import COOKIES_DIR


def _find_chrome() -> str | None:
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env

    local = Path.home() / "AppData" / "Local" / "ms-playwright"
    if sys.platform == "win32" and local.is_dir():
        direct = local / "chrome-win64" / "chrome.exe"
        if direct.exists():
            return str(direct)
        for d in sorted(local.iterdir(), reverse=True):
            if d.name.startswith("chromium-"):
                exe = d / "chrome-win64" / "chrome.exe"
                if exe.exists():
                    return str(exe)

    return None


CHROME_PATH = _find_chrome()

_pw_loop: asyncio.AbstractEventLoop | None = None
_pw_thread: Thread | None = None


def _ensure_pw_loop():
    global _pw_loop, _pw_thread
    if _pw_loop is None or _pw_loop.is_closed():
        if sys.platform == "win32":
            _pw_loop = asyncio.ProactorEventLoop()
        else:
            _pw_loop = asyncio.new_event_loop()
        _pw_thread = Thread(target=_pw_loop.run_forever, daemon=True)
        _pw_thread.start()


def run_on_pw_loop(coro):
    _ensure_pw_loop()
    return asyncio.run_coroutine_threadsafe(coro, _pw_loop)


async def get_playwright():
    return await async_playwright().start()


async def get_browser(headless: bool = True) -> Browser:
    pw = await get_playwright()
    kwargs = {"headless": headless}
    if CHROME_PATH:
        kwargs["executable_path"] = CHROME_PATH
    return await pw.chromium.launch(**kwargs)


async def new_context(storage_state: str | None = None, headless: bool = True) -> BrowserContext:
    browser = await get_browser(headless=headless)
    kwargs = {"permissions": ["geolocation"]}
    if storage_state and Path(storage_state).exists():
        kwargs["storage_state"] = storage_state
    context = await browser.new_context(**kwargs)
    await context.add_init_script("""
        (function() {
            const origAttachShadow = Element.prototype.attachShadow;
            Element.prototype.attachShadow = function() {
                return origAttachShadow.call(this, {mode: "open"});
            };
        })();
    """)
    return context


def get_storage_path(platform: str) -> Path:
    return COOKIES_DIR / f"{platform}_state.json"
