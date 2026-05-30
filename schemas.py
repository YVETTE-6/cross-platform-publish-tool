from datetime import datetime

from pydantic import BaseModel


class ArticleCreate(BaseModel):
    title: str
    content_markdown: str
    cover_image: str | None = None
    summary: str | None = None
    tags: list[str] = []
    images: list[str] = []


class ArticleUpdate(BaseModel):
    title: str | None = None
    content_markdown: str | None = None
    cover_image: str | None = None
    summary: str | None = None
    tags: list[str] | None = None
    images: list[str] | None = None


class ArticleOut(BaseModel):
    id: int
    title: str
    content_markdown: str
    content_html: str | None
    cover_image: str | None
    summary: str | None
    tags: list[str]
    images: list[str]
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PublishRequest(BaseModel):
    article_id: int
    platforms: list[str]
    draft: bool = True
    scheduled_at: datetime | None = None
    content_markdown: str | None = None


class PublishTaskOut(BaseModel):
    id: int
    article_id: int
    platform: str
    status: str
    is_draft: bool
    platform_post_id: str | None
    platform_post_url: str | None
    error_message: str | None
    scheduled_at: datetime | None
    created_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}
