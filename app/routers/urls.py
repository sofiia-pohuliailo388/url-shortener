from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import URL, Click
from app.schemas import URLCreate, URLResponse
from app.utils import generate_short_code
from app.config import settings

router = APIRouter()


@router.post("/shorten", response_model=URLResponse, status_code=status.HTTP_201_CREATED)
async def shorten_url(payload: URLCreate, db: AsyncSession = Depends(get_db)):
    """Create a shortened URL."""

    short_code = payload.custom_code or generate_short_code()

    # Ensure uniqueness
    existing = await db.scalar(select(URL).where(URL.short_code == short_code))
    if existing:
        if payload.custom_code:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Short code '{short_code}' is already taken.",
            )
        # Retry with a new random code
        short_code = generate_short_code()

    url = URL(
        original_url=str(payload.original_url),
        short_code=short_code,
        title=payload.title,
        expires_at=payload.expires_at,
    )
    db.add(url)
    await db.flush()
    await db.refresh(url, ["clicks"])

    return URLResponse(
        **url.__dict__,
        short_url=f"{settings.BASE_URL}/{url.short_code}",
        click_count=0,
    )


@router.get("/urls", response_model=list[URLResponse])
async def list_urls(db: AsyncSession = Depends(get_db)):
    """List all shortened URLs with click counts."""
    result = await db.execute(
        select(URL).options(selectinload(URL.clicks)).order_by(URL.created_at.desc())
    )
    urls = result.scalars().all()
    return [
        URLResponse(
            **url.__dict__,
            short_url=f"{settings.BASE_URL}/{url.short_code}",
            click_count=url.click_count,
        )
        for url in urls
    ]


@router.delete("/urls/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_url(short_code: str, db: AsyncSession = Depends(get_db)):
    """Delete a shortened URL."""
    url = await db.scalar(select(URL).where(URL.short_code == short_code))
    if not url:
        raise HTTPException(status_code=404, detail="URL not found")
    await db.delete(url)


@router.get("/{short_code}")
async def redirect_to_original(short_code: str, request: Request, db: AsyncSession = Depends(get_db)):
    """Redirect to original URL and record the click."""
    url = await db.scalar(
        select(URL).where(URL.short_code == short_code, URL.is_active == True)
    )

    if not url:
        raise HTTPException(status_code=404, detail="Short URL not found")

    if url.expires_at and url.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=410, detail="This link has expired")

    # Record click
    click = Click(
        url_id=url.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
        referer=request.headers.get("referer"),
    )
    db.add(click)

    return RedirectResponse(url=url.original_url, status_code=status.HTTP_302_FOUND)
