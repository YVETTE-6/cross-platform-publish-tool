import json
import re
from pathlib import Path

import httpx

from app.config import DATA_DIR

CONFIG_PATH = DATA_DIR / "ai_config.json"

_IMG_PATTERN = re.compile(r'!\[([^\]]*)\]\(([^)]+)\)')


def _protect_images(content: str) -> tuple[str, dict[str, str]]:
    mapping: dict[str, str] = {}
    counter = 0

    def replacer(m: re.Match) -> str:
        nonlocal counter
        placeholder = f"__IMG_{counter}__"
        mapping[placeholder] = m.group(0)
        counter += 1
        return placeholder

    protected = _IMG_PATTERN.sub(replacer, content)
    return protected, mapping


def _restore_images(content: str, mapping: dict[str, str]) -> str:
    for placeholder, original in mapping.items():
        content = content.replace(placeholder, original)
    return content


PLATFORM_PROMPTS = {
    "zhihu": "你是一个知乎专栏内容优化专家。请将以下内容改写为适合知乎平台的风格：使用专业深度的表达方式，逻辑清晰，适当添加小标题（用##标记），段落3-5句，信息密度高。保留Markdown格式，保持原文核心观点不变。直接输出改写后的内容，不要加任何解释。",
    "bilibili": "你是一个B站专栏内容优化专家。请将以下内容改写为适合B站平台的风格：使用轻松活泼的语气，短句为主，段落1-2句，适当加网络用语。保留Markdown格式，保持原文核心观点不变。直接输出改写后的内容，不要加任何解释。",
    "weixin": "你是一个微信公众号内容优化专家。请将以下内容改写为适合微信公众号的风格：开头加吸引人的引导语，段落清晰每段2-4句，适当加粗关键信息，语气亲切但不失专业。保留Markdown格式，保持原文核心观点不变。直接输出改写后的内容，不要加任何解释。",
    "xiaohongshu": "你是一个小红书内容优化专家。请将以下内容改写为适合小红书平台的风格：使用种草分享的语气，多用感叹号和emoji，短句为主每段1-2句，适当添加话题标签。用纯文本不要用Markdown标记。保持原文核心观点不变。直接输出改写后的内容，不要加任何解释。",
}


def _load_config() -> dict:
    if CONFIG_PATH.exists():
        return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    return {}


def _save_config(config: dict):
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    CONFIG_PATH.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding="utf-8")


def get_api_key() -> str | None:
    config = _load_config()
    return config.get("api_key")


def set_api_key(api_key: str):
    config = _load_config()
    config["api_key"] = api_key
    _save_config(config)


async def polish_content(content: str, platform: str) -> str:
    api_key = get_api_key()
    if not api_key:
        raise ValueError("未配置 AI API Key，请在设置中填写")

    prompt = PLATFORM_PROMPTS.get(platform)
    if not prompt:
        raise ValueError(f"平台 {platform} 暂不支持 AI 润色")

    protected_content, img_mapping = _protect_images(content)

    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(
            "https://api.deepseek.com/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": "deepseek-chat",
                "messages": [
                    {"role": "system", "content": prompt},
                    {"role": "user", "content": protected_content},
                ],
                "temperature": 0.7,
                "max_tokens": 4096,
            },
        )
        resp.raise_for_status()
        data = resp.json()
        result = data["choices"][0]["message"]["content"]
        return _restore_images(result, img_mapping)
