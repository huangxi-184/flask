from flask import Flask, request, jsonify
from markupsafe import escape
import sys
from minio import Minio
from minio.error import S3Error

# 导入配置
from config import *

# 导入数据库模型
from DB import FileUpload, init_database

# 确保输出立即显示
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

print("正在启动Flask应用...")

app = Flask(__name__)

# 配置Flask
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 初始化MinIO客户端
minio_client = Minio(
    MINIO_ENDPOINT,
    access_key=MINIO_ACCESS_KEY,
    secret_key=MINIO_SECRET_KEY,
    secure=MINIO_SECURE
)

# 初始化数据库
init_database()

print("Flask应用初始化完成，MinIO客户端已配置")

@app.route("/")
def hello_world():
    style = """
        color:red;
        display:flex;
        justify-content:center;
        align-items:center;
        height:100vh;
        font-size:30px;
    """
    return f'<p style="{style}">Hello, Flask!</p>'

@app.route('/upload', methods=['POST'])
def upload_file():
    # 检查是否有文件部分
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    # 检查是否选择了文件
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file:
        # 获取文件大小
        file.seek(0, 2)  # os.SEEK_END
        file_size = file.tell()
        file.seek(0)
        
        # 计算文件哈希值（使用SHA-256）
        import hashlib
        hasher = hashlib.sha256()
        while True:
            data = file.read(65536)  # 64KB chunks
            if not data:
                break
            hasher.update(data)
        file_hash = hasher.hexdigest()
        file.seek(0)  # 重置文件指针
        
        # 检查数据库中是否存在相同哈希值的文件
        try:
            existing_file = FileUpload.select().where(FileUpload.file_hash == file_hash).first()
            if existing_file:
                print(f"文件已存在，哈希值: {file_hash}")
                return jsonify({
                    'url': existing_file.file_url,
                    'size': existing_file.file_size,
                    'name': existing_file.filename,
                    'message': '文件已存在，无需重复上传'
                })
        except Exception as db_error:
            print(f"警告：数据库查询失败，继续上传文件: {str(db_error)}")
        
        # 上传到MinIO
        try:
            # 检查并创建存储桶
            if not minio_client.bucket_exists(MINIO_BUCKET_NAME):
                minio_client.make_bucket(MINIO_BUCKET_NAME)
                print(f"成功创建存储桶: {MINIO_BUCKET_NAME}")

                # 设置存储桶访问策略为公开读取
                policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Principal": {"AWS": ["*"]},
                            "Action": ["s3:GetObject"],
                            "Resource": [f"arn:aws:s3:::{MINIO_BUCKET_NAME}/*"]
                        }
                    ]
                }
                import json
                minio_client.set_bucket_policy(MINIO_BUCKET_NAME, json.dumps(policy))
                print(f"成功设置存储桶 {MINIO_BUCKET_NAME} 的访问策略为公开读取")
            
            # 上传文件
            minio_client.put_object(
                bucket_name=MINIO_BUCKET_NAME,
                object_name=file.filename,
                data=file,
                length=file_size,
                content_type=file.content_type or 'application/octet-stream'
            )
            
            # 构建文件URL (MinIO默认会提供访问URL，这里使用MinIO服务地址构建)
            file_url = f"http://{MINIO_ENDPOINT}/{MINIO_BUCKET_NAME}/{file.filename}"
            
            # 保存到MySQL数据库
            try:
                FileUpload.create(
                    filename=file.filename,
                    file_url=file_url,
                    file_size=file_size,
                    file_hash=file_hash
                )
                print(f"文件信息已保存到数据库: {file.filename}, 哈希值: {file_hash}")
            except Exception as db_error:
                print(f"警告：数据库保存失败，但文件已上传到MinIO: {str(db_error)}")
            
            # 返回文件信息
            return jsonify({
                'url': file_url,
                'size': file_size,
                'name': file.filename
            })
        except S3Error as e:
            return jsonify({'error': f'MinIO上传失败: {str(e)}'}), 500
        except Exception as e:
            return jsonify({'error': f'上传失败: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)


