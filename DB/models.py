from peewee import *

# 导入配置
from config import *

# 连接MySQL数据库
db = MySQLDatabase(
    MYSQL_DATABASE,
    host=MYSQL_HOST,
    port=MYSQL_PORT,
    user=MYSQL_USER,
    passwd=MYSQL_PASSWORD
)

# 定义文件上传记录模型
class FileUpload(Model):
    id = AutoField(primary_key=True)
    filename = CharField(max_length=255)
    file_url = CharField(max_length=500)
    file_size = IntegerField()
    file_hash = CharField(max_length=64, unique=True, index=True)  # 文件哈希值，用于去重
    created_at = DateTimeField(constraints=[SQL('DEFAULT CURRENT_TIMESTAMP')])
    
    class Meta:
        database = db
        table_name = 'file_uploads'
