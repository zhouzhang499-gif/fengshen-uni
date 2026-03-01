#!/bin/bash

# 封神 AI RPG - 一键部署脚本 (Ubuntu)

# 1. 安装 Docker (如果未安装)
if ! command -v docker &> /dev/null; then
    echo "正在安装 Docker..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
fi

# 2. 检查 .env 文件
if [ ! -f .env ]; then
    echo "❌ 错误: 未找到 .env 文件！"
    echo "请先在当前目录创建 .env 文件，并填入:"
    echo "DEEPSEEK_API_KEY=你的密钥"
    echo "DOMAIN_NAME=你的域名 (或 IP.nip.io)"
    exit 1
fi

# 3. 启动服务
echo "🚀正在启动服务..."
# 确保 backend 目录存在代码
# 这里假设脚本在项目根目录下运行，或者是通过 git clone 下来的
# 调整 context 路径
docker compose -f deploy/docker-compose.yml up -d --build

echo "✅ 部署完成！"
echo "后端运行在: https://$(grep DOMAIN_NAME .env | cut -d '=' -f2)"
