from pydantic import BaseModel, Field, computed_field, model_validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.feedback import FeedbackType, FeedbackStatus, FeedbackPriority


# 问题类型中文映射
FEEDBACK_TYPE_MAP = {
    "repair": "水电维修",
    "sanitation": "公共卫生",
    "safety": "安全隐患",
    "road_safety": "道路安全",
    "greening": "绿化养护",
    "equipment": "设备故障",
    "noise": "噪音扰民",
    "feature": "功能建议",
    "content": "内容错误",
    "experience": "使用体验",
    "water": "水管维修",
    "electricity": "电路维修",
    "internet": "网络维修",
    "gas": "燃气维修",
    "appliance": "家电维修",
    "other": "其他"
}

# 状态中文映射（按业务流程）
FEEDBACK_STATUS_MAP = {
    "submitted": "待派单",           # 用户已提交，等待派单
    "assigned": "已派单/待接单",      # 已分配给维修人员，等待接单
    "processing": "维修中",           # 维修人员正在处理
    "pending_review": "待验收/待评价", # 维修完成，等待用户确认验收
    "completed": "已完成",           # 用户已确认并评价
    "rejected": "已驳回/挂起",        # 无法修复或其他原因驳回
    "rework": "重新返修"             # 用户不满意或驳回后重新维修
}

# 状态样式配置（颜色、图标等）
FEEDBACK_STATUS_STYLE = {
    "submitted": {
        "color": "#F59E0B",      # 橙色 - 等待处理
        "bg_color": "#FEF3C7",   # 浅橙背景
        "text_color": "#92400E", # 深橙文字
        "icon": "clock",
        "tag_style": "warning"
    },
    "assigned": {
        "color": "#3B82F6",      # 蓝色 - 已分配
        "bg_color": "#DBEAFE",   # 浅蓝背景
        "text_color": "#1E40AF", # 深蓝文字
        "icon": "user",
        "tag_style": "info"
    },
    "processing": {
        "color": "#8B5CF6",      # 紫色 - 处理中
        "bg_color": "#EDE9FE",   # 浅紫背景
        "text_color": "#5B21B6", # 深紫文字
        "icon": "tool",
        "tag_style": "primary"
    },
    "pending_review": {
        "color": "#10B981",      # 绿色 - 待确认
        "bg_color": "#D1FAE5",   # 浅绿背景
        "text_color": "#065F46", # 深绿文字
        "icon": "check-circle",
        "tag_style": "success"
    },
    "completed": {
        "color": "#059669",      # 深绿色 - 已完成
        "bg_color": "#D1FAE5",   # 浅绿背景
        "text_color": "#064E3B", # 最深绿文字
        "icon": "check",
        "tag_style": "success"
    },
    "rejected": {
        "color": "#EF4444",      # 红色 - 已驳回
        "bg_color": "#FEE2E2",   # 浅红背景
        "text_color": "#991B1B", # 深红文字
        "icon": "close",
        "tag_style": "danger"
    },
    "rework": {
        "color": "#F97316",      # 橙红色 - 返修
        "bg_color": "#FFEDD5",   # 浅橙红背景
        "text_color": "#9A3412", # 深橙红文字
        "icon": "refresh",
        "tag_style": "warning"
    }
}


class LocationInfo(BaseModel):
    """位置信息（支持腾讯地图精确定位）"""
    # 基础坐标
    latitude: Optional[float] = Field(None, description="纬度（WGS84坐标系）")
    longitude: Optional[float] = Field(None, description="经度（WGS84坐标系）")
    
    # 腾讯地图专用坐标（GCJ-02火星坐标系，国内地图标准）
    lat: Optional[float] = Field(None, description="腾讯地图纬度（GCJ-02）")
    lng: Optional[float] = Field(None, description="腾讯地图经度（GCJ-02）")
    
    # 地址信息（腾讯地图返回）
    address: Optional[str] = Field(None, description="完整地址")
    formatted_address: Optional[str] = Field(None, description="格式化地址（省市区+街道+门牌号）")
    
    # 行政区划
    province: Optional[str] = Field(None, description="省")
    city: Optional[str] = Field(None, description="市")
    district: Optional[str] = Field(None, description="区/县")
    street: Optional[str] = Field(None, description="街道")
    street_number: Optional[str] = Field(None, description="门牌号")
    
    # POI信息（兴趣点）
    poi_name: Optional[str] = Field(None, description="附近POI名称（如：XX大厦、XX小区）")
    poi_address: Optional[str] = Field(None, description="POI地址")
    poi_type: Optional[str] = Field(None, description="POI类型（如：住宅区、写字楼）")
    
    # 室内定位
    building: Optional[str] = Field(None, description="楼栋")
    unit: Optional[str] = Field(None, description="单元")
    room: Optional[str] = Field(None, description="房间号")
    floor: Optional[str] = Field(None, description="楼层")
    
    # 定位精度
    is_public_area: bool = Field(False, description="是否为公共区域")
    public_area_name: Optional[str] = Field(None, description="公共区域名称（如：大堂、电梯厅）")
    
    # 定位精度信息
    accuracy: Optional[float] = Field(None, description="定位精度（米）")
    location_type: Optional[str] = Field(None, description="定位类型（gps/wifi/lbs）")
    
    # 腾讯地图相关ID
    adcode: Optional[str] = Field(None, description="行政区划代码")
    poi_id: Optional[str] = Field(None, description="腾讯地图POI ID")
    
    # 前端显示字段（由model_validator自动计算）
    location_summary: str = Field("", description="位置摘要（用于卡片显示）")
    accuracy_display: str = Field("", description="精度显示文本")
    coordinate_display: str = Field("", description="坐标显示文本")
    full_address: str = Field("", description="完整地址显示")
    
    @model_validator(mode='after')
    def set_display_fields(self):
        """设置前端显示字段"""
        # 精度显示
        if self.accuracy:
            if self.accuracy < 10:
                self.accuracy_display = f"精度高（{self.accuracy:.0f}米）"
            elif self.accuracy < 50:
                self.accuracy_display = f"精度一般（{self.accuracy:.0f}米）"
            else:
                self.accuracy_display = f"精度较低（{self.accuracy:.0f}米）"
        else:
            self.accuracy_display = "精度未知"
        
        # 坐标显示（优先使用腾讯地图坐标）
        lat = self.lat or self.latitude
        lng = self.lng or self.longitude
        if lat and lng:
            self.coordinate_display = f"{lat:.6f}, {lng:.6f}"
        else:
            self.coordinate_display = "未获取坐标"
        
        # 完整地址（优先使用formatted_address）
        if self.formatted_address:
            self.full_address = self.formatted_address
        elif self.address:
            self.full_address = self.address
        elif self.poi_name:
            parts = [self.poi_name]
            if self.poi_address:
                parts.append(self.poi_address)
            self.full_address = " - ".join(parts)
        else:
            self.full_address = ""
        
        # 位置摘要（用于列表显示）
        if self.full_address:
            self.location_summary = self.full_address
        elif self.is_public_area and self.public_area_name:
            self.location_summary = f"公共区域 - {self.public_area_name}"
        elif self.building:
            parts = [self.building]
            if self.unit:
                parts.append(f"{self.unit}单元")
            if self.room:
                parts.append(f"{self.room}室")
            self.location_summary = " ".join(parts)
        elif lat and lng:
            self.location_summary = f"当前位置（{self.accuracy_display}）"
        else:
            self.location_summary = "未获取位置"
        
        return self


class ContactInfo(BaseModel):
    contact_name: Optional[str] = Field(None, description="联系人姓名")
    contact_phone: Optional[str] = Field(None, description="联系人电话")


class FeedbackMediaCreate(BaseModel):
    media_type: str = Field(..., description="媒体类型: image/video")
    file_url: str = Field(..., description="文件URL")
    thumbnail_url: Optional[str] = Field(None, description="缩略图URL")
    file_size: Optional[int] = Field(None, description="文件大小")
    duration: Optional[int] = Field(None, description="视频时长(秒)")
    # 图片来源信息
    source_type: Optional[str] = Field(None, description="图片来源: camera-拍照 album-相册")
    # 图片元数据（拍照时自动记录）
    capture_time: Optional[datetime] = Field(None, description="拍摄时间")
    # 图片处理信息
    is_compressed: bool = Field(False, description="是否已压缩")
    original_size: Optional[int] = Field(None, description="原始文件大小")


class UploadResponse(BaseModel):
    """文件上传响应"""
    file_url: str
    file_name: str
    file_size: int
    content_type: str
    thumbnail_url: Optional[str] = None
    # 图片信息
    width: Optional[int] = None
    height: Optional[int] = None
    # 上传信息
    source_type: Optional[str] = Field(None, description="图片来源: camera/album")
    tips: Optional[str] = None


class FeedbackMediaResponse(BaseModel):
    id: int
    media_type: str
    file_url: str
    thumbnail_url: Optional[str] = None
    file_size: Optional[int] = None
    duration: Optional[int] = None
    uploader_type: Optional[str] = 'user'
    created_at: datetime
    
    class Config:
        from_attributes = True


class FeedbackCommentCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000, description="评论内容")
    media_urls: Optional[List[str]] = Field(None, description="附件图片URL列表")


class FeedbackCommentResponse(BaseModel):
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


class FeedbackCreate(BaseModel):
    type: str = Field(..., description="问题类型")
    title: str = Field(..., min_length=1, max_length=200, description="问题标题")
    description: str = Field(..., min_length=1, max_length=2000, description="问题描述")
    location: LocationInfo = Field(default_factory=LocationInfo, description="位置信息")
    contact: ContactInfo = Field(default_factory=ContactInfo, description="联系信息")
    media_files: Optional[List[FeedbackMediaCreate]] = Field(None, description="媒体文件")
    # 补充位置描述（用户手动输入）
    location_remark: Optional[str] = Field(None, max_length=200, description="补充位置描述（如：靠近大门、电梯旁等）")
    # 户号信息
    household_number: Optional[str] = Field(None, max_length=50, description="户号/房间号")
    
    # 物业维修专用字段
    repair_time: Optional[datetime] = Field(None, description="预约维修时间")
    entrance_info: Optional[str] = Field(None, max_length=100, description="入口信息")
    is_maintenance: bool = Field(False, description="是否为物业维修工单")


class FormFieldConfig(BaseModel):
    """表单字段配置（用于前端动态渲染表单）"""
    field_name: str
    label: str
    type: str  # text, textarea, select, image, location, phone
    required: bool = False
    placeholder: Optional[str] = None
    max_length: Optional[int] = None
    tips: Optional[str] = None  # 字段提示说明
    show_when: Optional[Dict[str, Any]] = None  # 条件显示规则


class FeedbackFormConfig(BaseModel):
    """事件登记表单配置"""
    sections: List[Dict[str, Any]] = Field(default_factory=list, description="表单分组配置")
    field_configs: List[FormFieldConfig] = Field(default_factory=list, description="字段配置列表")


class FeedbackUpdate(BaseModel):
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)


class FeedbackStatusUpdate(BaseModel):
    """状态更新请求"""
    status: FeedbackStatus
    solution: Optional[str] = Field(None, description="解决方案/维修说明")
    reason: Optional[str] = Field(None, description="驳回/返修原因")


class FeedbackReworkRequest(BaseModel):
    """重新返修请求"""
    reason: str = Field(..., min_length=1, max_length=500, description="返修原因/用户不满意说明")


class FeedbackRejectRequest(BaseModel):
    """驳回工单请求"""
    reason: str = Field(..., min_length=1, max_length=500, description="驳回原因")


class FeedbackAssign(BaseModel):
    assignee_id: int = Field(..., description="处理人员ID")


class FeedbackReview(BaseModel):
    rating: int = Field(..., ge=1, le=5, description="评分 1-5")
    review: Optional[str] = Field(None, max_length=500, description="评价内容")


class FeedbackCreateResponse(BaseModel):
    """创建反馈后的响应模型，包含跳转信息"""
    id: int
    feedback_no: str
    type: str
    type_display: str = Field("", description="问题类型中文")
    title: str
    description: str
    status: FeedbackStatus
    status_display: str = Field("", description="状态中文")
    priority: FeedbackPriority
    created_at: datetime
    
    # 状态样式（前端直接用于显示）
    status_style: Dict[str, Any] = Field(default_factory=dict, description="状态样式配置")
    
    # 提交成功后的跳转提示（前端使用）
    redirect_info: Dict[str, Any] = Field(default_factory=dict, description="提交成功后的跳转信息")
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def set_display_fields(self):
        """设置中文显示字段、样式和跳转信息"""
        if self.type:
            type_value = self.type.value if hasattr(self.type, 'value') else str(self.type)
            self.type_display = FEEDBACK_TYPE_MAP.get(type_value, type_value)
        if self.status:
            status_value = self.status.value if hasattr(self.status, 'value') else str(self.status)
            self.status_display = FEEDBACK_STATUS_MAP.get(status_value, status_value)
            # 添加状态样式
            self.status_style = FEEDBACK_STATUS_STYLE.get(status_value, {})
        # 添加跳转信息
        self.redirect_info = {
            "should_redirect": True,
            "redirect_to": "/pages/home/index",
            "redirect_type": "switchTab",
            "message": "提交成功",
            "delay": 1500  # 延迟1.5秒后跳转
        }
        return self


class FeedbackResponse(BaseModel):
    id: int
    feedback_no: str
    type: str
    type_display: str = Field("", description="问题类型中文")
    title: str
    description: str
    
    # 位置信息（腾讯地图精确定位）
    # 基础坐标
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    
    # 腾讯地图坐标
    lat: Optional[float] = None
    lng: Optional[float] = None
    
    # 地址信息
    address: Optional[str] = None
    formatted_address: Optional[str] = None
    
    # 行政区划
    province: Optional[str] = None
    city: Optional[str] = None
    district: Optional[str] = None
    street: Optional[str] = None
    street_number: Optional[str] = None
    
    # POI信息
    poi_name: Optional[str] = None
    poi_address: Optional[str] = None
    poi_type: Optional[str] = None
    
    # 室内定位
    building: Optional[str] = None
    unit: Optional[str] = None
    room: Optional[str] = None
    floor: Optional[str] = None
    
    # 公共区域
    is_public_area: bool
    public_area_name: Optional[str] = None
    
    # 定位精度
    accuracy: Optional[float] = None
    location_type: Optional[str] = None
    
    # 腾讯地图ID
    adcode: Optional[str] = None
    poi_id: Optional[str] = None
    
    # 联系信息
    contact_phone: Optional[str] = None
    contact_name: Optional[str] = None
    
    # 补充信息
    location_remark: Optional[str] = None
    household_number: Optional[str] = None
    
    # 状态和优先级
    status: FeedbackStatus
    status_display: str = Field("", description="状态中文")
    priority: FeedbackPriority
    
    # 用户信息
    user_id: int
    user_nickname: Optional[str] = None
    
    # 处理信息
    assignee_id: Optional[int] = None
    assignee_name: Optional[str] = None
    assigned_at: Optional[datetime] = None
    solution: Optional[str] = None
    completed_at: Optional[datetime] = None
    
    # 评价信息
    rating: Optional[int] = None
    review: Optional[str] = None
    reviewed_at: Optional[datetime] = None
    
    # 关联数据
    media_files: List[FeedbackMediaResponse] = []
    repair_media_files: List[FeedbackMediaResponse] = []
    comments: List[FeedbackCommentResponse] = []
    
    # 时间戳
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # 状态样式（前端直接用于显示）
    status_style: Dict[str, Any] = Field(default_factory=dict, description="状态样式配置")
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def set_display_fields(self):
        """设置中文显示字段和样式，分离媒体文件"""
        if self.type:
            type_value = self.type.value if hasattr(self.type, 'value') else str(self.type)
            self.type_display = FEEDBACK_TYPE_MAP.get(type_value, type_value)
        if self.status:
            status_value = self.status.value if hasattr(self.status, 'value') else str(self.status)
            self.status_display = FEEDBACK_STATUS_MAP.get(status_value, status_value)
            # 添加状态样式
            self.status_style = FEEDBACK_STATUS_STYLE.get(status_value, {})
        
        # 分离媒体文件：用户上传 vs 维修人员上传
        if self.media_files:
            self.repair_media_files = [
                m for m in self.media_files 
                if hasattr(m, 'uploader_type') and m.uploader_type == 'staff'
            ]
            self.media_files = [
                m for m in self.media_files 
                if not hasattr(m, 'uploader_type') or m.uploader_type == 'user'
            ]
        
        return self


class FeedbackListResponse(BaseModel):
    id: int
    feedback_no: str
    type: str
    type_display: str = Field("", description="问题类型中文")
    title: str
    description: Optional[str] = Field(None, description="问题描述/情况说明")
    status: FeedbackStatus
    status_display: str = Field("", description="状态中文")
    priority: FeedbackPriority
    created_at: datetime
    created_at_display: str = Field("", description="友好格式的时间显示")
    
    # 位置信息（列表中显示）
    address: Optional[str] = None
    building: Optional[str] = None
    unit: Optional[str] = None
    room: Optional[str] = None
    is_public_area: Optional[bool] = False
    public_area_name: Optional[str] = None
    location_display: str = Field("", description="格式化后的位置显示")
    
    # 联系信息（列表中显示）
    contact_phone: Optional[str] = None
    contact_name: Optional[str] = None
    
    # 处理信息（列表中显示）
    assignee_name: Optional[str] = None
    solution: Optional[str] = None
    
    # 评价信息
    rating: Optional[int] = None
    review: Optional[str] = None
    
    # 状态样式（前端直接用于显示）
    status_style: Dict[str, Any] = Field(default_factory=dict, description="状态样式配置")
    
    class Config:
        from_attributes = True
    
    @model_validator(mode='after')
    def set_display_fields(self):
        """设置中文显示字段、样式和时间格式"""
        if self.type:
            type_value = self.type.value if hasattr(self.type, 'value') else str(self.type)
            self.type_display = FEEDBACK_TYPE_MAP.get(type_value, type_value)
        if self.status:
            status_value = self.status.value if hasattr(self.status, 'value') else str(self.status)
            self.status_display = FEEDBACK_STATUS_MAP.get(status_value, status_value)
            # 添加状态样式
            self.status_style = FEEDBACK_STATUS_STYLE.get(status_value, {})
        # 格式化时间显示
        if self.created_at:
            self.created_at_display = self.created_at.strftime("%Y-%m-%d %H:%M")
        # 格式化位置显示
        if self.address:
            self.location_display = self.address
        elif self.is_public_area and self.public_area_name:
            self.location_display = f"公共区域 - {self.public_area_name}"
        elif self.building:
            parts = [self.building]
            if self.unit:
                parts.append(f"{self.unit}单元")
            if self.room:
                parts.append(f"{self.room}室")
            self.location_display = " ".join(parts)
        else:
            self.location_display = "未填写位置"
        return self


class FeedbackTimelineItem(BaseModel):
    status: str
    title: str
    description: str
    timestamp: Optional[datetime] = None
    is_current: bool = False
    is_completed: bool = False


class FeedbackTimelineResponse(BaseModel):
    feedback_id: int
    feedback_no: str
    current_status: FeedbackStatus
    timeline: List[FeedbackTimelineItem]


# 反馈分类相关模型
class FeedbackCategoryCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="分类名称")
    code: str = Field(..., min_length=1, max_length=50, description="分类编码")
    description: Optional[str] = Field(None, max_length=500, description="分类描述")


class FeedbackCategoryUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="分类名称")
    code: Optional[str] = Field(None, min_length=1, max_length=50, description="分类编码")
    description: Optional[str] = Field(None, max_length=500, description="分类描述")


class FeedbackCategoryResponse(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True
