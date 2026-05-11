from pydantic import BaseModel, Field, model_serializer
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.announcement import AnnouncementStatus
from app.utils.time_utils import utc_to_beijing_str


def parse_images(images_str: Optional[str]) -> List[str]:
    """解析图片URL字符串为列表"""
    if not images_str:
        return []
    return [img.strip() for img in images_str.split(",") if img.strip()]


class AnnouncementBase(BaseModel):
    title: str = Field(..., max_length=200, description="公告标题")
    content: str = Field(..., description="公告内容")
    summary: Optional[str] = Field(None, max_length=500, description="摘要")
    images: Optional[List[str]] = Field(None, description="图片URL列表")


class AnnouncementCreate(AnnouncementBase):
    author_id: Optional[int] = Field(None, description="作者ID")
    is_top: bool = Field(False, description="是否置顶")
    status: Optional[AnnouncementStatus] = Field(AnnouncementStatus.published, description="发布状态")


class AnnouncementUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    content: Optional[str] = None
    summary: Optional[str] = Field(None, max_length=500)
    images: Optional[List[str]] = Field(None, description="图片URL列表")
    is_top: Optional[bool] = None
    status: Optional[AnnouncementStatus] = None


class AnnouncementResponse(BaseModel):
    id: int
    title: str
    content: str
    summary: Optional[str] = None
    images: Optional[str] = None
    author_id: int
    author_name: Optional[str] = None
    status: AnnouncementStatus
    is_top: bool
    published_at: datetime
    created_at: datetime
    
    class Config:
        from_attributes = True
    
    @model_serializer
    def serialize(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "summary": self.summary,
            "images": parse_images(self.images),
            "author_id": self.author_id,
            "author_name": self.author_name,
            "status": self.status.value if self.status else None,
            "is_top": self.is_top,
            "published_at": utc_to_beijing_str(self.published_at),
            "created_at": utc_to_beijing_str(self.created_at)
        }


class AnnouncementListResponse(BaseModel):
    id: int
    title: str
    summary: Optional[str] = None
    images: Optional[str] = None
    status: AnnouncementStatus
    is_top: bool
    published_at: datetime
    
    class Config:
        from_attributes = True
    
    @model_serializer
    def serialize(self) -> Dict[str, Any]:
        images_list = parse_images(self.images)
        return {
            "id": self.id,
            "title": self.title,
            "summary": self.summary,
            "images": images_list,
            "status": self.status.value if self.status else None,
            "is_top": self.is_top,
            "published_at": utc_to_beijing_str(self.published_at)
        }
