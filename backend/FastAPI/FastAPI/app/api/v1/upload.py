from fastapi import APIRouter, UploadFile, File, HTTPException, status
import os
from datetime import datetime
import shutil
from app.core.config import settings

router = APIRouter()

# 确保上传目录存在
UPLOAD_DIR = settings.UPLOAD_DIR
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)


@router.post("/image", response_model=dict)
async def upload_image(
    file: UploadFile = File(...)
):
    """
    上传图片
    """
    try:
        # 检查文件类型
        if not file.content_type.startswith("image/"):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail={
                    "code": 400,
                    "message": "只支持图片文件"
                }
            )
        
        # 生成唯一文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_extension = os.path.splitext(file.filename)[1]
        filename = f"{timestamp}{file_extension}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        # 保存文件
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        # 构建文件URL（去除路径中的./）
        clean_upload_dir = UPLOAD_DIR.lstrip('./')
        file_url = f"http://localhost:8000/{clean_upload_dir}/{filename}"
        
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
