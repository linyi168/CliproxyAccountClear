# 项目结构说明

```
CliproxyAccountClear/
├── app.py                      # Flask 后端主程序
├── requirements.txt            # Python 依赖列表
├── Procfile                    # Zeabur/Heroku 启动配置
├── Dockerfile                  # Docker 容器配置
├── runtime.txt                 # Python 版本指定
├── config.json.example         # 配置文件模板
├── .gitignore                  # Git 忽略规则
│
├── templates/                  # HTML 模板目录
│   └── index.html             # 主页面
│
├── static/                     # 静态资源目录
│   ├── css/
│   │   └── style.css          # 样式表
│   └── js/
│       └── app.js             # 前端 JavaScript
│
├── start.sh                    # Linux/Mac 启动脚本
├── start.bat                   # Windows 启动脚本
│
├── README.md                   # 项目说明文档
├── DEPLOY.md                   # 部署指南
├── LICENSE                     # 开源许可证
└── PROJECT_STRUCTURE.md        # 本文件
```

## 核心文件说明

### 后端文件

#### app.py
Flask Web 应用主程序，包含：
- API 路由定义
- 账号管理逻辑
- 401 检测功能
- 额度检测功能
- 批量操作功能

主要 API 端点：
- `GET /` - 首页
- `GET/POST /api/config` - 配置管理
- `GET /api/accounts` - 获取账号列表
- `POST /api/check/401` - 检测401
- `POST /api/check/quota` - 检测额度
- `POST /api/accounts/close` - 关闭账号
- `POST /api/accounts/enable` - 恢复账号
- `POST /api/accounts/delete` - 删除账号

### 前端文件

#### templates/index.html
主页面 HTML 结构，包含：
- 页面布局
- 配置模态框
- 账号表格
- 加载动画

#### static/css/style.css
样式表，包含：
- 响应式布局
- 现代化 UI 设计
- 动画效果
- 移动端适配

#### static/js/app.js
前端 JavaScript，包含：
- API 调用逻辑
- 账号列表管理
- 过滤和搜索
- 用户交互处理

### 配置文件

#### requirements.txt
Python 依赖包列表：
- Flask - Web 框架
- Flask-CORS - 跨域支持
- aiohttp - 异步 HTTP 客户端
- requests - HTTP 请求库
- gunicorn - WSGI 服务器

#### Procfile
Zeabur/Heroku 部署配置：
```
web: gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120
```

#### Dockerfile
Docker 容器配置：
- 基于 Python 3.11-slim
- 安装依赖
- 暴露 5000 端口
- 使用 gunicorn 启动

#### runtime.txt
指定 Python 版本：
```
python-3.11.7
```

#### config.json.example
配置文件模板，包含：
- base_url - 管理端地址
- token - 管理令牌
- workers - 并发数配置
- quota_threshold - 额度阈值

### 启动脚本

#### start.sh (Linux/Mac)
自动化启动脚本：
- 检查 Python 环境
- 创建虚拟环境
- 安装依赖
- 启动应用

#### start.bat (Windows)
Windows 启动脚本：
- 检查 Python 环境
- 创建虚拟环境
- 安装依赖
- 启动应用

### 文档文件

#### README.md
项目主文档，包含：
- 功能介绍
- 快速开始
- 部署指南
- 使用说明
- 配置说明

#### DEPLOY.md
详细部署指南，包含：
- Zeabur 部署步骤
- 环境变量配置
- 域名绑定
- 故障排查

#### LICENSE
MIT 开源许可证

## 运行时文件（不提交到 Git）

```
CliproxyAccountClear/
├── config.json                 # 实际配置文件（包含敏感信息）
├── venv/                       # Python 虚拟环境
├── __pycache__/               # Python 缓存
└── *.log                       # 日志文件
```

这些文件在 `.gitignore` 中被忽略，不会提交到版本控制。

## 开发流程

### 1. 本地开发

```bash
# 克隆项目
git clone https://github.com/linyi168/CliproxyAccountClear.git
cd CliproxyAccountClear

# 创建虚拟环境
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate.bat  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置系统
cp config.json.example config.json
# 编辑 config.json

# 启动开发服务器
python app.py
```

### 2. 修改代码

- 后端逻辑：修改 `app.py`
- 前端样式：修改 `static/css/style.css`
- 前端逻辑：修改 `static/js/app.js`
- 页面结构：修改 `templates/index.html`

### 3. 测试

```bash
# 启动应用
python app.py

# 访问测试
open http://localhost:8080
```

### 4. 部署

#### Docker 部署
```bash
docker build -t cliproxy-manager .
docker run -p 8080:8080 cliproxy-manager
```

#### Zeabur 部署
1. 推送代码到 GitHub
2. 在 Zeabur 导入项目
3. 自动部署

## 技术架构

### 后端架构
```
Flask Application
├── Routes (API 端点)
├── Business Logic (业务逻辑)
│   ├── Account Management (账号管理)
│   ├── 401 Detection (401检测)
│   ├── Quota Check (额度检测)
│   └── Batch Operations (批量操作)
└── Data Layer (数据层)
    └── Config File (配置文件)
```

### 前端架构
```
Single Page Application
├── UI Components (UI 组件)
│   ├── Header (头部)
│   ├── Toolbar (工具栏)
│   ├── Filter Bar (过滤栏)
│   ├── Account Table (账号表格)
│   └── Config Modal (配置模态框)
├── State Management (状态管理)
│   ├── allAccounts (所有账号)
│   ├── filteredAccounts (过滤后账号)
│   └── config (配置)
└── API Client (API 客户端)
    └── Fetch API (HTTP 请求)
```

## 性能优化

### 后端优化
- 使用 asyncio 实现异步并发
- 连接池管理（aiohttp.TCPConnector）
- 信号量控制并发数（asyncio.Semaphore）
- gunicorn 多进程部署

### 前端优化
- 原生 JavaScript，无框架开销
- CSS 动画使用 GPU 加速
- 按需加载和渲染
- 防抖和节流

## 安全考虑

### 后端安全
- 配置文件不提交到 Git
- API 端点输入验证
- 错误信息不暴露敏感数据
- CORS 配置

### 前端安全
- XSS 防护（HTML 转义）
- CSRF 防护（Flask 内置）
- 敏感操作二次确认
- 配置信息脱敏显示

## 扩展建议

### 功能扩展
- [ ] 添加用户认证
- [ ] 支持多用户管理
- [ ] 添加操作日志
- [ ] 支持定时任务
- [ ] 添加数据导出
- [ ] 支持批量导入

### 技术扩展
- [ ] 使用 Redis 缓存
- [ ] 使用数据库存储配置
- [ ] 添加 WebSocket 实时推送
- [ ] 使用 Vue/React 重构前端
- [ ] 添加单元测试
- [ ] 添加 CI/CD 流程

---

**维护者**: CLIProxy Community  
**最后更新**: 2024-02-28
