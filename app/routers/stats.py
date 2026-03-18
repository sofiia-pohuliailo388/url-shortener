from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import URL, Click
from app.schemas import URLStats, URLResponse, ClickResponse

router = APIRouter()


@router.get("/{short_code}", response_model=URLStats)
async def get_url_stats(short_code: str, db: AsyncSession = Depends(get_db)):
    """Get detailed statistics for a shortened URL."""
    url = await db.scalar(
        select(URL)
        .where(URL.short_code == short_code)
        .options(selectinload(URL.clicks))
    )
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=6)

    clicks_today = sum(1 for c in url.clicks if c.clicked_at >= today_start)
    clicks_this_week = sum(1 for c in url.clicks if c.clicked_at >= week_start)

    # Build clicks by day for the last 7 days
    clicks_by_day = []
    for i in range(6, -1, -1):
        day = today_start - timedelta(days=i)
        day_end = day + timedelta(days=1)
        count = sum(1 for c in url.clicks if day <= c.clicked_at < day_end)
        clicks_by_day.append({
            "date": day.strftime("%Y-%m-%d"),
            "label": day.strftime("%b %d"),
            "count": count,
        })

    recent_clicks = sorted(url.clicks, key=lambda c: c.clicked_at, reverse=True)[:10]

    from app.config import settings

    return URLStats(
        url=URLResponse(
            **url.__dict__,
            short_url=f"{settings.BASE_URL}/{url.short_code}",
            click_count=url.click_count,
        ),
        total_clicks=url.click_count,
        clicks_today=clicks_today,
        clicks_this_week=clicks_this_week,
        recent_clicks=[ClickResponse.model_validate(c) for c in recent_clicks],
        clicks_by_day=clicks_by_day,
    )
