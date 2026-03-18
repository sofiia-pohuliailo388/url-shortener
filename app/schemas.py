from datetime import datetime
from pydantic import BaseModel, HttpUrl, field_validator


class URLCreate(BaseModel):
    original_url: HttpUrl
    custom_code: str | None = None
    title: str | None = None
    expires_at: datetime | None = None

    @field_validator("custom_code")
    @classmethod
    def validate_custom_code(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if not v.isalnum() or len(v) < 3 or len(v) > 20:
            raise ValueError("Custom code must be 3–20 alphanumeric characters")
        return v.lower()


class URLResponse(BaseModel):
    id: int
    original_url: str
    short_code: str
    short_url: str
    title: str | None
    created_at: datetime
    expires_at: datetime | None
    is_active: bool
    click_count: int

    model_config = {"from_attributes": True}


class ClickResponse(BaseModel):
    id: int
    clicked_at: datetime
    ip_address: str | None
    user_agent: str | None
    referer: str | None

    model_config = {"from_attributes": True}


class URLStats(BaseModel):
    url: URLResponse
    total_clicks: int
    clicks_today: int
    clicks_this_week: int
    recent_clicks: list[ClickResponse]
    clicks_by_day: list[dict]
