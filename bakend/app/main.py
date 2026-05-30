from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from app.database import init_db
from app.api.articles import router as articles_router
from app.api.auth import router as auth_router
from app.api.images import router as images_router
from app.api.mock_preview import router as mock_preview_router
from app.api.publish import router as publish_router
from app.api.ai import router as ai_router
from app.adapters import registry
from app.adapters.zhihu import ZhihuAdapter
from app.adapters.bilibili import BilibiliAdapter
from app.adapters.weixin import WeixinAdapter
from app.adapters.xiaohongshu import XiaohongshuAdapter


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    registry.register(ZhihuAdapter())
    registry.register(BilibiliAdapter())
    registry.register(WeixinAdapter())
    registry.register(XiaohongshuAdapter())
    yield


app = FastAPI(
    title="多平台内容发布工具",
    lifespan=lifespan,
    swagger_ui_parameters={
        "swagger_ui_css_url": "https://cdn.bootcdn.net/ajax/libs/swagger-ui/5.11.0/swagger-ui.min.css",
        "swagger_ui_js_url": "https://cdn.bootcdn.net/ajax/libs/swagger-ui/5.11.0/swagger-ui-bundle.js",
    },
)
app.include_router(articles_router)
app.include_router(auth_router)
app.include_router(images_router)
app.include_router(mock_preview_router)
app.include_router(publish_router)
app.include_router(ai_router)


@app.get("/")
async def root():
    return RedirectResponse("/docs")
