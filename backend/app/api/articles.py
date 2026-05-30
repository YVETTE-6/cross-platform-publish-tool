import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, delete as sa_delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Article, PublishTask, PublishLog
from app.schemas import ArticleCreate, ArticleUpdate, ArticleOut
from app.services.content import md_to_html

router = APIRouter(prefix="/api/articles", tags=["articles"])


def _article_to_out(a: Article) -> dict:
    return {
        "id": a.id,
        "title": a.title,
        "content_markdown": a.content_markdown,
        "content_html": a.content_html,
        "cover_image": a.cover_image,
        "summary": a.summary,
        "tags": json.loads(a.tags) if a.tags else [],
        "images": json.loads(a.images) if a.images else [],
        "created_at": a.created_at,
        "updated_at": a.updated_at,
    }


@router.post("", response_model=ArticleOut)
async def create_article(body: ArticleCreate, db: AsyncSession = Depends(get_db)):
    html = md_to_html(body.content_markdown)
    article = Article(
        title=body.title,
        content_markdown=body.content_markdown,
        content_html=html,
        cover_image=body.cover_image,
        summary=body.summary,
        tags=json.dumps(body.tags, ensure_ascii=False),
        images=json.dumps(body.images, ensure_ascii=False),
    )
    db.add(article)
    await db.commit()
    await db.refresh(article)
    return _article_to_out(article)


@router.get("", response_model=list[ArticleOut])
async def list_articles(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Article).order_by(Article.created_at.desc()))
    return [_article_to_out(a) for a in result.scalars()]


@router.get("/{article_id}", response_model=ArticleOut)
async def get_article(article_id: int, db: AsyncSession = Depends(get_db)):
    a = await db.get(Article, article_id)
    if not a:
        raise HTTPException(404, "文章不存在")
    return _article_to_out(a)


@router.put("/{article_id}", response_model=ArticleOut)
async def update_article(article_id: int, body: ArticleUpdate, db: AsyncSession = Depends(get_db)):
    a = await db.get(Article, article_id)
    if not a:
        raise HTTPException(404, "文章不存在")
    if body.title is not None:
        a.title = body.title
    if body.content_markdown is not None:
        a.content_markdown = body.content_markdown
        a.content_html = md_to_html(body.content_markdown)
    if body.cover_image is not None:
        a.cover_image = body.cover_image
    if body.summary is not None:
        a.summary = body.summary
    if body.tags is not None:
        a.tags = json.dumps(body.tags, ensure_ascii=False)
    if body.images is not None:
        a.images = json.dumps(body.images, ensure_ascii=False)
    await db.commit()
    await db.refresh(a)
    return _article_to_out(a)


@router.delete("/{article_id}")
async def delete_article(article_id: int, db: AsyncSession = Depends(get_db)):
    a = await db.get(Article, article_id)
    if not a:
        raise HTTPException(404, "文章不存在")
    task_ids = list((await db.execute(select(PublishTask.id).where(PublishTask.article_id == article_id))).scalars())
    if task_ids:
        await db.execute(sa_delete(PublishLog).where(PublishLog.task_id.in_(task_ids)))
        await db.execute(sa_delete(PublishTask).where(PublishTask.id.in_(task_ids)))
    await db.delete(a)
    await db.commit()
    return {"ok": True}
