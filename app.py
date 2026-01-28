from flask import Flask, request, jsonify
from markupsafe import escape
import sys
from minio import Minio
from minio.error import S3Error

# 添加CORS支持
from flask_cors import CORS

from config import *
from DB import FileUpload, init_database

# 确保输出立即显示
sys.stdout.reconfigure(line_buffering=True)
sys.stderr.reconfigure(line_buffering=True)

print("正在启动Flask应用...")

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = MAX_CONTENT_LENGTH

# 初始化CORS，允许所有跨域请求
CORS(app)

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
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file:
        # 获取文件大小
        file.seek(0, 2)
        file_size = file.tell()
        file.seek(0)
        
        # 计算文件哈希值
        import hashlib
        hasher = hashlib.sha256()
        while True:
            data = file.read(65536)
            if not data:
                break
            hasher.update(data)
        file_hash = hasher.hexdigest()
        file.seek(0)
        
        # 检查文件是否已存在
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
            
            minio_client.put_object(
                bucket_name=MINIO_BUCKET_NAME,
                object_name=file.filename,
                data=file,
                length=file_size,
                content_type=file.content_type or 'application/octet-stream'
            )
            
            # 生成可在浏览器中访问的URL，使用配置文件中的对外访问地址
            file_url = f"http://{MINIO_PUBLIC_ENDPOINT}/{MINIO_BUCKET_NAME}/{file.filename}"
            
            # 保存到数据库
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
            
            return jsonify({
                'url': file_url,
                'size': file_size,
                'name': file.filename
            })
        except S3Error as e:
            return jsonify({'error': f'MinIO上传失败: {str(e)}'}), 500
        except Exception as e:
            return jsonify({'error': f'上传失败: {str(e)}'}), 500

@app.route('/files', methods=['GET'])
def list_files():
    """列举上传的文件，支持分页展示和文件名模糊搜索"""
    try:
        page = int(request.args.get('page', 1))
        page_size = int(request.args.get('page_size', 10))
        filename = request.args.get('filename')
        
        # 确保参数有效
        if page < 1:
            page = 1
        if page_size < 1 or page_size > 100:
            page_size = 10
        
        offset = (page - 1) * page_size
        
        # 构建查询
        query = FileUpload.select()
        
        # 添加文件名模糊搜索
        if filename:
            query = query.where(FileUpload.filename.contains(filename))
        
        total = query.count()
        files = query.order_by(FileUpload.created_at.desc()).offset(offset).limit(page_size)
        
        # 构建响应数据
        file_list = []
        for file in files:
            file_list.append({
                'id': file.id,
                'filename': file.filename,
                'url': file.file_url,
                'size': file.file_size,
                'hash': file.file_hash,
                'created_at': file.created_at.strftime('%Y-%m-%d %H:%M:%S') if file.created_at else ''
            })
        
        return jsonify({
            'files': file_list,
            'pagination': {
                'page': page,
                'page_size': page_size,
                'total': total,
                'page_count': len(file_list)
            }
        })
    except Exception as e:
        return jsonify({'error': f'查询失败: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')