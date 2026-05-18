from fastapi import APIRouter, UploadFile, File, HTTPException, status, Request
import os
from datetime import datetime
import shutil
import logging
from app.core.config import settings

router = APIRouter()

logger = logging.getLogger(__name__)

# 确保上传目录存在
UPLOAD_DIR = settings.UPLOAD_DIR
VIDEO_DIR = os.path.join(UPLOAD_DIR, "videos")
VOICE_DIR = os.path.join(UPLOAD_DIR, "voices")


def ensure_directory_exists(dir_path: str) -> None:
    """确保目录存在，不存在则创建"""
    if not os.path.exists(dir_path):
        os.makedirs(dir_path, exist_ok=True)
        logger.info(f"创建目录: {dir_path}")


def get_base_url(request: Request) -> str:
    """
    从请求中获取基础URL，支持HTTP和HTTPS
    """
    scheme = request.url.scheme
    host = request.url.hostname
    port = request.url.port
    
    if port and port not in (80, 443):
        return f"{scheme}://{host}:{port}"
    return f"{scheme}://{host}"


async def save_uploaded_file(file: UploadFile, target_dir: str) -> str:
    """
    保存上传的文件并返回文件名
    """
    # 确保目标目录存在
    ensure_directory_exists(target_dir)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_extension = os.path.splitext(file.filename)[1]
    if not file_extension:
        file_extension = ".dat"
    
    filename = f"{timestamp}{file_extension}"
    file_path = os.path.join(target_dir, filename)
    
    print(f"[DEBUG] 保存文件: {file_path}")
    print(f"[DEBUG] 文件大小: {file.size if file.size else '未知'}")
    
    try:
        # 读取文件内容
        content = await file.read()
        print(f"[DEBUG] 读取内容大小: {len(content)} bytes")
        
        # 保存文件
        with open(file_path, "wb") as buffer:
            buffer.write(content)
        
        # 验证文件是否保存成功
        if os.path.exists(file_path):
            file_size = os.path.getsize(file_path)
            print(f"[DEBUG] 文件保存成功: {file_path}, 大小: {file_size} bytes")
            return filename
        else:
            raise Exception("文件保存后不存在")
    except Exception as e:
        print(f"[ERROR] 保存文件失败: {str(e)}")
        raise


@router.post("/image", response_model=dict)
async def upload_image(
    request: Request,
    file: UploadFile = File(...)
):
    """
    上传图片
    """
    try:
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": 400,
                    "message": "只支持图片文件"
                }
            )
        
        filename = await save_uploaded_file(file, UPLOAD_DIR)
        base_url = get_base_url(request)
        file_url = f"{base_url}/uploads/{filename}"
        
        return {
            "success": True,
            "data": {
                "url": file_url,
                "filename": filename
            },
            "message": "上传成功"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "上传失败",
                "error": str(e)
            }
        )


@router.post("/video", response_model=dict)
async def upload_video(
    request: Request,
    file: UploadFile = File(...)
):
    """
    上传视频
    """
    try:
        allowed_types = settings.ALLOWED_VIDEO_TYPES
        if file.content_type not in allowed_types:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": 400,
                    "message": f"只支持视频文件，支持类型: {allowed_types}"
                }
            )
        
        filename = await save_uploaded_file(file, VIDEO_DIR)
        base_url = get_base_url(request)
        file_url = f"{base_url}/uploads/videos/{filename}"
        
        return {
            "success": True,
            "data": {
                "url": file_url,
                "filename": filename,
                "thumbnail_url": None,
                "duration": 0
            },
            "message": "上传成功"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "上传失败",
                "error": str(e)
            }
        )


@router.post("/voice", response_model=dict)
async def upload_voice(
    request: Request,
    file: UploadFile = File(...)
):
    """
    上传语音
    """
    try:
        if not file.content_type.startswith("audio/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": 400,
                    "message": "只支持音频文件"
                }
            )
        
        filename = await save_uploaded_file(file, VOICE_DIR)
        base_url = get_base_url(request)
        file_url = f"{base_url}/uploads/voices/{filename}"
        
        return {
            "success": True,
            "data": {
                "url": file_url,
                "filename": filename,
                "duration": 0
            },
            "message": "上传成功"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "上传失败",
                "error": str(e)
            }
        )
