#!/usr/bin/env python3
import os
import requests
import glob

# 配置
UPLOAD_DIR = "Q/study"  # 视频文件目录
UPLOAD_URL = "http://192.168.5.110:5000/upload"  # 上传接口URL
VIDEO_EXTENSIONS = [".mp4", ".ts"]  # 视频文件扩展名

# 确保目录存在
if not os.path.exists(UPLOAD_DIR):
    print(f"目录不存在: {UPLOAD_DIR}")
    exit(1)

# 获取所有视频文件
video_files = []
for ext in VIDEO_EXTENSIONS:
    video_files.extend(glob.glob(os.path.join(UPLOAD_DIR, f"*{ext}")))

print(f"找到 {len(video_files)} 个视频文件")

# 逐个上传文件
for video_file in video_files:
    try:
        print(f"正在上传: {video_file}")
        
        # 准备文件
        with open(video_file, 'rb') as f:
            files = {'file': (os.path.basename(video_file), f)}
            
            # 发送上传请求
            response = requests.post(UPLOAD_URL, files=files, timeout=300)
            
            # 检查响应
            if response.status_code == 200:
                result = response.json()
                print(f"上传成功: {result.get('url')}")
                
                # 删除已上传的文件
                os.remove(video_file)
                print(f"已删除: {video_file}")
            else:
                print(f"上传失败: {response.status_code} - {response.text}")
                
    except Exception as e:
        print(f"处理文件时出错 {video_file}: {str(e)}")

print("上传任务完成")
