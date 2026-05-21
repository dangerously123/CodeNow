from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form, Request
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
import os
import uuid
from datetime import datetime, timezone
from PIL import Image
import io
from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole
from app.models.feedback import FeedbackType, FeedbackStatus
from app.schemas.feedback import (
    FeedbackCreate, FeedbackUpdate, FeedbackResponse, FeedbackCreateResponse,
    FeedbackListResponse, FeedbackStatusUpdate, FeedbackAssign,
    FeedbackReview, FeedbackCommentCreate, FeedbackCommentResponse,
    FeedbackTimelineResponse, FeedbackTimelineItem,
    FeedbackFormConfig, FormFieldConfig, UploadResponse,
    FeedbackCategoryCreate, FeedbackCategoryUpdate, FeedbackCategoryResponse
)
from app.services.feedback_service import feedback_service
from app.core.config import settings
from app.config.category_mapping import CATEGORY_MAPPING, REVERSE_MAPPING, get_main_category, get_sub_categories

router = APIRouter()


@router.get("/form-config", response_model=FeedbackFormConfig)
async def get_feedback_form_config(
    current_user: User = Depends(get_current_active_user)
):
    """获取事件登记表单配置（用于前端动态渲染表单）"""
    
    # 表单分组配置
    sections = [
        {
            "id": "basic",
            "title": "基本信息",
            "icon": "info",
            "fields": ["type", "title"]
        },
        {
            "id": "location",
            "title": "位置信息",
            "icon": "location",
            "fields": ["location", "location_remark", "household_number"]
        },
        {
            "id": "detail",
            "title": "问题详情",
            "icon": "edit",
            "fields": ["description", "media_files"]
        },
        {
            "id": "contact",
            "title": "联系信息",
            "icon": "phone",
            "fields": ["contact_name", "contact_phone"]
        }
    ]
    
    # 字段详细配置
    field_configs = [
        FormFieldConfig(
            field_name="type",
            label="事件分类",
            type="select",
            required=True,
            placeholder="请选择事件类型",
            tips="选择最符合的问题类型，有助于快速处理"
        ),
        FormFieldConfig(
            field_name="title",
            label="问题标题",
            type="text",
            required=True,
            placeholder="请简要描述问题（如：水龙头漏水）",
            max_length=200,
            tips="简洁明了地描述问题，不超过50字"
        ),
        FormFieldConfig(
            field_name="location",
            label="发生位置",
            type="location",
            required=True,
            placeholder="点击获取当前位置",
            tips="请允许定位权限，或手动选择位置"
        ),
        FormFieldConfig(
            field_name="location_remark",
            label="位置补充",
            type="text",
            required=False,
            placeholder="补充位置描述（如：靠近大门、电梯旁等）",
            max_length=200,
            tips="有助于维修人员快速找到具体位置"
        ),
        FormFieldConfig(
            field_name="household_number",
            label="户号/房间号",
            type="text",
            required=False,
            placeholder="请输入户号或房间号",
            max_length=50,
            tips="如：1-2-301 或 1号楼2单元301室"
        ),
        FormFieldConfig(
            field_name="description",
            label="问题描述",
            type="textarea",
            required=True,
            placeholder="请详细描述问题情况...",
            max_length=2000,
            tips="详细描述问题现象、发生时间等，有助于快速解决"
        ),
        FormFieldConfig(
            field_name="media_files",
            label="图片/视频",
            type="image",
            required=False,
            placeholder="点击上传图片或视频",
            tips="支持拍照或从相册选择，最多9张图片或1个视频",
            show_when={
                "upload_options": ["camera", "album"],  # 前端显示拍照和相册两个选项
                "max_count": 9,  # 最多9张
                "accept_types": ["image/*", "video/*"]  # 接受的文件类型
            }
        ),
        FormFieldConfig(
            field_name="contact_name",
            label="联系人",
            type="text",
            required=False,
            placeholder="请输入联系人姓名",
            max_length=50,
            tips="方便维修人员联系确认"
        ),
        FormFieldConfig(
            field_name="contact_phone",
            label="联系电话",
            type="phone",
            required=True,
            placeholder="请输入联系电话",
            max_length=20,
            tips="维修人员会通过此电话与您联系"
        )
    ]
    
    return FeedbackFormConfig(
        sections=sections,
        field_configs=field_configs
    )


@router.post("", response_model=FeedbackCreateResponse)
async def create_feedback(
    feedback_data: FeedbackCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """创建问题反馈"""
    # 如果没有提供联系信息，使用用户绑定的信息
    if not feedback_data.contact.contact_phone and current_user.phone:
        feedback_data.contact.contact_phone = current_user.phone
    
    feedback = await feedback_service.create_feedback(
        db=db,
        user_id=current_user.id,
        feedback_data=feedback_data
    )
    return feedback


@router.get("", response_model=Dict[str, Any])
async def get_feedbacks(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[FeedbackStatus] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取反馈列表 - 仅返回当前用户的工单"""
    skip = (page - 1) * limit
    
    # 获取当前用户的工单列表
    feedbacks = await feedback_service.get_user_feedbacks(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status
    )
    
    # 计算当前用户的工单总数
    from sqlalchemy import func, select
    from app.models.feedback import Feedback
    query = select(func.count(Feedback.id)).where(Feedback.user_id == current_user.id)
    if status:
        query = query.where(Feedback.status == status)
    result = await db.execute(query)
    total = result.scalar() or 0
    
    # 转换为字典列表，避免序列化问题
    feedback_items = []
    for feedback in feedbacks:
        feedback_dict = {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "type": feedback.type,
            "title": feedback.title,
            "description": feedback.description,
            "status": feedback.status,
            "priority": feedback.priority,
            "created_at": feedback.created_at,
            "address": feedback.address,
            "building": feedback.building,
            "unit": feedback.unit,
            "room": feedback.room,
            "is_public_area": feedback.is_public_area,
            "public_area_name": feedback.public_area_name,
            "contact_phone": feedback.contact_phone,
            "contact_name": feedback.contact_name,
            "location_remark": feedback.location_remark,
            "household_number": feedback.household_number,
            "media_files": [
                {
                    "id": media.id,
                    "media_type": media.media_type,
                    "file_url": media.file_url,
                    "thumbnail_url": media.thumbnail_url,
                    "file_size": media.file_size,
                    "duration": media.duration,
                    "created_at": media.created_at
                }
                for media in feedback.media_files
            ],
            "comments": [
                {
                    "id": comment.id,
                    "user_id": comment.user_id,
                    "content": comment.content,
                    "media_urls": comment.media_urls,
                    "comment_type": comment.comment_type,
                    "created_at": comment.created_at
                }
                for comment in feedback.comments
            ]
        }
        feedback_items.append(feedback_dict)
    
    return {
        "items": feedback_items,
        "total": total
    }


# ========== 分类映射接口（随手拍专用） ==========

@router.get("/category-mapping", response_model=dict)
async def get_category_mapping():
    """
    获取分类映射关系（用于随手拍功能）
    
    返回：
    - main_categories: 随手拍显示的4个大类（问题类、建议类、投诉类、其他类）
    - mapping: 数据库详细分类到大类的映射
    - reverse_mapping: 大类到数据库详细分类的反向映射
    """
    main_categories = [
        {"value": "problem", "label": "问题类", "icon": "⚠️"},
        {"value": "suggestion", "label": "建议类", "icon": "💡"},
        {"value": "complaint", "label": "投诉类", "icon": "😤"},
        {"value": "other", "label": "其他类", "icon": "📝"}
    ]
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "main_categories": main_categories,
            "mapping": REVERSE_MAPPING,
            "reverse_mapping": CATEGORY_MAPPING
        }
    }

@router.get("/category-mapping/{main_category}", response_model=dict)
async def get_sub_categories_by_main(main_category: str):
    """
    获取指定大类下的所有详细分类
    """
    sub_categories = get_sub_categories(main_category)
    
    if not sub_categories:
        return {
            "code": 200,
            "message": "获取成功",
            "data": {
                "main_category": main_category,
                "sub_categories": []
            }
        }
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "main_category": main_category,
            "sub_categories": sub_categories
        }
    }

# ========== 反馈分类管理接口 ==========

@router.post("/categories", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_feedback_category(
    category_data: FeedbackCategoryCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    创建反馈分类
    """
    # 暂时移除权限检查，允许无认证访问
    
    try:
        category = await feedback_service.create_feedback_category(db, category_data)
        return {
            "code": 201,
            "message": "分类创建成功",
            "data": FeedbackCategoryResponse.model_validate(category)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "创建分类失败",
                "error": str(e)
            }
        )


@router.get("/categories", response_model=dict)
async def get_feedback_categories(
    page: int = Query(1, ge=1, description="当前页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取反馈分类列表
    """
    # 暂时移除权限检查，允许无认证访问
    try:
        skip = (page - 1) * page_size
        categories, total = await feedback_service.get_feedback_categories(db, skip, page_size)
        items = [FeedbackCategoryResponse.model_validate(category) for category in categories]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取分类失败",
                "error": str(e)
            }
        )


@router.get("/categories/{category_id}", response_model=FeedbackCategoryResponse)
async def get_feedback_category(
    category_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    获取反馈分类详情
    """
    # 暂时移除权限检查，允许无认证访问
    category = await feedback_service.get_feedback_category(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return FeedbackCategoryResponse.model_validate(category)


@router.put("/categories/{category_id}", response_model=FeedbackCategoryResponse)
async def update_feedback_category(
    category_id: int,
    category_data: FeedbackCategoryUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    更新反馈分类
    """
    # 暂时移除权限检查，允许无认证访问
    
    category = await feedback_service.update_feedback_category(db, category_id, category_data)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return FeedbackCategoryResponse.model_validate(category)


@router.delete("/categories/{category_id}", response_model=dict)
async def delete_feedback_category(
    category_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    删除反馈分类
    """
    # 暂时移除权限检查，允许无认证访问
    
    success = await feedback_service.delete_feedback_category(db, category_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="分类不存在"
        )
    return {
        "code": 200,
        "message": "分类删除成功"
    }


@router.get("/{feedback_id}", response_model=FeedbackResponse)
async def get_feedback_detail(
    feedback_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取反馈详情"""
    # 管理员和所有工作人员可以查看所有工单的详情
    # 普通用户只能查看自己的工单
    if current_user.role in ["manager", "staff_maintenance", "staff_venue", "staff_restaurant", "admin"]:
        feedback = await feedback_service.get_feedback_by_id(
            db, feedback_id
        )
    else:
        feedback = await feedback_service.get_feedback_by_id(
            db, feedback_id, current_user.id
        )
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    return feedback


@router.put("/{feedback_id}", response_model=FeedbackResponse)
async def update_feedback(
    feedback_id: int,
    feedback_data: FeedbackUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """更新反馈信息（仅提交后可修改）"""
    feedback = await feedback_service.get_feedback_by_id(
        db, feedback_id, current_user.id
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 允许在已提交、处理中或已驳回状态下修改
    if feedback.status not in [FeedbackStatus.submitted, FeedbackStatus.processing, FeedbackStatus.rejected]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单状态不允许修改"
        )
    
    # 所有工作人员只能修改分配给自己的工单
    if current_user.role in ["staff_maintenance", "staff_venue", "staff_restaurant"]:
        if feedback.assignee_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权修改此工单"
            )
    
    updated_feedback = await feedback_service.update_feedback(
        db, feedback, feedback_data
    )
    return updated_feedback


@router.get("/{feedback_id}/timeline", response_model=FeedbackTimelineResponse)
async def get_feedback_timeline(
    feedback_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取工单进度时间轴"""
    # 管理员和所有工作人员可以查看所有工单的时间轴
    # 普通用户只能查看自己的工单时间轴
    if current_user.role in ["manager", "staff_maintenance", "staff_venue", "staff_restaurant", "admin"]:
        feedback = await feedback_service.get_feedback_by_id(
            db, feedback_id
        )
    else:
        feedback = await feedback_service.get_feedback_by_id(
            db, feedback_id, current_user.id
        )
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    timeline_data = feedback_service.get_timeline(feedback)
    timeline_items = [FeedbackTimelineItem(**item) for item in timeline_data]
    
    return FeedbackTimelineResponse(
        feedback_id=feedback.id,
        feedback_no=feedback.feedback_no,
        current_status=feedback.status,
        timeline=timeline_items
    )


@router.post("/{feedback_id}/comments", response_model=FeedbackCommentResponse)
async def add_comment(
    feedback_id: int,
    comment_data: FeedbackCommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """添加评论/留言"""
    # 管理员和工作人员可以回复所有工单，普通用户只能回复自己的工单
    if current_user.role in ["manager", "staff_maintenance", "staff_venue", "staff_restaurant", "admin"]:
        feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    else:
        feedback = await feedback_service.get_feedback_by_id(db, feedback_id, current_user.id)
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    comment = await feedback_service.add_comment(
        db, feedback_id, current_user.id, comment_data
    )
    
    return FeedbackCommentResponse(
        id=comment.id,
        user_id=comment.user_id,
        user_nickname=current_user.nickname,
        user_avatar=current_user.avatar_url,
        content=comment.content,
        media_urls=comment.media_urls,
        comment_type=comment.comment_type,
        created_at=comment.created_at
    )


@router.get("/{feedback_id}/comments", response_model=List[FeedbackCommentResponse])
async def get_comments(
    feedback_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取评论列表"""
    # 管理员和所有工作人员可以查看所有工单的评论
    # 普通用户只能查看自己的工单评论
    if current_user.role in ["manager", "staff_maintenance", "staff_venue", "staff_restaurant", "admin"]:
        feedback = await feedback_service.get_feedback_by_id(
            db, feedback_id
        )
    else:
        feedback = await feedback_service.get_feedback_by_id(
            db, feedback_id, current_user.id
        )
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    comments = await feedback_service.get_comments(db, feedback_id)
    
    result = []
    for comment in comments:
        result.append(FeedbackCommentResponse(
            id=comment.id,
            user_id=comment.user_id,
            user_nickname=comment.user.nickname if comment.user else None,
            user_avatar=comment.user.avatar_url if comment.user else None,
            content=comment.content,
            media_urls=comment.media_urls,
            comment_type=comment.comment_type,
            created_at=comment.created_at
        ))
    
    return result


@router.post("/{feedback_id}/review", response_model=FeedbackResponse)
async def add_review(
    feedback_id: int,
    review_data: FeedbackReview,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """评价工单"""
    feedback = await feedback_service.get_feedback_by_id(
        db, feedback_id, current_user.id
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 只允许在已完成状态下评价
    if feedback.status != FeedbackStatus.completed:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单未完成，无法评价"
        )
    
    # 检查是否已评价
    if feedback.rating is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单已评价"
        )
    
    updated_feedback = await feedback_service.add_review(db, feedback, review_data)
    return updated_feedback


@router.post("/upload", response_model=UploadResponse)
async def upload_file(
    request: Request,
    file: UploadFile = File(..., description="上传的文件（图片或视频）"),
    source_type: Optional[str] = Form(None, description="图片来源: camera-拍照, album-相册"),
    current_user: User = Depends(get_current_active_user)
):
    """
    上传文件（图片/视频）
    
    支持从相册选择或摄像头拍照上传
    - source_type: camera (拍照) 或 album (相册)
    """
    # 检查文件类型
    allowed_image_types = settings.ALLOWED_IMAGE_TYPES if hasattr(settings, 'ALLOWED_IMAGE_TYPES') else [
        "image/jpeg", "image/png", "image/gif", "image/webp"
    ]
    allowed_video_types = settings.ALLOWED_VIDEO_TYPES if hasattr(settings, 'ALLOWED_VIDEO_TYPES') else [
        "video/mp4", "video/quicktime", "video/webm"
    ]
    allowed_types = allowed_image_types + allowed_video_types
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的文件类型: {file.content_type}"
        )
    
    # 读取文件内容
    content = await file.read()
    original_size = len(content)
    
    # 生成文件名
    file_ext = os.path.splitext(file.filename)[1].lower()
    if not file_ext:
        # 根据content_type推断扩展名
        ext_map = {
            "image/jpeg": ".jpg",
            "image/png": ".png",
            "image/gif": ".gif",
            "image/webp": ".webp",
            "video/mp4": ".mp4",
            "video/quicktime": ".mov",
            "video/webm": ".webm"
        }
        file_ext = ext_map.get(file.content_type, ".jpg")
    
    new_filename = f"{uuid.uuid4().hex}{file_ext}"
    
    # 按日期创建目录
    today = datetime.now().strftime("%Y%m%d")
    upload_dir = os.path.join(settings.UPLOAD_DIR, today)
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, new_filename)
    
    # 图片处理：如果是图片且大于1MB，进行压缩
    width, height = None, None
    thumbnail_url = None
    is_compressed = False
    
    if file.content_type in allowed_image_types and original_size > 1024 * 1024:
        try:
            img = Image.open(io.BytesIO(content))
            width, height = img.size
            
            # 压缩图片（最大边不超过1920，质量85%）
            max_size = 1920
            if max(width, height) > max_size:
                ratio = max_size / max(width, height)
                new_width = int(width * ratio)
                new_height = int(height * ratio)
                img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                width, height = new_width, new_height
            
            # 保存压缩后的图片
            output = io.BytesIO()
            if file.content_type == "image/png":
                img.save(output, format="PNG", optimize=True)
            else:
                img.save(output, format="JPEG", quality=85, optimize=True)
            content = output.getvalue()
            is_compressed = True
            
            # 生成缩略图
            img.thumbnail((300, 300))
            thumb_output = io.BytesIO()
            img.save(thumb_output, format="JPEG", quality=70)
            thumb_filename = f"thumb_{new_filename}"
            thumb_path = os.path.join(upload_dir, thumb_filename)
            with open(thumb_path, "wb") as thumb_f:
                thumb_f.write(thumb_output.getvalue())
            
        except Exception as e:
            # 压缩失败，使用原图
            pass
    
    # 保存文件
    with open(file_path, "wb") as f:
        f.write(content)
    
    # 获取基础URL
    scheme = request.url.scheme
    host = request.url.hostname
    port = request.url.port
    
    if port and port not in (80, 443):
        base_url = f"{scheme}://{host}:{port}"
    else:
        base_url = f"{scheme}://{host}"
    
    # 返回文件URL（使用完整的HTTP URL）
    file_url = f"{base_url}/uploads/{today}/{new_filename}"
    if thumbnail_url:
        thumbnail_url = f"{base_url}/uploads/{today}/{thumb_filename}"
    
    # 根据来源类型返回提示
    tips = None
    if source_type == "camera":
        tips = "照片已保存"
    elif source_type == "album":
        tips = "图片已选择"
    
    return UploadResponse(
        file_url=file_url,
        file_name=new_filename,
        file_size=len(content),
        content_type=file.content_type,
        thumbnail_url=thumbnail_url,
        width=width,
        height=height,
        source_type=source_type,
        tips=tips
    )


# ========== 管理人员接口 ==========

@router.get("/admin/all", response_model=List[FeedbackListResponse])
async def get_all_feedbacks(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[FeedbackStatus] = Query(None),
    feedback_type: Optional[str] = Query(None, description="反馈类型，多个类型用逗号分隔"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取所有工单（管理员/职工用）"""
    if current_user.role not in ["manager", "staff_maintenance", "staff_venue", "staff_restaurant", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问"
        )
    
    # 处理多个类型的情况
    feedback_types = None
    if feedback_type:
        feedback_types = [t.strip() for t in feedback_type.split(',')]
    
    feedbacks = await feedback_service.get_all_feedbacks(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        feedback_types=feedback_types
    )
    return feedbacks


@router.get("/staff/assigned", response_model=List[FeedbackListResponse])
async def get_assigned_feedbacks(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[FeedbackStatus] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取分配给当前职工的工单"""
    if current_user.role not in [UserRole.staff_maintenance, UserRole.staff_venue, UserRole.staff_restaurant, UserRole.manager]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问"
        )
    
    feedbacks = await feedback_service.get_feedbacks_by_assignee(
        db=db,
        assignee_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status
    )
    return feedbacks


@router.post("/admin/{feedback_id}/assign", response_model=FeedbackResponse)
async def assign_feedback(
    feedback_id: int,
    assign_data: FeedbackAssign,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """派单（管理员用）"""
    if current_user.role not in [UserRole.manager, UserRole.admin]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作"
        )
    
    feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    updated_feedback = await feedback_service.assign_feedback(db, feedback, assign_data)
    return updated_feedback


@router.post("/admin/{feedback_id}/status", response_model=FeedbackResponse)
async def update_feedback_status(
    feedback_id: int,
    status_data: FeedbackStatusUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """更新工单状态（职工/管理员用）"""
    if current_user.role not in [UserRole.staff_maintenance, UserRole.staff_venue, UserRole.staff_restaurant, UserRole.manager, UserRole.admin]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作"
        )
    
    feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 所有工作人员只能处理分配给自己的工单
    if current_user.role in ["staff_maintenance", "staff_venue", "staff_restaurant"]:
        if feedback.assignee_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="无权处理此工单"
            )
    
    updated_feedback = await feedback_service.update_status(
        db, feedback, status_data, current_user.id
    )
    return updated_feedback
