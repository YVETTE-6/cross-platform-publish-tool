import json
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import Article, PublishTask, PublishLog
from app.schemas import PublishRequest, PublishTaskOut
from app.adapters import registry
from app.services.content import md_to_html

router = APIRouter(prefix="/api/publish", tags=["publish"])


@router.post("")
async def publish(body: PublishRequest, db: AsyncSession = Depends(get_db)):
    article = await db.get(Article, body.article_id)
    if not article:
        raise HTTPException(404, "文章不存在")

    results = []
    for platform_id in body.platforms:
        adapter = registry.get(platform_id)
        if not adapter:
            results.append({"platform": platform_id, "success": False, "error": f"平台 {platform_id} 不支持"})
            continue

        task = PublishTask(
            article_id=article.id,
            platform=platform_id,
            status="running",
            is_draft=body.draft,
            scheduled_at=body.scheduled_at,
        )
        db.add(task)
        await db.flush()

        try:
            auth = await adapter.check_auth()
            if not auth.ok:
                task.status = "failed"
                task.error_message = auth.message
                db.add(PublishLog(task_id=task.id, level="error", message=auth.message))
                results.append({"platform": platform_id, "success": False, "error": auth.message})
                continue

            content_markdown = body.content_markdown if body.content_markdown is not None else article.content_markdown
            content_html = md_to_html(content_markdown)
            images = json.loads(article.images) if article.images else []
            uploaded_urls = []
            for local_path in images:
                if Path(local_path).exists():
                    try:
                        platform_url = await adapter.upload_image(local_path)
                        uploaded_urls.append(platform_url)
                        encoded_path = quote(local_path, safe='/:@!$&\'()*+,;=')
                        content_html = content_html.replace(local_path, platform_url)
                        content_html = content_html.replace(encoded_path, platform_url)
                        db.add(PublishLog(task_id=task.id, level="info", message=f"图片上传成功: {local_path}"))
                    except Exception as e:
                        db.add(PublishLog(task_id=task.id, level="warn", message=f"图片上传失败: {local_path} - {e}"))

            if article.cover_image and Path(article.cover_image).exists():
                try:
                    cover_url = await adapter.upload_image(article.cover_image)
                except Exception:
                    cover_url = None

            article_dict = {
                "title": article.title,
                "content_html": content_html,
                "content_markdown": content_markdown,
                "images": images,
                "uploaded_image_urls": uploaded_urls,
                "tags": json.loads(article.tags) if article.tags else [],
            }
            result = await adapter.publish(article_dict, draft=body.draft)

            if result.success:
                task.status = "success"
                task.platform_post_id = result.post_id
                task.platform_post_url = result.post_url
                task.completed_at = datetime.now()
                db.add(PublishLog(task_id=task.id, level="info", message="发布成功"))
                results.append({
                    "platform": platform_id,
                    "success": True,
                    "post_url": result.post_url,
                })
            else:
                task.status = "failed"
                task.error_message = result.error
                task.completed_at = datetime.now()
                db.add(PublishLog(task_id=task.id, level="error", message=result.error or "发布失败"))
                results.append({"platform": platform_id, "success": False, "error": result.error})
        except Exception as e:
            task.status = "failed"
            task.error_message = str(e)
            task.completed_at = datetime.now()
            db.add(PublishLog(task_id=task.id, level="error", message=str(e)))
            results.append({"platform": platform_id, "success": False, "error": str(e)})

    await db.commit()
    return {"results": results}


@router.get("/tasks")
async def list_tasks(db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    result = await db.execute(select(PublishTask).order_by(PublishTask.created_at.desc()))
    tasks = result.scalars().all()
    return [
        {
            "id": t.id,
            "article_id": t.article_id,
            "platform": t.platform,
            "status": t.status,
            "is_draft": t.is_draft,
            "platform_post_url": t.platform_post_url,
            "error_message": t.error_message,
            "created_at": t.created_at,
            "completed_at": t.completed_at,
        }
        for t in tasks
    ]


@router.get("/tasks/{task_id}")
async def get_task(task_id: int, db: AsyncSession = Depends(get_db)):
    from sqlalchemy import select
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(PublishTask).where(PublishTask.id == task_id).options(selectinload(PublishTask.logs))
    )
    task = result.scalar_one_or_none()
    if not task:
        raise HTTPException(404, "任务不存在")
    logs = [
        {"level": l.level, "message": l.message, "created_at": l.created_at}
        for l in task.logs
    ]
    return {
        "id": task.id,
        "article_id": task.article_id,
        "platform": task.platform,
        "status": task.status,
        "is_draft": task.is_draft,
        "platform_post_id": task.platform_post_id,
        "platform_post_url": task.platform_post_url,
        "error_message": task.error_message,
        "scheduled_at": task.scheduled_at,
        "created_at": task.created_at,
        "completed_at": task.completed_at,
        "logs": logs,
    }
