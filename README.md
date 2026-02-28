# CLIProxy 账号管理系统

<div align="center">

![Version](https://img.shields.io/badge/version-2.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11+-green.svg)
![License](https://img.shields.io/badge/license-MIT-orange.svg)

一个现代化的 CLIProxy 账号批量管理 Web 应用，支持 401 检测、额度监控和批量操作。

[功能特性](#功能特性) • [快速开始](#快速开始) • [部署指南](#部署指南) • [使用说明](#使用说明)

</div>

---

## 📋 功能特性

### 核心功能
- ✅ **账号管理** - 从 CLIProxy 管理端拉取和管理账号列表
- 🔍 **401 检测** - 批量检测账号是否失效（401状态）
- 📊 **额度监控** - 实时检测周额度和5小时额度使用情况
- ⚡ **批量操作** - 支持批量关闭、恢复、删除账号
- 🎯 **智能过滤** - 按状态、关键词快速筛选账号
- 🚀 **高并发** - 异步处理，支持数百账号并发检测

### 技术特性
- 🌐 **Web 界面** - 现代化响应式设计，支持移动端
- ☁️ **云部署** - 一键部署到 Zeabur、Heroku 等平台
- 🔒 **安全可靠** - 配置加密存储，操作二次确认
- 📱 **实时反馈** - 操作进度实时显示

---

## 🚀 快速开始

### 本地运行

#### 1. 克隆项目
```bash
git clone https://github.com/linyi168/CliproxyAccountClear.git
cd CliproxyAccountClear
```

#### 2. 安装依赖
```bash
pip install -r requirements.txt
```

#### 3. 配置系统
复制配置模板并编辑：
```bash
cp config.json.example config.json
```

编辑 `config.json`，填入你的 CLIProxy 管理端信息：
```json
{
  "base_url": "http://your-cliproxy-url:2083",
  "token": "your-management-token",
  "workers": 200,
  "quota_workers": 150,
  "weekly_quota_threshold": 99,
  "primary_quota_threshold": 99
}
```

#### 4. 启动应用
```bash
python app.py
```

访问 `http://localhost:8080` 即可使用。

---

## ☁️ 部署指南

### Zeabur 部署（推荐）

1. **Fork 本项目到你的 GitHub**

2. **在 Zeabur 创建新项目**
   - 访问 [Zeabur](https://zeabur.com)
   - 点击 "New Project"
   - 选择 "Deploy from GitHub"
   - 选择你 fork 的仓库

3. **配置环境变量**（可选）
   - 在 Zeabur 项目设置中添加环境变量
   - `PORT`: 自动设置，无需配置
   - 其他配置可在 Web 界面中设置

4. **部署完成**
   - Zeabur 会自动检测 Python 项目并部署
   - 部署完成后会提供访问链接

> ⚠️ **遇到 502 错误？** 查看 [Zeabur 502 错误修复指南](ZEABUR_502_FIX.md)

📚 **详细部署文档**: [DEPLOY.md](DEPLOY.md)

### Heroku 部署

```bash
# 安装 Heroku CLI
# 登录 Heroku
heroku login

# 创建应用
heroku create your-app-name

# 推送代码
git push heroku main

# 打开应用
heroku open
```

### Docker 部署

```bash
# 构建镜像
docker build -t cliproxy-manager .

# 运行容器
docker run -d -p 8080:8080 \
  -v $(pwd)/config.json:/app/config.json \
  cliproxy-manager
```

---

## 📖 使用说明

### 1. 配置系统

首次使用需要配置 CLIProxy 管理端信息：

1. 点击右上角 **"配置"** 按钮
2. 填写以下信息：
   - **服务地址**: CLIProxy 管理端地址（如 `http://127.0.0.1:2083`）
   - **管理令牌**: 管理端的 token 或 cpa_password
   - **并发数**: 根据服务器性能调整（默认值通常够用）
   - **额度阈值**: 设置判定"无额度"的百分比阈值
3. 点击 **"保存配置"**

### 2. 加载账号

点击 **"刷新账号"** 按钮，系统会从管理端拉取所有账号列表。

### 3. 检测账号

#### 检查 401
- 点击 **"检查401"** 按钮
- 系统会并发检测所有账号的有效性
- 失效账号会标记为 "401失效"

#### 检查额度
- 点击 **"检查额度"** 按钮
- 系统会检测活跃账号的额度使用情况
- 显示周额度和5小时额度使用率

#### 联合检测
- 点击 **"检查401+额度"** 按钮
- 同时执行 401 和额度检测

### 4. 批量操作

#### 选择账号
- 勾选需要操作的账号
- 或使用表头的复选框全选

#### 执行操作
- **关闭选中**: 将选中账号设为禁用状态
- **恢复选中**: 恢复已关闭的账号
- **永久删除**: ⚠️ 不可恢复，请谨慎操作

### 5. 过滤筛选

使用过滤栏快速定位账号：
- **搜索框**: 按账号名称或邮箱搜索
- **状态筛选**: 按活跃、错误、已关闭等状态筛选

---

## ⚙️ 配置说明

### config.json 参数详解

```json
{
  "base_url": "管理端地址",
  "token": "管理令牌",
  "target_type": "账号类型（默认 codex）",
  "provider": "提供商过滤（可选）",
  "workers": "401检测并发数（默认200）",
  "quota_workers": "额度检测并发数（默认150）",
  "close_workers": "关闭操作并发数（默认20）",
  "enable_workers": "恢复操作并发数（默认20）",
  "delete_workers": "删除操作并发数（默认40）",
  "timeout": "请求超时时间（秒，默认10）",
  "retries": "失败重试次数（默认1）",
  "user_agent": "请求 User-Agent",
  "chatgpt_account_id": "ChatGPT 账号 ID（可选）",
  "weekly_quota_threshold": "周额度阈值（%，默认99）",
  "primary_quota_threshold": "5小时额度阈值（%，默认99）"
}
```

### 性能调优建议

- **并发数**: 根据服务器性能调整，过高可能导致超时
- **超时时间**: 网络较慢时可适当增加
- **重试次数**: 网络不稳定时可增加到 2-3 次

---

## 🔒 安全建议

1. **不要公开分享** 包含真实令牌的配置文件
2. **定期更换** 管理令牌
3. **删除前确认** 永久删除操作不可恢复
4. **备份重要数据** 在批量操作前建议备份
5. **使用 HTTPS** 生产环境建议配置 SSL 证书

---

## 🛠️ 技术栈

### 后端
- **Flask** - Web 框架
- **aiohttp** - 异步 HTTP 客户端
- **gunicorn** - WSGI 服务器

### 前端
- **原生 JavaScript** - 无框架依赖
- **CSS3** - 现代化响应式设计
- **SVG Icons** - 矢量图标

---

## 📝 更新日志

### v2.0.0 (2024-02-28)
- 🎉 全新 Web 版本发布
- ✨ 现代化响应式界面
- ☁️ 支持云平台一键部署
- 🚀 性能优化，支持更高并发
- 📱 移动端适配

### v1.0.0
- 初始桌面版本

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📄 许可证

本项目采用 MIT 许可证。详见 [LICENSE](LICENSE) 文件。

---

## ⚠️ 免责声明

- 本软件为**免费软件**，请勿出售
- 仅用于**运维与测试**场景
- 请确保使用行为符合目标平台条款及当地法律法规
- 删除操作**不可恢复**，请谨慎使用

---

## 💬 支持

如有问题或建议，请：
- 提交 [Issue](https://github.com/linyi168/CliproxyAccountClear/issues)
- 访问项目主页：https://github.com/linyi168/CliproxyAccountClear

---

<div align="center">

**⭐ 如果这个项目对你有帮助，请给个 Star！**

Made with ❤️ by CLIProxy Community

</div>
