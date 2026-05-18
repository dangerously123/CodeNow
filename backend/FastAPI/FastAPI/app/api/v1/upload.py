from fastapi import APIRouter, UploadFile, File, HTTPException, status, Request
import os
from datetime import datetime
import shutil
from app.core.config import settings

router = APIRouter()

# 确保上传目录存在
UPLOAD_DIR = settings.UPLOAD_DIR
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# 确保视频和语音子目录存在
VIDEO_DIR = os.path.join(UPLOAD_DIR, "videos")
VOICE_DIR = os.path.join(UPLOAD_DIR, "voices")
for dir_path in [VIDEO_DIR, VOICE_DIR]:
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)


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


def save_uploaded_file(file: UploadFile, target_dir: str) -> str:
    """
    保存上传的文件并返回文件名
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    file_extension = os.path.splitext(file.filename)[1]
    filename = f"{timestamp}{file_extension}"
    file_path = os.path.join(target_dir, filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    return filename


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
        
        filename = save_uploaded_file(file, UPLOAD_DIR)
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
        
        filename = save_uploaded_file(file, VIDEO_DIR)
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
        
        filename = save_uploaded_file(file, VOICE_DIR)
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
