# 多平台内容发布工具

## 项目概述

**多平台内容发布工具** 是一个为内容创作者设计的一站式发布平台，支持在知乎、B站专栏、微信公众号、小红书等主流平台一键发布内容，同时提供AI内容润色和模拟预览功能。

### 主要功能

- **统一Markdown编辑器**：实时预览、自动保存
- **多平台一键发布**：支持知乎、B站、微信公众号、小红书
- **AI内容润色**：基于DeepSeek API，根据各平台风格优化
- **模拟预览**：发布前查看平台渲染效果
- **图片管理**：拖拽上传，自动插入编辑器
- **发布历史**：查看发布记录和状态

## 技术栈

### 前端


| 技术                 | 版本    | 用途           |
| -------------------- | ------- | -------------- |
| React                | 19.2.6  | UI框架         |
| TypeScript           | 6.0.2   | 类型安全       |
| Vite                 | 8.0.12  | 构建工具       |
| Tailwind CSS         | 4.3.0   | 样式框架       |
| Zustand              | 5.0.14  | 状态管理       |
| @uiw/react-md-editor | 4.1.1   | Markdown编辑器 |
| Framer Motion        | 12.40.0 | 动画效果       |
| Lucide React         | 1.17.0  | 图标库         |

### 后端


| 技术           | 版本     | 用途         |
| -------------- | -------- | ------------ |
| FastAPI        | 0.115.12 | Web框架      |
| Uvicorn        | 0.34.3   | ASGI服务器   |
| SQLAlchemy     | 2.0.41   | ORM          |
| Aiosqlite      | 0.21.0   | 异步SQLite   |
| Markdown-it-py | 3.0.0    | Markdown解析 |
| HTTPCX         | 0.28.1   | HTTP客户端   |
| CSS Inline     | 0.14.1   | CSS内联化    |
| Patchright     | >=1.60.0 | 浏览器自动化 |

### 数据库

- SQLite 3（本地文件存储）

## 环境要求

- Python 3.11+
- Node.js 18+
- npm 或 yarn
- Git

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository-url>
cd 合作项目
```

### 2. 后端配置

```bash
cd bakend

# 创建虚拟环境
python -m venv venv

# 激活虚拟环境（Windows）
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
# 复制 .env.example 为 .env（如需要）
# 编辑配置数据库路径、DeepSeek API Key等
```

### 3. 前端配置

```bash
cd frontend

# 安装依赖
npm install
```

## 本地运行

### 启动后端

```bash
cd bakend
venv\Scripts\activate  # Windows
uvicorn app.main:app --reload
```

### 启动前端

```bash
cd frontend
npm run dev
```

## 使用指南

### 1. 创建文章

1. 点击「新建文章」
2. 在编辑器中输入标题、标签、摘要
3. 使用Markdown格式编写内容
4. 支持拖拽或点击上传图片
5. 编辑器支持自动保存（2秒防抖）

### 2. AI内容润色

1. 点击「AI润色」按钮
2. 选择目标平台（知乎/B站/微信/小红书）
3. 点击「润色」，AI将根据平台风格优化内容
4. 可切换查看不同平台版本

### 3. 平台认证

1. 点击右上角「设置」或「登录平台」
2. 选择要认证的平台
3. 按提示导入Cookie或扫码登录
4. 支持保存多个平台的认证信息

### 4. 一键发布

1. 选择要发布的文章
2. 点击「发布」
3. 选择目标平台（可多选）
4. 选择发布模式（草稿/正式）
5. 点击「确认发布」

### 5. 模拟预览

1. 在编辑器或发布面板点击「预览」
2. 选择平台预览模式
3. 查看内容在平台上的渲染效果

## API接口文档

后端提供完整的RESTful API，主要包括：


| 模块     | 路径前缀            | 说明                 |
| -------- | ------------------- | -------------------- |
| 文章管理 | `/api/articles`     | CRUD操作             |
| 图片管理 | `/api/images`       | 图片上传/访问        |
| 平台认证 | `/api/auth`         | Cookie管理、登录状态 |
| 发布任务 | `/api/publish`      | 一键发布、历史记录   |
| AI润色   | `/api/ai`           | 内容风格优化         |
| 模拟预览 | `/api/mock-preview` | 平台预览生成         |

## 项目结构

```
cross-platform-publish-tool-main/
├── README.md                      # 本文件
├── bakend/                        # 后端服务（注意：目录名为 bakend）
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                # FastAPI入口
│   │   ├── config.py              # 配置管理
│   │   ├── database.py            # 数据库连接
│   │   ├── models.py              # SQLAlchemy数据模型
│   │   ├── schemas.py             # Pydantic数据验证
│   │   ├── api/                   # API路由
│   │   │   ├── __init__.py
│   │   │   ├── articles.py        # 文章接口
│   │   │   ├── auth.py            # 认证接口
│   │   │   ├── images.py          # 图片接口
│   │   │   ├── publish.py         # 发布接口
│   │   │   ├── ai.py              # AI接口
│   │   │   └── mock_preview.py    # 预览接口
│   │   ├── adapters/              # 平台适配器
│   │   │   ├── base.py            # 适配器基类
│   │   │   ├── registry.py        # 适配器注册表
│   │   │   ├── zhihu.py           # 知乎
│   │   │   ├── bilibili.py        # B站
│   │   │   ├── weixin.py          # 微信公众号
│   │   │   └── xiaohongshu.py     # 小红书
│   │   ├── services/              # 业务服务
│   │   │   ├── __init__.py
│   │   │   ├── content.py         # 内容处理
│   │   │   ├── image_host.py      # 图片服务
│   │   │   ├── browser.py         # 浏览器管理
│   │   │   ├── cookie.py          # Cookie管理
│   │   │   ├── login_service.py   # 登录服务
│   │   │   ├── retry.py           # 重试机制
│   │   │   └── ai_service.py      # AI服务
│   │   └── templates/             # HTML模板
│   │       └── xiaohongshu.html
│   └── requirements.txt           # Python依赖
├── data/                          # 数据目录（自动生成）
│   ├── cookies/                   # Cookie存储
│   ├── images/                    # 图片存储
│   ├── mock_output/               # 模拟预览输出
│   └── multi_publish.db           # SQLite数据库
├── frontend/                      # 前端服务
│   ├── public/
│   │   ├── favicon.svg
│   │   └── icons.svg
│   ├── src/
│   │   ├── api/
│   │   │   ├── articles.ts
│   │   │   ├── auth.ts
│   │   │   ├── client.ts
│   │   │   ├── images.ts
│   │   │   └── publish.ts
│   │   ├── assets/
│   │   ├── components/
│   │   │   ├── ArticleList.tsx
│   │   │   ├── AuthModal.tsx
│   │   │   ├── EditorPanel.tsx
│   │   │   ├── HistoryPanel.tsx
│   │   │   ├── PublishPanel.tsx
│   │   │   └── TopBar.tsx
│   │   ├── stores/
│   │   │   ├── aiStore.ts
│   │   │   ├── articleStore.ts
│   │   │   ├── authStore.ts
│   │   │   └── publishStore.ts
│   │   ├── types/
│   │   │   └── index.ts
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   ├── README.md
│   ├── eslint.config.js
│   ├── index.html
│   ├── package-lock.json
│   ├── package.json
│   ├── tsconfig.app.json
│   ├── tsconfig.json
│   ├── tsconfig.node.json
│   └── vite.config.ts
```

## 项目结构配置说明

### 后端配置


| 配置文件         | 位置                     | 说明                              |
| ---------------- | ------------------------ | --------------------------------- |
| config.py        | bakend/app/config.py    | 应用配置（数据库路径、API密钥等） |
| database.py      | bakend/app/database.py  | 数据库连接与会话管理              |
| requirements.txt | bakend/requirements.txt | Python依赖列表                    |

**配置项说明：**

- 数据库：默认使用SQLite，文件位置 `data/multi_publish.db`
- 图片存储：默认位置 `data/images/`
- Cookie存储：默认位置 `data/cookies/`
- DeepSeek API Key：需在环境变量或配置文件中设置

### 前端配置


| 配置文件       | 位置                       | 说明           |
| -------------- | -------------------------- | -------------- |
| vite.config.ts | frontend/vite.config.ts    | Vite构建配置   |
| tsconfig.json  | frontend/tsconfig.json     | TypeScript配置 |
| package.json   | frontend/package.json      | 依赖与脚本配置 |
| client.ts      | frontend/src/api/client.ts | API基础URL配置 |

**配置项说明：**

- API基础URL：默认 `http://localhost:8000`，可根据需要修改
- 端口：前端默认 `5173`，后端默认 `8000`

## 注意事项

### 开发注意事项

1. **端口冲突**：如果端口被占用，可修改配置文件中的端口号
2. **数据库初始化**：首次运行会自动创建数据库表结构
3. **虚拟环境**：建议使用Python虚拟环境，避免依赖冲突
4. **Cookie安全**：平台Cookie仅保存在本地，请勿提交到代码仓库
5. **图片存储**：上传的图片存储在 `backend/data/images/` 目录

### 发布注意事项

1. **平台协议**：发布前请仔细阅读各平台的用户协议
2. **频率限制**：避免短时间内大量发布，防止触发平台限制
3. **内容合规**：确保发布内容符合各平台的内容规范
4. **账号安全**：妥善保管各平台账号信息，定期更换Cookie

### 常见问题


| 问题            | 可能原因            | 解决方法                             |
| --------------- | ------------------- | ------------------------------------ |
| 后端无法启动    | 端口被占用          | 修改`uvicorn` 启动端口或关闭占用程序 |
| 前端API连接失败 | 后端未启动或URL错误 | 检查后端服务状态和API地址配置        |
| 平台发布失败    | Cookie过期或无效    | 重新导入或更新平台Cookie             |
| AI润色无响应    | API Key未配置       | 检查DeepSeek API Key是否正确设置     |
| 图片无法上传    | 目录权限问题        | 确保`data/images/` 有写权限          |

## 团队分工

### 叶佳洁

**负责模块**：

- 项目初始化与基础框架搭建
- 文章管理CRUD功能
- Markdown编辑器组件
- 图片上传与管理
- 模拟预览功能

**完成功能**：

- 后端FastAPI项目初始化
- 前端React+Vite脚手架搭建
- 文章列表、创建、编辑、删除
- 实时Markdown编辑器
- 图片上传与文件服务
- 平台预览API与UI

### 蔡之阳

**负责模块**：

- 平台适配器基础架构
- 各平台发布适配器
- 平台认证管理
- 多平台一键发布
- AI内容润色

**完成功能**：

- 适配器抽象基类与注册机制
- 知乎API适配器
- B站API适配器
- 微信公众号API适配器
- 小红书Playwright自动化适配器
- Cookie管理与浏览器会话
- 多平台发布调度
- DeepSeek API集成

## 代码声明

本项目的所有代码均为本次比赛独立开发，未复用任何已有项目代码。所采用的所有第三方库和框架均已在 requirements.txt 中列出。

## 免责声明

本项目是一个非商业性质的技术演示，仅供学术研究和比赛展示使用。

项目中的一些技术实现，包括逆向工程、非官方接口调用和网络爬虫，在技术上受到相应平台的用户协议和社区规则的限制与禁止。

本项目中的所有操作仅限于小规模技术验证，不会用于实际生产、商业活动、大规模数据采集或任何违反平台规定的公开在线部署。

不会收集任何用户个人隐私数据或受版权保护的内容，本项目也不会在任何可能对平台造成损害的真实场景中应用。
