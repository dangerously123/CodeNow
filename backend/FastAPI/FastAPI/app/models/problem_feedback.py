from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, ForeignKey, Float, Boolean, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum


class ProblemFeedbackType(str, enum.Enum):
    feature = "feature"            # 功能建议
    content = "content"            # 内容错误
    experience = "experience"      # 使用体验
    water = "water"                # 水管维修
    electricity = "electricity"    # 电路维修
    internet = "internet"          # 网络维修
    gas = "gas"                    # 燃气维修
    appliance = "appliance"        # 家电维修
    repair = "repair"              # 综合维修
    other = "other"                # 其他


class ProblemFeedbackStatus(str, enum.Enum):
    pending = "pending"            # 待处理
    processing = "processing"      # 处理中
    resolved = "resolved"          # 已解决
    closed = "closed"              # 已关闭
    completed = "completed"        # 已完成


class ProblemFeedbackPriority(str, enum.Enum):
    low = "low"                    # 低
    medium = "medium"              # 中
    high = "high"                  # 高


class ProblemFeedback(Base):
    __tablename__ = "problem_feedbacks"
    
    id = Column(Integer, primary_key=True, index=True)
    feedback_no = Column(String(50), unique=True, index=True, nullable=False, comment="反馈编号")
    
    # 关联用户
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="提交用户ID")
    user = relationship("User", foreign_keys=[user_id])
    
    # 问题信息
    type = Column(Enum(ProblemFeedbackType), nullable=False, comment="问题类型")
    title = Column(String(200), nullable=False, comment="问题标题")
    description = Column(Text, nullable=False, comment="问题描述")
    
    # 联系信息
    contact_info = Column(String(200), nullable=True, comment="联系方式")
    
    # 状态和优先级
    status = Column(Enum(ProblemFeedbackStatus), default=ProblemFeedbackStatus.pending, comment="状态")
    priority = Column(Enum(ProblemFeedbackPriority), default=ProblemFeedbackPriority.medium, comment="优先级")
    
    # 处理信息
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="处理人员ID")
    assignee = relationship("User", foreign_keys=[assignee_id])
    assigned_at = Column(DateTime(timezone=True), nullable=True, comment="分配时间")
    solution = Column(Text, nullable=True, comment="解决方案")
    completed_at = Column(DateTime(timezone=True), nullable=True, comment="完成时间")
    
    # 物业维修专用字段
    repair_time = Column(DateTime(timezone=True), nullable=True, comment="预约维修时间")
    entrance_info = Column(String(100), nullable=True, comment="入口信息（如：1号楼东门）")
    room_number = Column(String(100), nullable=True, comment="房号信息")
    is_maintenance = Column(Boolean, default=False, comment="是否为物业维修工单")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
    
    # 关联媒体文件
    media_files = relationship("app.models.problem_feedback.ProblemFeedbackMedia", back_populates="feedback", cascade="all, delete-orphan", lazy="selectin")
    # 关联评论
    comments = relationship("app.models.problem_feedback.ProblemFeedbackComment", back_populates="feedback", cascade="all, delete-orphan", lazy="selectin")
    
    def __repr__(self):
        return f"<ProblemFeedback(id={self.id}, feedback_no={self.feedback_no}, status={self.status})>"


class ProblemFeedbackMedia(Base):
    __tablename__ = "problem_feedback_media"
    
    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("problem_feedbacks.id"), nullable=False, comment="关联反馈ID")
    feedback = relationship("ProblemFeedback", back_populates="media_files")
    
    media_type = Column(String(20), nullable=False, comment="媒体类型: image/video/voice")
    file_url = Column(String(500), nullable=False, comment="文件URL")
    thumbnail_url = Column(String(500), nullable=True, comment="缩略图URL")
    file_size = Column(Integer, nullable=True, comment="文件大小(字节)")
    duration = Column(Integer, nullable=True, comment="视频时长(秒)")
    
    # 上传者类型: user-用户报修时上传, staff-维修人员完成时上传
    uploader_type = Column(String(20), default="user", comment="上传者类型: user/staff")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<ProblemFeedbackMedia(id={self.id}, feedback_id={self.feedback_id}, type={self.media_type})>"


class ProblemFeedbackComment(Base):
    __tablename__ = "problem_feedback_comments"
    
    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(Integer, ForeignKey("problem_feedbacks.id"), nullable=False, comment="关联反馈ID")
    feedback = relationship("app.models.problem_feedback.ProblemFeedback", back_populates="comments")
    
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="评论用户ID")
    user = relationship("User", lazy="selectin")
    
    content = Column(Text, nullable=False, comment="评论内容")
    media_urls = Column(JSON, nullable=True, comment="附件图片URL列表")
    
    # 评论类型
    comment_type = Column(String(20), default="user", comment="评论类型: user/staff/system")
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<ProblemFeedbackComment(id={self.id}, feedback_id={self.feedback_id})>"
