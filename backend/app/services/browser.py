import asyncio
from pathlib import Path
from patchright.async_api import async_playwright, Browser, BrowserContext, Playwright

from app.config import COOKIES_DIR

_playwright: Playwright | None = None
_browser: Browser | None = None

CHROME_PATH = r"C:\Users\26415\AppData\Local\ms-playwright\chrome-win64\chrome.exe"


async def get_playwright() -> Playwright:
    global _playwright
    if _playwright is None:
        _playwright = await async_playwright().start()
    return _playwright


async def get_browser(headless: bool = True) -> Browser:
    global _browser
    if _browser is None or not _browser.is_connected():
        pw = await get_playwright()
        _browser = await pw.chromium.launch(headless=headless, executable_path=CHROME_PATH)
    return _browser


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


async def close_browser():
    global _browser, _playwright
    if _browser:
        await _browser.close()
        _browser = None
    if _playwright:
        await _playwright.stop()
        _playwright = None
