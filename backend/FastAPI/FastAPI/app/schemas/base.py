from pydantic import BaseModel
from typing import Optional, Any


class BaseResponse(BaseModel):
    code: int = 200
    message: str = "success"
    data: Optional[Any] = None