# 使用轻量级 Python 3.10 镜像
FROM python:3.10-slim

# 设置工作目录
WORKDIR /app

# 设置环境变量 (防止生成 .pyc，让日志实时输出)
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 安装系统依赖 (如有必要)
# RUN apt-get update && apt-get install -y gcc

# 复制并安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用代码
COPY . .

# 暴露端口
EXPOSE 8001

# 启动命令 (使用 Gunicorn 配合 UvicornWorker 以支持多进程并发)
# -w 4 表示启动 4 个工作进程 (可根据实际服务器 CPU 核心数调整)
CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8001", "--timeout", "120"]
