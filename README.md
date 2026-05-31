# 多平台内容发布工具

> **Demo 视频**：[cross-platform-publish-tool DEMO - 哔哩哔哩](https://b23.tv/VhZsXw2)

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
git clone https://github.com/YVETTE-6/cross-platform-publish-tool.git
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

# 安装无头浏览器（小红书等平台的浏览器自动化发布依赖此步骤）
patchright install chromium

# 配置环境变量
# 复制 .env.example 为 .env（如需要）
# 编辑配置数据库路径、DeepSeek API Key等
```

> **说明**：`patchright` 是 Playwright 的反检测分支，用于驱动 Chromium 浏览器完成平台扫码登录、内容发布等自动化操作。安装后会自动下载对应平台的 Chromium 二进制文件至本地缓存目录。
>
> **浏览器路径配置**：系统按以下优先级查找 Chromium 可执行文件：
> 1. 环境变量 `CHROME_PATH`（推荐，可指向任意 Chrome/Chromium 可执行文件）
> 2. 默认缓存目录 `%USERPROFILE%\AppData\Local\ms-playwright\chrome-win64\chrome.exe`
>
> 如需自定义路径，在启动后端前设置环境变量即可：
> ```bash
> # Windows PowerShell
> $env:CHROME_PATH = "C:\Program Files\Google\Chrome\Application\chrome.exe"
> # Linux/Mac
> export CHROME_PATH=/usr/bin/chromium-browser
> ```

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

## 多平台发布扩展方案

### 当前支持平台

| 平台       | 认证方式   | 发布方式     | 特点                       |
| ---------- | ---------- | ------------ | -------------------------- |
| 知乎       | Cookie导入 | API          | 专业深度内容，支持Markdown |
| B站专栏    | Cookie导入 | API          | 轻松活泼风格，标题限80字   |
| 微信公众号 | Cookie导入 | API          | 需CSS内联，移除外链        |
| 小红书     | 浏览器扫码 | 浏览器自动化 | 种草语气，限1000字         |

### 扩展平台推荐

#### 技术类平台

**CSDN**：认证方式为Cookie导入，发布方式为API，内容格式为HTML并支持Markdown语法高亮。需处理代码块语言标识，优势是开发者社区影响力大。

**掘金**：认证方式为Cookie导入，发布方式为API，内容格式为Markdown原生支持。需选择合适的技术标签，优势是前端开发者聚集地。

**博客园**：认证方式为Cookie导入，发布方式为API，内容格式为HTML。需自定义样式，优势是老牌技术社区。

#### 短内容平台

**今日头条**：认证方式为Cookie导入或浏览器自动化，发布方式为API或浏览器自动化，内容格式为HTML并支持富文本。标题限30字，内容限5000字，优势是流量大且推荐算法强。

**百家号**：认证方式为Cookie导入或浏览器自动化，发布方式为API或浏览器自动化，内容格式为HTML。审核严格需优质内容，优势是百度系流量支持。

#### 社区类平台

**简书**：认证方式为Cookie导入，发布方式为API，内容格式为Markdown原生支持。需设置合适的文章分类，优势是写作氛围好。

**SegmentFault**：认证方式为Cookie导入，发布方式为API，内容格式为Markdown原生支持。需选择技术标签，优势是技术问答社区。

#### 视频类平台（文章功能）

**抖音**：认证方式和发布方式均为浏览器自动化，内容格式为纯文本+图片。标题限20字，内容限1000字，优势是短视频平台流量大。

**快手**：认证方式和发布方式均为浏览器自动化，内容格式为纯文本+图片。标题限20字，内容限1000字，优势是下沉市场用户多。

### 技术实现方案

#### 适配器扩展模式

基于现有架构，扩展新平台只需三步：

```python
# 1. 创建适配器文件
# backend/app/adapters/toutiao.py

from app.adapters.base import PlatformAdapter, AuthResult, PublishResult

class ToutiaoAdapter(PlatformAdapter):
    platform_id = "toutiao"
    platform_name = "今日头条"
  
    async def check_auth(self) -> AuthResult:
        # 实现认证检查
        pass
  
    async def upload_image(self, image_path: str) -> str:
        # 实现图片上传
        pass
  
    async def publish(self, article: dict, draft: bool = True) -> PublishResult:
        # 实现发布逻辑
        pass

# 2. 注册适配器
# backend/app/main.py
from app.adapters.toutiao import ToutiaoAdapter
registry.register(ToutiaoAdapter())

# 3. 前端添加平台选项
# frontend/src/types/index.ts
export const PLATFORMS: Platform[] = [
  # ...现有平台
  { id: 'toutiao', name: '今日头条' },
]
```

#### 认证方式统一

**API类平台（Cookie导入）**：

```python
async def check_auth(self) -> AuthResult:
    cookies = load_cookies(self.platform_id)
    if not cookies:
        return AuthResult(ok=False, message=f"未找到{self.platform_name}Cookie")
  
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            "https://api.example.com/user/info",
            headers=self._get_headers(),
            timeout=10,
        )
        if resp.status_code == 200:
            data = resp.json()
            return AuthResult(ok=True, message="已登录", account_name=data.get("nickname"))
        return AuthResult(ok=False, message="Cookie已过期")
```

**浏览器自动化类平台**：

```python
async def start_login(self) -> dict:
    context = await self._get_context(headless=False)
    page = await context.new_page()
    await page.goto(self.LOGIN_URL)
  
    # 等待用户操作（扫码/输入密码）
    # 检测登录成功
    # 保存Cookie和storage state
    pass
```

#### 内容格式适配

```python
def _transform_content(self, html: str, article: dict) -> str:
    # 1. 移除style属性（知乎）
    html = re.sub(r'\s+style="[^"]*"', '', html)
  
    # 2. CSS内联（微信公众号）
    if self.platform_id == "weixin":
        html = css_inline.inline(html)
  
    # 3. 移除外部链接（微信公众号）
    if self.platform_id == "weixin":
        html = re.sub(r'<a[^>]*href="http[^"]*"[^>]*>(.*?)</a>', r'\1', html)
  
    # 4. Markdown转纯文本（小红书）
    if self.platform_id == "xiaohongshu":
        html = self._markdown_to_plain_text(article["content_markdown"])
  
    return html
```

#### 图片处理链路

```python
async def publish(self, article: dict, draft: bool = True) -> PublishResult:
    # 1. 上传图片到各平台
    image_map = {}
    for image_path in article.get("images", []):
        platform_url = await self.upload_image(image_path)
        image_map[image_path] = platform_url
  
    # 2. 替换HTML中的图片路径
    content_html = article["content_html"]
    for local_path, platform_url in image_map.items():
        content_html = content_html.replace(local_path, platform_url)
  
    # 3. 发布内容
    # ...具体平台发布逻辑
```

#### AI内容润色扩展

```python
# backend/app/services/ai_service.py

PLATFORM_PROMPTS = {
    "zhihu": "你是一位专业的技术博主...",
    "bilibili": "你是一位轻松活泼的UP主...",
    "weixin": "你是一位专业的公众号作者...",
    "xiaohongshu": "你是一位种草达人...",
    # 新增平台
    "toutiao": "你是一位今日头条的优质创作者，内容要通俗易懂，吸引大众读者...",
    "csdn": "你是一位技术专家，内容要专业严谨，代码示例丰富...",
    "juejin": "你是一位前端开发者，内容要实用，代码清晰...",
}

async def optimize_content(content: str, platform: str) -> str:
    prompt = PLATFORM_PROMPTS.get(platform, "请优化以下内容...")
    # 调用AI API
    pass
```

### 实施步骤

#### 优先级排序

| 优先级 | 平台             | 类型       | 说明                         |
| ------ | ---------------- | ---------- | ---------------------------- |
| P0     | CSDN、掘金、博客园 | 技术类平台 | 开发者社区，技术内容发布首选 |
| P1     | 今日头条、百家号   | 流量类平台 | 流量大，推荐算法强           |
| P2     | 简书、SegmentFault | 社区类平台 | 写作氛围好，技术问答社区     |
| P3     | 抖音、快手         | 视频类平台 | 短视频平台，文章功能较新     |

#### 实施流程

1. **平台调研**：分析目标平台的API接口或页面结构，确定认证方式，了解内容格式限制
2. **适配器开发**：创建平台适配器文件，实现认证、上传、发布三个核心方法，处理平台特殊要求
3. **前端集成**：更新平台列表，添加平台特定的UI元素，测试发布流程
4. **测试验证**：单元测试适配器方法，集成测试发布流程，用户验收测试

### 技术挑战与解决方案

| 挑战           | 问题描述                             | 解决方案                                       |
| -------------- | ------------------------------------ | ---------------------------------------------- |
| 反爬机制       | 部分平台有严格的反爬检测             | 使用Patchright反检测分支，添加随机延迟，模拟真实用户行为 |
| 内容格式差异   | 各平台对HTML/Markdown支持程度不同    | 实现平台特定的内容转换器，提供内容预览功能     |
| 认证状态管理   | Cookie/Token过期、多账号管理         | 定期检查认证状态，提供一键重新登录             |
| 图片处理       | 各平台图片上传限制不同               | 实现平台特定的图片压缩，支持图片格式转换       |

### 扩展性设计

#### 配置化平台

```python
# backend/app/config/platforms.py

PLATFORM_CONFIG = {
    "zhihu": {
        "name": "知乎",
        "auth_type": "cookie",
        "content_type": "html",
        "max_title_length": 100,
        "max_content_length": 50000,
        "supports_markdown": True,
    },
    "toutiao": {
        "name": "今日头条",
        "auth_type": "browser",
        "content_type": "html",
        "max_title_length": 30,
        "max_content_length": 5000,
        "supports_markdown": False,
    },
}
```

#### 插件化架构

```python
# 支持第三方平台插件
class PlatformPlugin:
    def __init__(self, platform_id: str, adapter_class: type):
        self.platform_id = platform_id
        self.adapter_class = adapter_class
  
    def register(self):
        registry.register(self.adapter_class())
```

### 用户体验优化

- **智能推荐**：根据文章内容自动推荐合适平台，提供平台特点对比，智能内容适配建议
- **批量操作**：一键发布到所有平台，批量设置发布参数，定时发布管理
- **数据分析**：各平台发布效果对比，内容表现统计，优化建议

### 维护与迭代

- **平台接口监控**：定期检查平台API变化，自动化测试用例，快速修复机制
- **用户反馈收集**：发布失败原因分析，用户建议收集，优先级调整
- **持续优化**：内容质量提升，发布效率优化，用户体验改进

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
