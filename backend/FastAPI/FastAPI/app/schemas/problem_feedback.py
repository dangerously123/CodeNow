from pydantic import BaseModel, Field, model_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.problem_feedback import ProblemFeedbackType, ProblemFeedbackStatus, ProblemFeedbackPriority


# 问题类型中文映射
PROBLEM_FEEDBACK_TYPE_MAP = {
    "feature": "功能建议",
    "content": "内容错误",
    "experience": "使用体验",
    "water": "水管维修",
    "electricity": "电路维修",
    "internet": "网络维修",
    "gas": "燃气维修",
    "appliance": "家电维修",
    "repair": "综合维修",
    "other": "其他"
}

# 状态中文映射
PROBLEM_FEEDBACK_STATUS_MAP = {
    "pending": "待处理",
    "processing": "处理中",
    "resolved": "已解决",
    "closed": "已关闭",
    "completed": "已完成"
}

# 优先级中文映射
PROBLEM_FEEDBACK_PRIORITY_MAP = {
    "low": "低",
    "medium": "中",
    "high": "高"
}

# 状态样式配置
PROBLEM_FEEDBACK_STATUS_STYLE = {
    "pending": {
        "color": "#F59E0B",
        "bg_color": "#FEF3C7",
        "text_color": "#92400E",
        "icon": "clock",
        "tag_style": "warning"
    },
    "processing": {
        "color": "#3B82F6",
        "bg_color": "#DBEAFE",
        "text_color": "#1E40AF",
        "icon": "tool",
        "tag_style": "info"
    },
    "resolved": {
        "color": "#10B981",
        "bg_color": "#D1FAE5",
        "text_color": "#065F46",
        "icon": "check-circle",
        "tag_style": "success"
    },
    "closed": {
        "color": "#6B7280",
        "bg_color": "#F3F4F6",
        "text_color": "#374151",
        "icon": "x-circle",
        "tag_style": "default"
    }
}


class ProblemFeedbackMediaCreate(BaseModel):
    media_type: str = Field(..., description="媒体类型: image/video")
    file_url: str = Field(..., description="文件URL")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    file_size: Optional[int] = Field(None, description="文件大小")
    duration: Optional[int] = Field(None, description="视频时长(秒)")


class ProblemFeedbackMediaResponse(BaseModel):
    id: int
    media_type: str
    file_url: str
    thumbnail_url: Optional[str] = None
    file_size: Optional[int] = None
    duration: Optional[int] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class ProblemFeedbackCommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000, description="评论内容")
    media_urls: Optional[List[str]] = Field(None, description="附件图片URL列表")


class ProblemFeedbackCommentResponse(BaseModel):
    id: int
    user_id: int
    user_nickname: Optional[str] = None
    user_avatar: Optional[str] = None
    content: str
    media_urls: Optional[List[str]] = None
    comment_type: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class ProblemFeedbackCreate(BaseModel):
    type: ProblemFeedbackType = Field(..., description="问题类型")
    title: str = Field(..., min_length=1, max_length=200, description="问题标题")
    description: str = Field(..., min_length=1, max_length=2000, description="问题描述")
    contact_info: Optional[str] = Field(None, max_length=200, description="联系方式")
    media_files: Optional[List[ProblemFeedbackMediaCreate]] = Field(None, description="媒体文件")
    priority: Optional[ProblemFeedbackPriority] = Field(ProblemFeedbackPriority.medium, description="优先级")


class MaintenanceContact(BaseModel):
    contact_name: Optional[str] = None
    contact_phone: Optional[str] = None


class MaintenanceLocation(BaseModel):
    address: Optional[str] = None
    room: Optional[str] = None


class MaintenanceMediaFile(BaseModel):
    media_type: str
    file_url: str
    file_size: Optional[int] = None
    thumbnail_url: Optional[str] = None
    duration: Optional[int] = None


class MaintenanceCreate(BaseModel):
    type: str = Field(..., description="维修类型")
    title: str = Field(..., min_length=1, max_length=200, description="维修标题")
    description: str = Field(..., min_length=1, max_length=2000, description="问题描述")
    contact_info: Optional[str] = Field(None, max_length=200, description="联系方式")
    repair_time: Optional[str] = Field(None, description="预约维修时间")
    entrance_info: Optional[str] = Field(None, max_length=100, description="入口信息")
    room_number: Optional[str] = Field(None, max_length=100, description="房号信息")
    
    # 兼容前端提交的格式
    location: Optional[MaintenanceLocation] = None
    contact: Optional[MaintenanceContact] = None
    media_files: Optional[List[MaintenanceMediaFile]] = None
    household_number: Optional[str] = None
    is_maintenance: Optional[bool] = False


class ProblemFeedbackUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    contact_info: Optional[str] = Field(None, max_length=200)
    priority: Optional[ProblemFeedbackPriority] = None
    status: Optional[ProblemFeedbackStatus] = None


class ProblemFeedbackStatusUpdate(BaseModel):
    status: ProblemFeedbackStatus
    solution: Optional[str] = Field(None, description="解决方案")
    reason: Optional[str] = Field(None, description="处理原因")


class ProblemFeedbackAssign(BaseModel):
    assignee_id: int = Field(..., description="处理人员ID")


class ProblemFeedbackCreateResponse(BaseModel):
    id: int
    feedback_no: str
    type: ProblemFeedbackType
    type_display: str = Field("", description="问题类型中文")
    title: str
    description: str
    status: ProblemFeedbackStatus
    status_display: str = Field("", description="状态中文")
    priority: ProblemFeedbackPriority
    priority_display: str = Field("", description="优先级中文")
    created_at: datetime
    
    # 状态样式
    status_style: Dict[str, Any] = Field(default_factory=dict, description="状态样式配置")
    
    # 提交成功后的跳转提示
    redirect_info: Dict[str, Any] = Field(default_factory=dict, description="提交成功后的跳转信息")
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def set_display_fields(self):
        """设置中文显示字段、样式和跳转信息"""
        if self.type:
            type_value = self.type.value if hasattr(self.type, 'value') else str(self.type)
            self.type_display = PROBLEM_FEEDBACK_TYPE_MAP.get(type_value, type_value)
        if self.status:
            status_value = self.status.value if hasattr(self.status, 'value') else str(self.status)
            self.status_display = PROBLEM_FEEDBACK_STATUS_MAP.get(status_value, status_value)
            self.status_style = PROBLEM_FEEDBACK_STATUS_STYLE.get(status_value, {})
        if self.priority:
            priority_value = self.priority.value if hasattr(self.priority, 'value') else str(self.priority)
            self.priority_display = PROBLEM_FEEDBACK_PRIORITY_MAP.get(priority_value, priority_value)
        # 添加跳转信息
        self.redirect_info = {
            "should_redirect": True,
            "redirect_to": "/pages/home/index",
            "redirect_type": "switchTab",
            "message": "提交成功",
            "delay": 1500
        }
        return self


class ProblemFeedbackResponse(BaseModel):
    id: int
    feedback_no: str
    type: ProblemFeedbackType
    type_display: str = Field("", description="问题类型中文")
    title: str
    description: str
    contact_info: Optional[str] = None
    status: ProblemFeedbackStatus
    status_display: str = Field("", description="状态中文")
    priority: ProblemFeedbackPriority
    priority_display: str = Field("", description="优先级中文")
    
    # 用户信息
    user_id: int
    user_nickname: Optional[str] = None
    
    # 处理信息
    assignee_id: Optional[int] = None
    assignee_name: Optional[str] = None
    assigned_at: Optional[datetime] = None
    solution: Optional[str] = None
    completed_at: Optional[datetime] = None
    
    # 物业维修信息
    repair_time: Optional[datetime] = None
    entrance_info: Optional[str] = None
    entrance_name: Optional[str] = None
    room_number: Optional[str] = None
    is_maintenance: Optional[bool] = False
    
    # 关联数据
    media_files: List[ProblemFeedbackMediaResponse] = []
    comments: List[ProblemFeedbackCommentResponse] = []
    
    # 时间戳
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # 状态样式
    status_style: Dict[str, Any] = Field(default_factory=dict, description="状态样式配置")
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def set_display_fields(self):
        """设置中文显示字段和样式"""
        if self.type:
            type_value = self.type.value if hasattr(self.type, 'value') else str(self.type)
            self.type_display = PROBLEM_FEEDBACK_TYPE_MAP.get(type_value, type_value)
        if self.status:
            status_value = self.status.value if hasattr(self.status, 'value') else str(self.status)
            self.status_display = PROBLEM_FEEDBACK_STATUS_MAP.get(status_value, status_value)
            self.status_style = PROBLEM_FEEDBACK_STATUS_STYLE.get(status_value, {})
        if self.priority:
            priority_value = self.priority.value if hasattr(self.priority, 'value') else str(self.priority)
            self.priority_display = PROBLEM_FEEDBACK_PRIORITY_MAP.get(priority_value, priority_value)
        return self


class ProblemFeedbackListResponse(BaseModel):
    id: int
    feedback_no: str
    type: ProblemFeedbackType
    type_display: str = Field("", description="问题类型中文")
    title: str
    description: Optional[str] = Field(None, description="问题描述")
    status: ProblemFeedbackStatus
    status_display: str = Field("", description="状态中文")
    priority: ProblemFeedbackPriority
    priority_display: str = Field("", description="优先级中文")
    created_at: datetime
    updated_at: Optional[datetime] = None
    created_at_display: str = Field("", description="友好格式的时间显示")
    
    # 用户信息
    user_id: int
    user_nickname: Optional[str] = None
    
    # 处理信息
    assignee_name: Optional[str] = None
    solution: Optional[str] = None
    
    # 物业维修信息
    repair_time: Optional[datetime] = None
    entrance_info: Optional[str] = None
    entrance_name: Optional[str] = None
    room_number: Optional[str] = None
    is_maintenance: Optional[bool] = False
    
    # 状态样式
    status_style: Dict[str, Any] = Field(default_factory=dict, description="状态样式配置")
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def set_display_fields(self):
        """设置中文显示字段、样式和时间格式"""
        if self.type:
            type_value = self.type.value if hasattr(self.type, 'value') else str(self.type)
            self.type_display = PROBLEM_FEEDBACK_TYPE_MAP.get(type_value, type_value)
        if self.status:
            status_value = self.status.value if hasattr(self.status, 'value') else str(self.status)
            self.status_display = PROBLEM_FEEDBACK_STATUS_MAP.get(status_value, status_value)
            self.status_style = PROBLEM_FEEDBACK_STATUS_STYLE.get(status_value, {})
        if self.priority:
            priority_value = self.priority.value if hasattr(self.priority, 'value') else str(self.priority)
            self.priority_display = PROBLEM_FEEDBACK_PRIORITY_MAP.get(priority_value, priority_value)
        # 格式化时间显示
        if self.created_at:
            self.created_at_display = self.created_at.strftime("%Y-%m-%d %H:%M")
        return self


class ProblemFeedbackTimelineItem(BaseModel):
    status: str
    title: str
    description: str
    timestamp: Optional[datetime] = None
    is_current: bool = False
    is_completed: bool = False


class ProblemFeedbackTimelineResponse(BaseModel):
    feedback_id: int
    feedback_no: str
    current_status: ProblemFeedbackStatus
    timeline: List[ProblemFeedbackTimelineItem]
