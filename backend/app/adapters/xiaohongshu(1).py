import asyncio
import re

from patchright.async_api import Page, BrowserContext

from app.adapters.base import PlatformAdapter, AuthResult, PublishResult
from app.services.browser import new_context, get_storage_path, run_on_pw_loop

XHS_LOGIN_URL = "https://creator.xiaohongshu.com/login"
XHS_PUBLISH_NOTE_URL = "https://creator.xiaohongshu.com/publish/publish?from=homepage&target=image"
XHS_PUBLISH_SUCCESS_URL_PATTERN = "**/publish/success?**"
XHS_LOGIN_BOX_SELECTOR = "div[class*='login-box']"


def _md_to_plain(md: str) -> str:
    text = re.sub(r'!\[([^\]]*)\]\([^)]+\)', '', md)
    text = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
    text = re.sub(r'^#{1,6}\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    text = re.sub(r'\*(.+?)\*', r'\1', text)
    text = re.sub(r'`(.+?)`', r'\1', text)
    text = re.sub(r'```[\s\S]*?```', '', text)
    text = re.sub(r'^>\s?', '', text, flags=re.MULTILINE)
    text = re.sub(r'^[-*+]\s+', '• ', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


class XiaohongshuAdapter(PlatformAdapter):
    platform_id = "xiaohongshu"
    platform_name = "小红书"

    async def _get_context(self, headless: bool = True) -> BrowserContext:
        storage_path = get_storage_path("xiaohongshu")
        return await new_context(storage_state=str(storage_path), headless=headless)

    async def _is_logged_in(self, page: Page) -> bool:
        if page.url.startswith(XHS_LOGIN_URL):
            return False
        login_box = page.locator(XHS_LOGIN_BOX_SELECTOR).first
        if not await login_box.count():
            return True
        try:
            return not await login_box.is_visible()
        except Exception:
            return True

    async def _check_auth_impl(self) -> AuthResult:
        storage_path = get_storage_path("xiaohongshu")
        context = await self._get_context(headless=True)
        try:
            page = await context.new_page()
            await page.goto(XHS_PUBLISH_NOTE_URL)
            await page.wait_for_timeout(3000)

            if await self._is_logged_in(page):
                return AuthResult(ok=True, message="已登录")
            return AuthResult(ok=False, message="Cookie已过期，请重新扫码登录")
        finally:
            await context.close()

    async def check_auth(self) -> AuthResult:
        storage_path = get_storage_path("xiaohongshu")
        if not storage_path.exists():
            return AuthResult(ok=False, message="未登录小红书，请先扫码登录")

        try:
            return await asyncio.wrap_future(
                run_on_pw_loop(self._check_auth_impl()),
                loop=asyncio.get_event_loop(),
            )
        except Exception as e:
            return AuthResult(ok=False, message=f"检查登录状态失败: {repr(e)}")

    async def start_login(self) -> dict:
        context = await self._get_context(headless=False)
        page = await context.new_page()
        await page.goto(XHS_LOGIN_URL)
        await page.wait_for_timeout(3000)

        loading = page.locator('[data-testid="loading"]')
        try:
            await loading.wait_for(state="hidden", timeout=15000)
        except Exception:
            pass

        login_box = page.locator(XHS_LOGIN_BOX_SELECTOR).first
        await login_box.wait_for(state="visible", timeout=30000)

        scan_text = login_box.locator("div:has-text('扫一扫')").first
        if not await scan_text.count():
            switch_img = login_box.locator("img[class*='css-']").first
            if await switch_img.count():
                try:
                    await switch_img.click(timeout=10000)
                    await asyncio.sleep(2)
                except Exception:
                    pass

        qrcode_img = page.locator('.login-box-container').get_by_text("APP扫一扫登录").filter(visible=True).locator("xpath=..//following-sibling::div//img").nth(0)
        if not await qrcode_img.count():
            qrcode_img = page.locator(f"{XHS_LOGIN_BOX_SELECTOR} img[src^='data:image']").first
        if not await qrcode_img.count():
            qrcode_img = page.locator(f"{XHS_LOGIN_BOX_SELECTOR} img").first

        await qrcode_img.wait_for(state="visible", timeout=15000)
        qrcode_src = await qrcode_img.get_attribute("src")

        if not qrcode_src:
            await context.close()
            return {"success": False, "message": "未找到二维码"}

        return {
            "success": True,
            "qrcode_data_url": qrcode_src,
            "context_id": id(context),
            "_context": context,
            "_page": page,
        }

    async def poll_login(self, context: BrowserContext, page: Page, timeout: int = 120) -> bool:
        for _ in range(timeout // 2):
            if await self._is_logged_in(page):
                await asyncio.sleep(2)
                storage_path = get_storage_path("xiaohongshu")
                storage_path.parent.mkdir(parents=True, exist_ok=True)
                await context.storage_state(path=str(storage_path))
                return True
            await asyncio.sleep(2)
        return False

    async def upload_image(self, image_path: str) -> str:
        return image_path

    async def _publish_impl(self, article: dict) -> PublishResult:
        storage_path = get_storage_path("xiaohongshu")
        context = await self._get_context(headless=True)
        try:
            page = await context.new_page()
            await page.goto(XHS_PUBLISH_NOTE_URL, timeout=30000)
            await page.wait_for_timeout(3000)

            if not await self._is_logged_in(page):
                return PublishResult(success=False, error="Cookie已过期，请重新登录")

            images = article.get("images", [])
            if not images:
                return PublishResult(success=False, error="小红书需要至少一张图片")

            upload_input = page.locator('input[type="file"]').first
            await upload_input.wait_for(state="attached", timeout=30000)
            await upload_input.set_input_files(images)
            await page.wait_for_timeout(3000)

            title_input = page.locator('input[placeholder*="填写标题"]').first
            await title_input.wait_for(state="visible", timeout=60000)

            title = article.get("title", "")[:20]
            await title_input.fill(title)

            desc_text = _md_to_plain(article.get("content_markdown", article.get("title", "")))
            desc_input = page.locator('p[data-placeholder*="输入正文描述"]')
            await desc_input.click(timeout=10000)
            await page.keyboard.type(desc_text[:1000], delay=10)

            tags = article.get("tags", [])
            for tag in tags[:10]:
                try:
                    await page.keyboard.type(f"#{tag}", delay=30)
                    topic_container = page.locator('#creator-editor-topic-container')
                    await topic_container.wait_for(state="visible", timeout=5000)
                    first_item = topic_container.locator('.item').first
                    await first_item.wait_for(state="visible", timeout=3000)
                    await first_item.click()
                    await asyncio.sleep(0.5)
                except Exception:
                    await page.keyboard.press("Space")
                    await asyncio.sleep(0.3)

            publish_btn = page.locator('button:has-text("发布")').first
            await publish_btn.wait_for(state="visible", timeout=30000)

            for _ in range(5):
                try:
                    await publish_btn.click(timeout=5000)
                    await page.wait_for_url(
                        XHS_PUBLISH_SUCCESS_URL_PATTERN,
                        timeout=10000,
                    )
                    await context.storage_state(path=str(storage_path))
                    return PublishResult(success=True, post_id="published")
                except Exception:
                    await asyncio.sleep(1)
                    if "success" in page.url:
                        await context.storage_state(path=str(storage_path))
                        return PublishResult(success=True, post_id="published")
            return PublishResult(success=False, error=f"发布超时，当前URL: {page.url}")

        except Exception as e:
            return PublishResult(success=False, error=str(e))
        finally:
            await context.close()

    async def publish(self, article: dict, draft: bool = True) -> PublishResult:
        storage_path = get_storage_path("xiaohongshu")
        if not storage_path.exists():
            return PublishResult(success=False, error="未登录小红书")

        try:
            return await asyncio.wrap_future(
                run_on_pw_loop(self._publish_impl(article)),
                loop=asyncio.get_event_loop(),
            )
        except Exception as e:
            return PublishResult(success=False, error=str(e))
