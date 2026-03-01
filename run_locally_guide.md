# 道友请留步模拟器 - 源码运行指南

拿到源码包后，请按照以下步骤启动游戏。

## 0. 环境准备
确保你的电脑安装了：
- **Node.js** (推荐 v18+): [下载地址](https://nodejs.org/)
- **Python** (推荐 v3.10+): [下载地址](https://www.python.org/)

## 1. 解压源码
将 `DaoYou_Source_Code.zip` 解压到一个文件夹，例如 `D:\DaoYou`。

## 2. 启动后端 (Python)
打开命令行 (CMD 或 PowerShell)，进入 `backend` 目录：

```bash
cd backend

# 1. 安装依赖 (只需一次)
pip install -r requirements.txt

# 2. 配置 API Key
# 复制 .env.example 为 .env，并填入 DeepSeek API Key
# (或者直接问我要 .env 文件)

# 3. 启动服务
python -m uvicorn main:app --host 0.0.0.0 --port 8001
```
看到 `Uvicorn running on http://0.0.0.0:8001` 即成功。

## 3. 启动前端 (H5)
打开一个新的命令行窗口，进入项目根目录：

```bash
# 1. 安装依赖 (可能需要几分钟，只需一次)
npm install

# 2. 启动开发服务器
npm run dev:h5
```
启动后会显示一个地址（通常是 `http://localhost:5173`），浏览器打开即可游玩！

## 4. 常见问题
- **依赖安装慢**: 可以尝试使用淘宝源 `npm install --registry=https://registry.npmmirror.com`
- **后端报错**: 检查 `backend/.env` 文件是否存在且 Key 正确。
