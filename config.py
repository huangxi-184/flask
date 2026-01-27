# Flask配置
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 限制上传文件大小为500MB

# MinIO配置
MINIO_ENDPOINT = 'localhost:9000'  # MinIO服务地址
MINIO_ACCESS_KEY = 'admin'         # MinIO访问密钥（最新版本使用admin）
MINIO_SECRET_KEY = 'admin123456'   # MinIO密钥（最新版本使用admin123456）
MINIO_BUCKET_NAME = 'common-uploads' # 存储桶名称
MINIO_SECURE = False               # 是否使用HTTPS

# MySQL配置
MYSQL_HOST = 'localhost'           # MySQL主机地址
MYSQL_PORT = 3306                  # MySQL端口
MYSQL_USER = 'root'                # MySQL用户名
MYSQL_PASSWORD = '1842196429'            # MySQL密码
MYSQL_DATABASE = 'flask'   # MySQL数据库名称