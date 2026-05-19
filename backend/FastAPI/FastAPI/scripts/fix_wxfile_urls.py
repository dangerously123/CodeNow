"""
数据迁移脚本：修复数据库中存储的微信临时文件路径(wxfile://)

问题描述：
微信小程序上传音频文件时，错误地将本地临时路径(wxfile://tmp_xxx)保存到数据库，
导致浏览器无法访问这些音频文件。

修复方案：
1. 删除 feedback_media 和 problem_feedback_media 表中所有以 wxfile:// 开头的记录
2. 记录删除的记录数
"""

import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy import delete, select
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.feedback import FeedbackMedia
from app.models.problem_feedback import ProblemFeedbackMedia
from app.core.config import settings

async def fix_wxfile_urls():
    """修复数据库中的wxfile://路径"""
    engine = create_async_engine(settings.DATABASE_URL, echo=True)
    
    async with engine.begin() as conn:
        session = AsyncSession(conn)
        
        # 修复 feedback_media 表
        print("\n=== 正在修复 feedback_media 表 ===")
        
        # 查询需要删除的记录
        query = select(FeedbackMedia).where(FeedbackMedia.file_url.like('wxfile://%'))
        result = await session.execute(query)
        records = result.scalars().all()
        
        print(f"找到 {len(records)} 条需要删除的记录")
        for record in records:
            print(f"  - ID: {record.id}, feedback_id: {record.feedback_id}, media_type: {record.media_type}")
        
        if records:
            # 删除这些记录
            delete_stmt = delete(FeedbackMedia).\
                where(FeedbackMedia.file_url.like('wxfile://%'))
            
            result = await session.execute(delete_stmt)
            await session.commit()
            print(f"已删除 {result.rowcount} 条记录")
        
        # 修复 problem_feedback_media 表
        print("\n=== 正在修复 problem_feedback_media 表 ===")
        
        query = select(ProblemFeedbackMedia).where(ProblemFeedbackMedia.file_url.like('wxfile://%'))
        result = await session.execute(query)
        records = result.scalars().all()
        
        print(f"找到 {len(records)} 条需要删除的记录")
        for record in records:
            print(f"  - ID: {record.id}, feedback_id: {record.feedback_id}, media_type: {record.media_type}")
        
        if records:
            delete_stmt = delete(ProblemFeedbackMedia).\
                where(ProblemFeedbackMedia.file_url.like('wxfile://%'))
            
            result = await session.execute(delete_stmt)
            await session.commit()
            print(f"已删除 {result.rowcount} 条记录")
    
    await engine.dispose()
    print("\n=== 修复完成 ===")

if __name__ == "__main__":
    asyncio.run(fix_wxfile_urls())