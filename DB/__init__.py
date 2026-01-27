from .models import FileUpload, db

# 创建数据库表
def init_database():
    try:
        db.connect()
        FileUpload.create_table(safe=True)
        print("MySQL连接成功，数据库表已创建")
        return True
    except Exception as e:
        print(f"警告：MySQL连接失败，数据库功能可能无法正常使用: {str(e)}")
        return False

# 导出需要的组件
__all__ = ['FileUpload', 'init_database']
