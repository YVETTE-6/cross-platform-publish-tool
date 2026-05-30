import httpx
import re
import os
from pathlib import Path

from app.adapters.base import PlatformAdapter, AuthResult, PublishResult
from app.services.cookie import load_cookies, cookies_to_header, save_cookies, is_cookies_expired
from app.services.image_host import upload_to_bilibili


class ZhihuAdapter(PlatformAdapter):
    platform_id = "zhihu"
    platform_name = "知乎"

    HEADERS_BASE = {
        "x-requested-with": "fetch",
        "Referer": "https://zhuanlan.zhihu.com/",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    }

    def _get_headers(self) -> dict:
        cookies = load_cookies("zhihu")
        if not cookies:
            return self.HEADERS_BASE
        return {**self.HEADERS_BASE, "Cookie": cookies_to_header(cookies)}

    def _transform_content(self, html: str) -> str:
        html = re.sub(r'<img\s+([^>]*?)src=["\']([^"\']+)["\']([^>]*?)/?>',
                       r'<figure><img \1src="\2"\3/></figure>', html)
        html = re.sub(r'<pre><code(?:\s+class="language-(\w+)")?>(.*?)</code></pre>',
                       lambda m: f'<pre><code class="{m.group(1) or ""}">{m.group(2)}</code></pre>', html, flags=re.DOTALL)
        html = re.sub(r'\s+style="[^"]*"', '', html)
        return html

    async def check_auth(self) -> AuthResult:
        cookies = load_cookies("zhihu")
        if not cookies:
            return AuthResult(ok=False, message="未找到知乎Cookie，请先导入")
        if is_cookies_expired(cookies, "zhihu"):
            return AuthResult(ok=False, message="知乎Cookie已过期，请重新导入")
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                "https://www.zhihu.com/api/v4/me",
                headers=self._get_headers(),
                timeout=10,
            )
            if resp.status_code == 200:
                data = resp.json()
                return AuthResult(ok=True, message="已登录", account_name=data.get("name"))
            return AuthResult(ok=False, message=f"认证失败: {resp.status_code}")

    async def upload_image(self, image_path: str) -> str:
        remote_url = await upload_to_bilibili(image_path)
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://zhuanlan.zhihu.com/api/uploaded_images",
                headers=self._get_headers(),
                data={"url": remote_url, "source": "article"},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json().get("src", "")

    async def publish(self, article: dict, draft: bool = True) -> PublishResult:
        headers = self._get_headers()
        title = article["title"]
        content = self._transform_content(article["content_html"])
        uploaded_urls = article.get("uploaded_image_urls", [])

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://zhuanlan.zhihu.com/api/articles/drafts",
                headers=headers,
                json={"title": title, "content": "", "delta_time": 0},
                timeout=15,
            )
            resp.raise_for_status()
            draft_data = resp.json()
            draft_id = draft_data.get("id")

            if not draft_id:
                return PublishResult(success=False, error="创建草稿失败")

            patch_body = {"title": title, "content": content}
            if uploaded_urls:
                patch_body["titleImage"] = uploaded_urls[0]

            resp2 = await client.patch(
                f"https://zhuanlan.zhihu.com/api/articles/{draft_id}/draft",
                headers=headers,
                json=patch_body,
                timeout=15,
            )
            resp2.raise_for_status()

            if not draft:
                resp3 = await client.post(
                    f"https://zhuanlan.zhihu.com/api/articles/{draft_id}/publish",
                    headers=headers,
                    json={"column": None, "delta_time": 0},
                    timeout=15,
                )
                resp3.raise_for_status()
                pub_data = resp3.json()
                article_id = pub_data.get("id", draft_id)
                return PublishResult(
                    success=True,
                    post_id=str(article_id),
                    post_url=f"https://zhuanlan.zhihu.com/p/{article_id}",
                )

            return PublishResult(
                success=True,
                post_id=str(draft_id),
                post_url=f"https://zhuanlan.zhihu.com/p/{draft_id}/edit",
            )
