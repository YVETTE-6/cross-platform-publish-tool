import re
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, HTTPException
from fastapi.responses import HTMLResponse

from app.config import TEMPLATES_DIR, MOCK_OUTPUT_DIR

router = APIRouter(prefix="/api/mock-preview", tags=["mock-preview"])

PLATFORM_TEMPLATES = {
    "xiaohongshu": TEMPLATES_DIR / "xiaohongshu.html",
}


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
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def _render_xiaohongshu(template: str, article: dict) -> str:
    title = article.get("title", "")
    content_md = article.get("content_markdown", "")
    tags = article.get("tags", [])
    images = article.get("images", [])
    author = article.get("author_name", "帅哥")
    date = article.get("created_at", "")

    plain_text = _md_to_plain(content_md)

    lines = plain_text.split('\n')
    content_lines = []
    for line in lines:
        tag_match = re.findall(r'#(\S+)', line)
        for t in tag_match:
            line = line.replace(f'#{t}', f'<span class="tag">#{t}</span>')
        content_lines.append(line)
    content_html = '<br>'.join(content_lines)

    images_html = ""
    carousel_dots = ""
    if images:
        for i, img in enumerate(images):
            encoded_path = quote(img, safe='')
            images_html += f'<img src="/api/images/file?path={encoded_path}" alt="" style="{"display:block" if i==0 else "display:none"}">'
        dots = ''.join(f'<span class="dot{" active" if i==0 else ""}"></span>' for i in range(len(images)))
        carousel_dots = f'<div class="carousel-dots">{dots}</div>'
    else:
        images_html = '<div style="width:100%;height:100%;display:flex;align-items:center;justify-content:center;color:#999;font-size:14px;">暂无图片</div>'

    tags_html = ''.join(f'<span class="tag-chip">#{t}</span>' for t in tags)

    html = template
    html = html.replace('%title%', title)
    html = html.replace('%content_html%', content_html)
    html = html.replace('%images_html%', images_html)
    html = html.replace('%carousel_dots%', carousel_dots)
    html = html.replace('%tags_html%', tags_html)
    html = html.replace('%author_name%', author)
    html = html.replace('%avatar_letter%', author[0] if author else '用')
    html = html.replace('%date%', date[:10] if date else '')
    return html


@router.post("")
async def generate_preview(body: dict):
    platform = body.get("platform", "xiaohongshu")
    article = body.get("article", {})

    tpl_path = PLATFORM_TEMPLATES.get(platform)
    if not tpl_path or not tpl_path.exists():
        raise HTTPException(404, f"平台 {platform} 的模板不存在")

    template = tpl_path.read_text(encoding="utf-8")

    if platform == "xiaohongshu":
        html = _render_xiaohongshu(template, article)
    else:
        raise HTTPException(400, f"平台 {platform} 暂不支持预览")

    MOCK_OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = MOCK_OUTPUT_DIR / f"{platform}_preview.html"
    out_path.write_text(html, encoding="utf-8")

    return {"ok": True, "url": f"/api/mock-preview/file/{platform}"}


@router.get("/file/{platform}")
async def get_preview_file(platform: str):
    out_path = MOCK_OUTPUT_DIR / f"{platform}_preview.html"
    if not out_path.exists():
        raise HTTPException(404, "预览文件不存在")
    return HTMLResponse(out_path.read_text(encoding="utf-8"))
