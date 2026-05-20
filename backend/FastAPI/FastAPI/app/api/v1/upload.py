from fastapi import APIRouter, UploadFile, File, HTTPException, status, Request, Depends, Response
import os
from datetime import datetime
import shutil
import logging
import re
from app.core.config import settings
from app.api.deps import get_current_user
from app.models.user import User
from fastapi.responses import FileResponse
import mimetypes

try:
    import ffmpeg
    FFMPEG_AVAILABLE = True
except ImportError:
    FFMPEG_AVAILABLE = False
    print("[WARNING] ffmpeg-python not installed, video thumbnails will not be generated")

router = APIRouter()

logger = logging.getLogger(__name__)

# 确保上传目录存在
UPLOAD_DIR = settings.UPLOAD_DIR
VIDEO_DIR = os.path.join(UPLOAD_DIR, "videos")
VOICE_DIR = os.path.join(UPLOAD_DIR, "voices")
THUMBNAIL_DIR = os.path.join(UPLOAD_DIR, "thumbnails")

# 确保目录存在
os.makedirs(THUMBNAIL_DIR, exist_ok=True)


def ensure_directory_exists(dir_path: str) -> None:
    """确保目录存在，不存在则创建"""
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)


def generate_video_thumbnail(video_path: str, thumbnail_dir: str) -> str:
    """
    从视频中生成缩略图
    :param video_path: 视频文件路径
    :param thumbnail_dir: 缩略图保存目录
    :return: 缩略图文件名，失败返回None
    """
    video_filename = os.path.basename(video_path)
    thumbnail_name = os.path.splitext(video_filename)[0] + ".jpg"
    thumbnail_path = os.path.join(thumbnail_dir, thumbnail_name)
    
    print(f"[DEBUG] 生成视频缩略图: {video_path} -> {thumbnail_path}")
    
    # 尝试使用ffmpeg生成缩略图
    try:
        if FFMPEG_AVAILABLE:
            (
                ffmpeg
                .input(video_path, ss=0)
                .output(thumbnail_path, vframes=1, q=2)
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True)
            )
        else:
            import subprocess
            result = subprocess.run(
                ["ffmpeg", "-i", video_path, "-ss", "0", "-vframes", "1", "-q:v", "2", "-y", thumbnail_path],
                capture_output=True,
                text=True
            )
            if result.returncode != 0:
                print(f"[WARNING] ffmpeg命令执行失败: {result.stderr}")
                raise Exception(f"ffmpeg failed")
        
        print(f"[DEBUG] 缩略图生成成功: {thumbnail_path}")
        return thumbnail_name
        
    except FileNotFoundError:
        print("[WARNING] ffmpeg可执行文件未找到，创建占位图")
        return create_video_placeholder(thumbnail_path)
    except Exception as e:
        print(f"[WARNING] ffmpeg生成缩略图失败: {str(e)}，创建占位图")
        return create_video_placeholder(thumbnail_path)


def create_video_placeholder(output_path: str) -> str:
    """
    创建视频占位图（当ffmpeg不可用时使用）
    :param output_path: 输出路径
    :return: 文件名，失败返回None
    """
    try:
        # 尝试使用PIL创建简单的占位图
        try:
            from PIL import Image, ImageDraw, ImageFont
            
            # 创建一个128x128的视频占位图
            img = Image.new('RGB', (128, 128), color=(30, 30, 30))
            draw = ImageDraw.Draw(img)
            
            # 绘制播放按钮图标
            center_x, center_y = 64, 64
            triangle_points = [
                (center_x - 20, center_y - 15),
                (center_x + 25, center_y),
                (center_x - 20, center_y + 15)
            ]
            draw.polygon(triangle_points, fill=(255, 255, 255))
            
            # 添加"视频"文字
            try:
                font = ImageFont.truetype("arial.ttf", 12)
            except:
                font = ImageFont.load_default()
            
            text = "VIDEO"
            # 使用textbbox替代textsize（Pillow 10+移除了textsize）
            bbox = draw.textbbox((0, 0), text, font=font)
            text_width = bbox[2] - bbox[0]
            text_height = bbox[3] - bbox[1]
            draw.text((64 - text_width//2, 90), text, fill=(150, 150, 150), font=font)
            
            img.save(output_path, "JPEG")
            print(f"[DEBUG] 已创建视频占位图: {output_path}")
            return os.path.basename(output_path)
            
        except ImportError:
            # PIL不可用，创建一个简单的纯色图片
            print("[WARNING] PIL不可用，无法创建占位图")
            return None
            
    except Exception as e:
        print(f"[ERROR] 创建占位图失败: {str(e)}")
        return None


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
    保存上传的文件并返回文件名（流式写入）
    """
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
        file_size = 0
        chunk_size = 1024 * 1024  
        
        with open(file_path, "wb") as buffer:
            while True:
                chunk = await file.read(chunk_size)
                if not chunk:
                    break
                file_size += len(chunk)
                
                if file_size > settings.MAX_FILE_SIZE:
                    max_size_mb = settings.MAX_FILE_SIZE // (1024 * 1024)
                    raise HTTPException(
                        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                        detail={
                            "code": 413,
                            "message": f"文件大小超过限制，最大支持 {max_size_mb}MB"
                        }
                    )
                
                buffer.write(chunk)
        
        print(f"[DEBUG] 文件保存成功: {file_path}, 大小: {file_size} bytes")
        return filename
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] 保存文件失败: {str(e)}")
        import traceback
        print(f"[ERROR] 完整错误堆栈:\n{traceback.format_exc()}")
        raise


@router.post("/image", response_model=dict)
async def upload_image(
    request: Request,
    file: UploadFile = File(...)
):
    """
    上传图片（兼容视频和音频自动识别）
    """
    try:
        print(f"[DEBUG] 上传图片接口被调用")
        print(f"[DEBUG] 请求路径: {request.url.path}")
        print(f"[DEBUG] 文件信息 - 文件名: {file.filename}, Content-Type: {file.content_type}")
        print(f"[DEBUG] UPLOAD_DIR: {UPLOAD_DIR}")
        print(f"[DEBUG] UPLOAD_DIR 存在: {os.path.exists(UPLOAD_DIR)}")
        
        content_type = file.content_type
        
        if content_type.startswith("image/"):
            target_dir = UPLOAD_DIR
            url_prefix = "/uploads"
            file_type = "image"
        elif content_type in settings.ALLOWED_VIDEO_TYPES:
            print(f"[DEBUG] 检测到视频文件，自动处理")
            target_dir = VIDEO_DIR
            url_prefix = "/uploads/videos"
            file_type = "video"
        elif content_type.startswith("audio/"):
            print(f"[DEBUG] 检测到音频文件，自动处理")
            target_dir = VOICE_DIR
            url_prefix = "/uploads/voices"
            file_type = "audio"
        else:
            print(f"[ERROR] 文件类型不支持: {file.content_type}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": 400,
                    "message": f"不支持的文件类型: {content_type}"
                }
            )
        
        filename = await save_uploaded_file(file, target_dir)
        base_url = get_base_url(request)
        file_url = f"{base_url}{url_prefix}/{filename}"
        
        print(f"[DEBUG] 文件上传成功: {file_url}, 类型: {file_type}")
        
        result = {
            "success": True,
            "data": {
                "url": file_url,
                "filename": filename,
                "type": file_type
            },
            "message": "上传成功"
        }
        
        if file_type == "video":
            video_path = os.path.join(target_dir, filename)
            thumbnail_name = generate_video_thumbnail(video_path, THUMBNAIL_DIR)
            
            if thumbnail_name:
                thumbnail_url = f"{base_url}/uploads/thumbnails/{thumbnail_name}"
            else:
                thumbnail_url = None
            
            result["data"]["thumbnail_url"] = thumbnail_url
            result["data"]["duration"] = 0
        elif file_type == "audio":
            result["data"]["duration"] = 0
        
        return result
        
    except HTTPException as he:
        print(f"[ERROR] HTTP异常: {he.status_code} - {he.detail}")
        raise
    except Exception as e:
        print(f"[ERROR] 上传失败: {str(e)}")
        import traceback
        print(f"[ERROR] 完整错误堆栈:\n{traceback.format_exc()}")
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
        print(f"[DEBUG] 音频上传 - 文件名: {file.filename}, Content-Type: {file.content_type}")
        
        allowed_audio_types = ["audio/", "application/octet-stream", "video/mp4", "video/quicktime"]
        is_audio = any(file.content_type.startswith(t) for t in allowed_audio_types if t.endswith("/"))
        is_octet_stream = file.content_type == "application/octet-stream"
        
        audio_extensions = [".mp3", ".wav", ".aac", ".m4a", ".ogg", ".amr", ".wma"]
        file_ext = os.path.splitext(file.filename)[1].lower() if file.filename else ""
        is_audio_by_ext = file_ext in audio_extensions
        
        if not (is_audio or is_octet_stream or is_audio_by_ext):
            print(f"[WARNING] 未识别的音频类型: {file.content_type}, 文件扩展名: {file_ext}")
        
        filename = await save_uploaded_file(file, VOICE_DIR)
        base_url = get_base_url(request)
        file_url = f"{base_url}/uploads/voices/{filename}"
        
        print(f"[DEBUG] 音频上传成功: {file_url}")
        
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
        print(f"[ERROR] 音频上传失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "上传失败",
                "error": str(e)
            }
        )


@router.post("/file", response_model=dict)
async def upload_file(
    request: Request,
    file: UploadFile = File(...)
):
    """
    统一文件上传接口，自动识别文件类型
    """
    try:
        print(f"[DEBUG] 统一上传接口被调用")
        print(f"[DEBUG] 文件信息 - 文件名: {file.filename}, Content-Type: {file.content_type}")
        
        content_type = file.content_type
        
        if content_type.startswith("image/"):
            target_dir = UPLOAD_DIR
            url_prefix = "/uploads"
            file_type = "image"
        elif content_type in settings.ALLOWED_VIDEO_TYPES:
            target_dir = VIDEO_DIR
            url_prefix = "/uploads/videos"
            file_type = "video"
        elif content_type.startswith("audio/"):
            target_dir = VOICE_DIR
            url_prefix = "/uploads/voices"
            file_type = "audio"
        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": 400,
                    "message": f"不支持的文件类型: {content_type}"
                }
            )
        
        filename = await save_uploaded_file(file, target_dir)
        base_url = get_base_url(request)
        file_url = f"{base_url}{url_prefix}/{filename}"
        
        print(f"[DEBUG] 文件上传成功: {file_url}, 类型: {file_type}")
        
        result = {
            "success": True,
            "data": {
                "url": file_url,
                "filename": filename,
                "type": file_type
            },
            "message": "上传成功"
        }
        
        if file_type == "video":
            video_path = os.path.join(target_dir, filename)
            thumbnail_name = generate_video_thumbnail(video_path, THUMBNAIL_DIR)
            
            if thumbnail_name:
                thumbnail_url = f"{base_url}/uploads/thumbnails/{thumbnail_name}"
            else:
                thumbnail_url = None
            
            result["data"]["thumbnail_url"] = thumbnail_url
            result["data"]["duration"] = 0
        elif file_type == "audio":
            result["data"]["duration"] = 0
        
        return result
        
    except HTTPException as he:
        print(f"[ERROR] HTTP异常: {he.status_code} - {he.detail}")
        raise
    except Exception as e:
        print(f"[ERROR] 文件上传失败: {str(e)}")
        import traceback
        print(f"[ERROR] 完整错误堆栈:\n{traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "上传失败",
                "error": str(e)
            }
        )


@router.get("/download/audio/{filename}")
async def download_audio(
    filename: str,
    request: Request,
    current_user: User = Depends(get_current_user)
):
    """
    下载音频文件（需要认证）
    支持Range请求，解决HTMLAudioElement无法携带Authorization头的问题
    """
    try:
        file_path = os.path.join(VOICE_DIR, filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail={
                    "code": 404,
                    "message": "音频文件不存在"
                }
            )
        
        file_size = os.path.getsize(file_path)
        content_type, _ = mimetypes.guess_type(file_path)
        if not content_type:
            content_type = "audio/mpeg"
        
        range_header = request.headers.get("Range")
        
        if range_header:
            try:
                range_match = re.match(r"bytes=(\d+)-(\d+)?", range_header)
                if range_match:
                    start = int(range_match.group(1))
                    end = int(range_match.group(2)) if range_match.group(2) else file_size - 1
                    
                    if start >= file_size:
                        return Response(
                            status_code=status.HTTP_416_RANGE_NOT_SATISFIABLE,
                            headers={"Content-Range": f"bytes */{file_size}"}
                        )
                    
                    end = min(end, file_size - 1)
                    chunk_size = end - start + 1
                    
                    with open(file_path, "rb") as f:
                        f.seek(start)
                        content = f.read(chunk_size)
                    
                    headers = {
                        "Content-Range": f"bytes {start}-{end}/{file_size}",
                        "Content-Length": str(chunk_size),
                        "Accept-Ranges": "bytes",
                        "Content-Type": content_type
                    }
                    return Response(content, status_code=status.HTTP_206_PARTIAL_CONTENT, headers=headers)
            except Exception as e:
                print(f"[WARNING] Range请求解析失败: {str(e)}")
        
        return FileResponse(
            path=file_path,
            media_type=content_type,
            filename=filename,
            headers={
                "Accept-Ranges": "bytes",
                "Cache-Control": "public, max-age=31536000"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        print(f"[ERROR] 下载音频文件失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "下载失败",
                "error": str(e)
            }
        )


@router.post("/feedback-audio", response_model=dict)
async def upload_feedback_audio(
    request: Request,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """
    上传反馈音频文件（需要认证）
    供微信小程序使用，确保音频文件正确上传到服务器
    """
    try:
        print(f"[DEBUG] 反馈音频上传 - 文件名: {file.filename}, Content-Type: {file.content_type}")
        
        audio_extensions = [".mp3", ".wav", ".aac", ".m4a", ".ogg", ".amr", ".wma"]
        file_ext = os.path.splitext(file.filename)[1].lower() if file.filename else ""
        is_audio_by_ext = file_ext in audio_extensions
        is_audio_by_type = file.content_type and file.content_type.startswith("audio/")
        is_octet_stream = file.content_type == "application/octet-stream"
        
        if not (is_audio_by_type or is_octet_stream or is_audio_by_ext):
            print(f"[WARNING] 未识别的音频类型: {file.content_type}, 文件扩展名: {file_ext}")
        
        filename = await save_uploaded_file(file, VOICE_DIR)
        base_url = get_base_url(request)
        file_url = f"{base_url}/uploads/voices/{filename}"
        
        print(f"[DEBUG] 反馈音频上传成功: {file_url}")
        
        return {
            "success": True,
            "data": {
                "url": file_url,
                "filename": filename,
                "type": "voice"
            },
            "message": "上传成功"
        }
    except Exception as e:
        print(f"[ERROR] 上传反馈音频失败: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "上传失败",
                "error": str(e)
            }
        )
