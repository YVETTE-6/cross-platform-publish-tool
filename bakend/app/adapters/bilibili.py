import httpx
from pathlib import Path

from app.adapters.base import PlatformAdapter, AuthResult, PublishResult
from app.services.cookie import load_cookies, cookies_to_header


class BilibiliAdapter(PlatformAdapter):
    platform_id = "bilibili"
    platform_name = "B站专栏"

    HEADERS_BASE = {
        "Origin": "https://member.bilibili.com",
        "Referer": "https://member.bilibili.com/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }

    def _get_headers(self) -> dict:
        cookies = load_cookies("bilibili")
        if not cookies:
            return self.HEADERS_BASE
        return {**self.HEADERS_BASE, "Cookie": cookies_to_header(cookies)}

    def _get_csrf(self) -> str | None:
        cookies = load_cookies("bilibili")
        if not cookies:
            return None
        for c in cookies:
            if c["name"] == "bili_jct":
                return c["value"]
        return None

    async def check_auth(self) -> AuthResult:
        cookies = load_cookies("bilibili")
        if not cookies:
            return AuthResult(ok=False, message="未找到B站Cookie，请先导入")
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://api.bilibili.com/x/web-interface/nav",
                headers=self._get_headers(),
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                if data.get("code") == 0:
                    uname = data.get("data", {}).get("uname", "")
                    return AuthResult(ok=True, message="已登录", account_name=uname)
                return AuthResult(ok=False, message=data.get("message", "认证失败"))
            return AuthResult(ok=False, message=f"请求失败: {resp.status_code}")

    async def upload_image(self, image_path: str) -> str:
        path = Path(image_path)
        csrf = self._get_csrf()
        if not csrf:
            raise ValueError("缺少bili_jct Cookie，无法获取CSRF")
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.bilibili.com/x/article/creative/article/upcover",
                headers=self._get_headers(),
                data={"csrf": csrf},
                files={"binary": (path.name, path.read_bytes())},
                timeout=30,
            )
            resp.raise_for_status()
            result = resp.json()
            if result.get("code") != 0:
                raise ValueError(result.get("message", "上传封面失败"))
            return result.get("data", {}).get("url", "")

    async def publish(self, article: dict, draft: bool = True) -> PublishResult:
        csrf = self._get_csrf()
        if not csrf:
            return PublishResult(success=False, error="缺少bili_jct Cookie，无法获取CSRF")

        title = article["title"][:80]
        content = article["content_html"]
        uploaded_urls = article.get("uploaded_image_urls", [])

        async with httpx.AsyncClient() as client:
            form_data = {
                "tid": "4",
                "title": title,
                "content": content,
                "csrf": csrf,
                "save": "0" if draft else "1",
            }
            if uploaded_urls:
                form_data["image_urls"] = uploaded_urls[0]

            resp = await client.post(
                "https://api.bilibili.com/x/article/creative/draft/addupdate",
                headers=self._get_headers(),
                data=form_data,
                timeout=15,
            )
            resp.raise_for_status()
            result = resp.json()
            if result.get("code") != 0:
                return PublishResult(success=False, error=result.get("message", "创建草稿失败"))

            aid = result.get("data", {}).get("aid")
            if not aid:
                return PublishResult(success=False, error="未返回文章ID")

            return PublishResult(
                success=True,
                post_id=str(aid),
                post_url=f"https://member.bilibili.com/platform/upload/text/edit?aid={aid}",
            )
