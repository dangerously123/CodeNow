import pymysql

conn = pymysql.connect(
    host='localhost',
    user='root',
    password='root',
    database='community_service'
)

try:
    cursor = conn.cursor()
    
    alter_sql = """
    ALTER TABLE users 
    MODIFY COLUMN role ENUM('resident','staff','staff_maintenance','staff_venue','staff_restaurant','manager','admin','director','reception','kitchen') 
    DEFAULT 'resident'
    """
    
    cursor.execute(alter_sql)
    conn.commit()
    print("✓ Role column updated successfully")
    
finally:
    conn.close()