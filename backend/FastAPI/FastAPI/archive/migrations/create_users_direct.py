import pymysql
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='root',
    database='community_service'
)

try:
    cursor = conn.cursor()
    
    users = [
        {
            'username': 'reception',
            'nickname': '总台',
            'role': 'reception',
            'password': 'Reception123!',
            'phone': '13900139001',
            'email': 'reception@example.com',
            'is_active': 1
        },
        {
            'username': 'kitchen',
            'nickname': '后厨',
            'role': 'kitchen',
            'password': 'Kitchen123!',
            'phone': '13900139002',
            'email': 'kitchen@example.com',
            'is_active': 1
        }
    ]
    
    for user in users:
        cursor.execute("SELECT id FROM users WHERE username = %s", (user['username'],))
        if cursor.fetchone():
            print(f"✓ 用户 '{user['username']}' 已存在，跳过")
            continue
        
        hashed_password = pwd_context.hash(user['password'])
        
        insert_sql = """
        INSERT INTO users (username, password_hash, nickname, role, phone, email, is_active)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """
        
        cursor.execute(insert_sql, (
            user['username'],
            hashed_password,
            user['nickname'],
            user['role'],
            user['phone'],
            user['email'],
            user['is_active']
        ))
        
        print(f"✓ 创建用户 '{user['username']}' 成功")
    
    conn.commit()
    print("\n所有用户创建完成！")
    
finally:
    conn.close()

print("\n" + "="*60)
print("创建的账号信息：")
print("="*60)
print("管理员:")
print("  用户名: admin")
print("  密码: Admin123!")
print("  角色: 管理员")
print()
print("总台:")
print("  用户名: reception")
print("  密码: Reception123!")
print("  角色: 总台")
print()
print("后厨:")
print("  用户名: kitchen")
print("  密码: Kitchen123!")
print("  角色: 后厨")
print("="*60)