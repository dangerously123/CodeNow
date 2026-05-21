from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, ForeignKey, Float, Boolean, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum


class FeedbackType(str, enum.Enum):
    repair = "repair"              # 水电维修
    sanitation = "sanitation"      # 公共卫生
    safety = "safety"              # 安全隐患
    road_safety = "road_safety"    # 道路安全
    greening = "greening"          # 绿化养护
    equipment = "equipment"        # 设备故障
    noise = "noise"                # 噪音扰民
    feature = "feature"            # 功能建议
    content = "content"            # 内容错误
    experience = "experience"      # 使用体验
    water = "water"                # 水管维修
    electricity = "electricity"    # 电路维修
    internet = "internet"          # 网络维修
    gas = "gas"                    # 燃气维修
    appliance = "appliance"        # 家电维修
    other = "other"                # 其他


class FeedbackCategory(Base):
    __tablename__ = "feedback_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="分类名称")
    code = Column(String(50), unique=True, nullable=False, comment="分类编码")
    description = Column(Text, nullable=True, comment="分类描述")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
    
    def __repr__(self):
        return f"<FeedbackCategory(id={self.id}, name={self.name}, code={self.code})>"


class FeedbackStatus(str, enum.Enum):
    """
    工单状态流程：
    待派单(submitted) → 已派单/待接单(assigned) → 维修中(processing) 
    → 待验收/待评价(pending_review) → 已完成(completed)
    
    分支流程：
    - 无法修复 → 已驳回/挂起(rejected) → 重新返修(rework) → 维修中
    - 用户不满意 → 重新返修(rework) → 维修中
    """
    submitted = "submitted"        # 待派单（用户已提交）
    assigned = "assigned"          # 已派单/待接单（已分配给维修人员）
    processing = "processing"      # 维修中（维修人员正在处理）
    pending_review = "pending_review"  # 待验收/待评价（维修完成，等待用户确认）
    completed = "completed"        # 已完成（用户已确认并评价）
    rejected = "rejected"          # 已驳回/挂起（无法修复或其他原因）
    rework = "rework"              # 重新返修（用户不满意或驳回后重新维修）


class FeedbackPriority(str, enum.Enum):
    low = "low"
    normal = "normal"
    high = "high"
    urgent = "urgent"


class Feedback(Base):
    __tablename__ = "feedbacks"
    
    id = Column(Integer, primary_key=True, index=True)
    feedback_no = Column(String(50), unique=True, index=True, nullable=False, comment="工单编号")
    
    # 关联用户
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="提交用户ID")
    user = relationship("User", foreign_keys=[user_id])
    
    # 问题类型和描述
    type = Column(String(50), nullable=False, comment="问题类型")
    title = Column(String(200), nullable=False, comment="问题标题")
    description = Column(Text, nullable=False, comment="问题描述")
    
    # 位置信息（支持腾讯地图精确定位）
    # 基础坐标
    latitude = Column(Float, nullable=True, comment="纬度（WGS84）")
    longitude = Column(Float, nullable=True, comment="经度（WGS84）")
    
    # 腾讯地图坐标（GCJ-02）
    lat = Column(Float, nullable=True, comment="腾讯地图纬度（GCJ-02）")
    lng = Column(Float, nullable=True, comment="腾讯地图经度（GCJ-02）")
    
    # 地址信息
    address = Column(String(500), nullable=True, comment="完整地址")
    formatted_address = Column(String(500), nullable=True, comment="格式化地址")
    
    # 行政区划
    province = Column(String(50), nullable=True, comment="省")
    city = Column(String(50), nullable=True, comment="市")
    district = Column(String(50), nullable=True, comment="区/县")
    street = Column(String(100), nullable=True, comment="街道")
    street_number = Column(String(50), nullable=True, comment="门牌号")
    
    # POI信息
    poi_name = Column(String(200), nullable=True, comment="POI名称")
    poi_address = Column(String(500), nullable=True, comment="POI地址")
    poi_type = Column(String(50), nullable=True, comment="POI类型")
    
    # 室内定位
    building = Column(String(50), nullable=True, comment="楼栋")
    unit = Column(String(20), nullable=True, comment="单元")
    room = Column(String(20), nullable=True, comment="房间号")
    floor = Column(String(10), nullable=True, comment="楼层")
    
    # 公共区域
    is_public_area = Column(Boolean, default=False, comment="是否为公共区域")
    public_area_name = Column(String(100), nullable=True, comment="公共区域名称")
    
    # 定位精度
    accuracy = Column(Float, nullable=True, comment="定位精度（米）")
    location_type = Column(String(20), nullable=True, comment="定位类型")
    
    # 腾讯地图ID
    adcode = Column(String(20), nullable=True, comment="行政区划代码")
    poi_id = Column(String(100), nullable=True, comment="腾讯地图POI ID")
    
    # 联系信息
    contact_phone = Column(String(20), nullable=True, comment="联系电话")
    contact_name = Column(String(50), nullable=True, comment="联系人姓名")
    
    # 补充信息
    location_remark = Column(String(200), nullable=True, comment="位置补充描述")
    household_number = Column(String(50), nullable=True, comment="户号/房间号")
    
    # 状态和优先级
    status = Column(Enum(FeedbackStatus), default=FeedbackStatus.submitted, comment="工单状态")
    priority = Column(Enum(FeedbackPriority), default=FeedbackPriority.normal, comment="优先级")
    
    # 处理人员
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="处理人员ID")
    assignee = relationship("User", foreign_keys=[assignee_id])
    assigned_at = Column(DateTime(timezone=True), nullable=True, comment="派单时间")
    
    # 处理信息
    solution = Column(Text, nullable=True, comment="解决方案")
    completed_at = Column(DateTime(timezone=True), nullable=True, comment="完成时间")
    
    # 评价信息
    rating = Column(Integer, nullable=True, comment="评分 1-5")
    review = Column(Text, nullable=True, comment="评价内容")
    reviewed_at = Column(DateTime(timezone=True), nullable=True, comment="评价时间")
    
    # 物业维修专用字段
    repair_time = Column(DateTime(timezone=True), nullable=True, comment="预约维修时间")
    entrance_info = Column(String(100), nullable=True, comment="入口信息（如：1号楼东门）")
    is_maintenance = Column(Boolean, default=False, comment="是否为物业维修工单")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
    
    # 关联媒体文件
    media_files = relationship("app.models.feedback.FeedbackMedia", back_populates="feedback", cascade="all, delete-orphan", lazy="selectin")
    # 关联评论
    comments = relationship("app.models.feedback.FeedbackComment", back_populates="feedback", cascade="all, delete-orphan", lazy="selectin")
    
    def __repr__(self):
        return f"<Feedback(id={self.id}, feedback_no={self.feedback_no}, status={self.status})>"


class FeedbackMedia(Base):
    __tablename__ = "feedback_media"
    
    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedbacks.id"), nullable=False, comment="关联工单ID")
    feedback = relationship("app.models.feedback.Feedback", back_populates="media_files")
    
    media_type = Column(String(20), nullable=False, comment="媒体类型: image/video/voice")
    file_url = Column(String(500), nullable=False, comment="文件URL")
    thumbnail_url = Column(String(500), nullable=True, comment="缩略图URL")
    file_size = Column(Integer, nullable=True, comment="文件大小(字节)")
    duration = Column(Integer, nullable=True, comment="视频时长(秒)")
    
    # 上传者类型: user-用户报修时上传, staff-维修人员完成时上传
    uploader_type = Column(String(20), default="user", comment="上传者类型: user/staff")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<FeedbackMedia(id={self.id}, feedback_id={self.feedback_id}, type={self.media_type})>"


class FeedbackComment(Base):
    __tablename__ = "feedback_comments"
    
    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("feedbacks.id"), nullable=False, comment="关联工单ID")
    feedback = relationship("app.models.feedback.Feedback", back_populates="comments")
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="评论用户ID")
    user = relationship("User", lazy="selectin")
    
    content = Column(Text, nullable=False, comment="评论内容")
    media_urls = Column(JSON, nullable=True, comment="附件图片URL列表")
    
    # 评论类型
    comment_type = Column(String(20), default="user", comment="评论类型: user/staff/system")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<FeedbackComment(id={self.id}, feedback_id={self.feedback_id})>"
