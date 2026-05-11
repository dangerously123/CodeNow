import httpx
from typing import Optional, Dict, Any
from app.core.config import settings


class WechatService:
    """微信服务"""
    
    BASE_URL = "https://api.weixin.qq.com"
    
    @staticmethod
    async def code2session(code: str) -> Dict[str, Any]:
        """
        微信登录凭证校验
        通过 wx.login 接口获得临时登录凭证 code 后传到开发者服务器调用此接口完成登录流程
        """
        url = f"{WechatService.BASE_URL}/sns/jscode2session"
        params = {
            "appid": settings.WECHAT_APPID,
            "secret": settings.WECHAT_SECRET,
            "js_code": code,
            "grant_type": "authorization_code"
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            result = response.json()
            
        if "errcode" in result:
            raise Exception(f"微信登录失败: {result.get('errmsg', '未知错误')}")
            
        return result
    
    @staticmethod
    async def get_access_token() -> str:
        """获取小程序全局后台接口调用凭据"""
        url = f"{WechatService.BASE_URL}/cgi-bin/token"
        params = {
            "grant_type": "client_credential",
            "appid": settings.WECHAT_APPID,
            "secret": settings.WECHAT_SECRET
        }
        
        async with httpx.AsyncClient() as client:
            response = await client.get(url, params=params)
            result = response.json()
            
        if "errcode" in result:
            raise Exception(f"获取access_token失败: {result.get('errmsg', '未知错误')}")
            
        return result.get("access_token")
    
    @staticmethod
    async def send_subscribe_message(
        openid: str,
        template_id: str,
        data: Dict[str, Any],
        page: Optional[str] = None
    ) -> bool:
        """
        发送订阅消息
        """
        try:
            access_token = await WechatService.get_access_token()
            url = f"{WechatService.BASE_URL}/cgi-bin/message/subscribe/send?access_token={access_token}"
            
            payload = {
                "touser": openid,
                "template_id": template_id,
                "data": data
            }
            if page:
                payload["page"] = page
                
            async with httpx.AsyncClient() as client:
                response = await client.post(url, json=payload)
                result = response.json()
                
            return result.get("errcode") == 0
        except Exception:
            return False


wechat_service = WechatService()
