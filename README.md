# AD Caregiver (阿尔茨海默病护理助手)

一个基于 FastAPI 后端和 Vue 3/uni-app 前端的数字人聊天应用，专为阿尔茨海默病患者护理设计。

A digital human chat application designed for Alzheimer's Disease patient care, built with FastAPI backend and Vue 3/uni-app frontend.

## 项目结构 (Project Structure)

```
AD_caregiver/
├── app/                    # FastAPI 后端应用 (旧版本)
├── app_latest/            # FastAPI 后端应用 (最新版本)
├── digital-human-master/  # Vue 3 + uni-app 前端应用
└── app_past/              # 历史版本
```

## 功能特性 (Features)

### 1. 数字人管理 (Digital Human Management)
- 添加、编辑、删除数字人
- 数字人列表查看
- 切换对话数字人

### 2. 语音交互 (Voice Interaction)
- 实时语音录制
- 语音波形动画显示
- 自动播放数字人回复
- 录音时长显示

### 3. 训练功能 (Training Features)
- 上传训练音频
- 训练状态实时显示
- 训练进度追踪
- 训练完成通知

### 4. 用户管理 (User Management)
- 用户登录/注册
- 个人信息管理
- 退出登录功能

## 技术栈 (Tech Stack)

### 后端 (Backend)
- **FastAPI** - Modern Python web framework
- **MySQL** - Database
- **PyMySQL** - MySQL connector
- **Uvicorn** - ASGI server

### 前端 (Frontend)
- **Vue 3** - Progressive JavaScript framework
- **uni-app** - Cross-platform framework
- **Vite** - Build tool
- **Pinia** - State management
- **Element Plus** - UI components

## 快速开始 (Quick Start)

### 环境要求 (Prerequisites)

- **Python** >= 3.8
- **Node.js** >= 14.0.0
- **MySQL** >= 5.7
- **npm** >= 6.0.0

### 后端安装 (Backend Setup)

```bash
# 进入后端目录
cd app_latest

# 安装 Python 依赖
pip install -r requirements.txt

# 配置环境变量 (复制 .env.example 到 .env 并修改配置)
cp .env.example .env

# 启动后端服务
python main.py
```

### 前端安装 (Frontend Setup)

```bash
# 进入前端目录
cd digital-human-master

# 安装依赖
npm install

# 启动开发服务器
npm run dev:h5

# 或者使用 HBuilderX 打开项目
```

## 开发指南 (Development Guide)

### 后端开发 (Backend Development)

后端使用 FastAPI 框架，主要目录结构：
- `api/` - API 路由定义
- `core/` - 核心配置
- `db/` - 数据库管理
- `models/` - 数据模型
- `services/` - 业务逻辑
- `utils/` - 工具函数

### 前端开发 (Frontend Development)

前端使用 Vue 3 + uni-app，采用组合式 API 风格。详见 [digital-human-master/README.md](digital-human-master/README.md)

## 开发工具配置 (Development Tools)

### VS Code 推荐扩展 (Recommended Extensions)

- **Python** - Python 语言支持
- **Pylance** - Python 类型检查
- **Vue - Official** (原 Volar) - Vue 3 支持
- **ESLint** - JavaScript 代码检查
- **GitHub Copilot** - AI 代码助手
- **GitHub Copilot Chat** - AI 聊天助手

### 遇到问题？(Troubleshooting)

如果您在使用 VS Code 或 GitHub Copilot 时遇到问题，请参阅 [TROUBLESHOOTING.md](TROUBLESHOOTING.md)。

**常见问题快速链接:**
- [GitHub Copilot Chat 加载超时](TROUBLESHOOTING.md#github-copilot-chat-问题)
- [切换 Copilot 账号后仍显示旧账号](TROUBLESHOOTING.md#github-copilot-账号切换问题)
- [数据库连接失败](TROUBLESHOOTING.md#数据库连接失败)
- [npm 安装缓慢](TROUBLESHOOTING.md#npm-安装缓慢)

If you encounter issues with VS Code or GitHub Copilot, please refer to [TROUBLESHOOTING.md](TROUBLESHOOTING.md).

**Quick links to common issues:**
- [GitHub Copilot Chat timeout](TROUBLESHOOTING.md#github-copilot-chat-问题)
- [Copilot account not switching](TROUBLESHOOTING.md#github-copilot-账号切换问题)
- [Database connection failed](TROUBLESHOOTING.md#数据库连接失败)
- [npm install slow](TROUBLESHOOTING.md#npm-安装缓慢)

## API 文档 (API Documentation)

启动后端服务后，访问：
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 贡献指南 (Contributing)

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

## 许可证 (License)

MIT License

## 联系方式 (Contact)

项目地址: [https://github.com/bbd66/AD_caregiver](https://github.com/bbd66/AD_caregiver)
