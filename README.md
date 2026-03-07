# ⚔️ 封神 AI RPG — 道友请留步模拟器

> **AI 驱动的开放世界修仙模拟器** — 在封神演义的世界中修炼、突破、改写天命

用大语言模型 (DeepSeek) 实时生成修仙剧情，每一次选择都蝴蝶效应般重塑世界线。支持微信小程序 + H5 网页双端运行。

## ✨ 核心特性

- 🤖 **AI 实时叙事** — DeepSeek 流式生成 450-550 字剧情，打字机效果逐字呈现
- 🎮 **完整修仙体系** — 12 阶境界 (凡人→大罗金仙)，突破自动获得寿元加成
- 🦋 **蝴蝶效应系统** — 救下敖丙？哪吒闹海的剧情将彻底改变
- ⚔️ **法宝与装备** — 番天印、定海珠等经典法宝，装上即有战力加成
- 🧬 **天赋抽卡** — SSR/SR/R 三档天赋，影响 AI 叙事走向
- 💾 **自动存档 + 回溯** — 一键回到上一步，时光倒流

## 🏗️ 技术栈

| 层 | 技术 |
|---|---|
| 后端 | Python 3.14 · FastAPI · WebSocket · Pydantic |
| AI | DeepSeek Chat API (流式 SSE) · Tenacity 重试 |
| 前端 | Vue 3 · Uni-app · Vite |
| 跨端 | 微信小程序 · H5 网页 |
| 部署 | Docker · Caddy (auto-HTTPS) |

## 📂 项目结构

```
fengshen-uni/
├── backend/                    # Python 后端
│   ├── app/
│   │   ├── core/               # 配置、日志、安全
│   │   ├── models/             # Pydantic 数据模型
│   │   ├── services/           # 核心业务逻辑
│   │   │   ├── ai_service.py   # DeepSeek API 调用
│   │   │   ├── chat_handler.py # 消息分发器
│   │   │   ├── game_logic.py   # 游戏规则引擎 (E1-E9 边界防御)
│   │   │   └── connection.py   # WebSocket 连接管理
│   │   ├── repositories/       # 存储抽象层 (Memory / Redis)
│   │   ├── data/               # 游戏 JSON 数据 (境界/天赋/法宝/任务)
│   │   └── utils/              # AI 回复解析器
│   ├── tests/                  # 109 个单元测试
│   └── main.py                 # FastAPI 入口
├── src/                        # Vue 3 前端
│   ├── components/             # UI 组件
│   │   ├── GameChat.vue        # 主聊天界面
│   │   ├── StatusPanel.vue     # 角色面板
│   │   ├── StartScreen.vue     # 开始画面
│   │   └── TalentSelection.vue # 天赋选择
│   ├── composables/            # 状态管理 (四层解耦)
│   │   ├── useGameState.js     # 聚合门面
│   │   ├── useGameSocket.js    # WebSocket 单例
│   │   └── useStateProcessor.js# AI 回复状态处理
│   └── pages/index/index.vue   # 主页面
├── deploy/                     # Docker + Caddy 部署配置
└── build_release.py            # 打包发布脚本
```

## 🚀 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/你的用户名/fengshen-uni.git
cd fengshen-uni
```

### 2. 配置 API Key

```bash
cd backend
cp .env.example .env
# 编辑 .env，填入你的 DeepSeek API Key
```

### 3. 启动后端

```bash
pip install -r requirements.txt
python main.py
# 服务运行在 http://127.0.0.1:8000
```

### 4. 启动前端 (开发模式)

```bash
cd ..  # 回到项目根目录
npm install
npm run dev:h5
# 打开 http://localhost:5173
```

### 5. 构建生产版本

```bash
npm run build:h5          # H5 网页版
npm run build:mp-weixin   # 微信小程序版
```

## 🧪 运行测试

```bash
cd backend
pip install pytest pytest-asyncio tenacity
pytest tests --tb=short -q
# 预期: 108 passed, 1 failed (集成测试需启动服务器)
```

## 🏛️ 架构亮点

### AI 状态同步协议

AI 先输出纯文本剧情，再用 `<data>...</data>` XML 封装 JSON 状态数据。前端实时渲染剧情文字，同时解析状态变更（境界突破、属性变化、物品获取）。

### 边界防御矩阵 [E1-E9]

9 道防线保护游戏状态不被 AI 幻觉破坏：

- 属性变化 clamp ±10，下限 0
- 境界降级拒绝
- 时间流逝上限 120 月
- NPC 好感度 clamp ±20
- JSON 字段白名单过滤

### 启发式兜底

当 AI 不输出结构化数据时，正则引擎从叙事文本中提取时间和境界信息，保证游戏永不卡死。

## 🛣️ 路线图

- [ ] Redis 持久化存储
- [ ] 用户账号体系 (微信 OpenID)
- [ ] WebSocket JWT 鉴权
- [ ] 天赋被动效果实际生效
- [ ] System Prompt Token 优化

## 📄 License

MIT License

---

> 🎯 *"道友请留步！此去封神台，你可想好了？"*
