import asyncio
import json
from sqlalchemy import text
from app.db.database import get_db, init_db

async def check_roles():
    await init_db()
    async for db in get_db():
        result = await db.execute(text("SELECT name, code, permissions FROM roles"))
        roles = result.all()
        print('角色权限配置:')
        for name, code, permissions in roles:
            print(f'\n角色: {name} ({code})')
            print('权限列表:')
            perms = json.loads(permissions) if isinstance(permissions, str) else permissions
            for perm in perms:
                print(f'  - {perm}')

asyncio.run(check_roles())
