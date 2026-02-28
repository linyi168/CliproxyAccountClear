# Zeabur 部署指南

本文档详细说明如何将 CLIProxy 账号管理系统部署到 Zeabur 平台。

## 前置要求

- GitHub 账号
- Zeabur 账号（可使用 GitHub 登录）
- 已 Fork 本项目到你的 GitHub

## 部署步骤

### 1. 准备 GitHub 仓库

1. 访问本项目的 GitHub 页面
2. 点击右上角的 **Fork** 按钮
3. 将项目 Fork 到你的 GitHub 账号下

### 2. 登录 Zeabur

1. 访问 [Zeabur](https://zeabur.com)
2. 点击 **Sign in with GitHub** 使用 GitHub 登录
3. 授权 Zeabur 访问你的 GitHub 仓库

### 3. 创建新项目

1. 在 Zeabur 控制台点击 **New Project**
2. 选择 **Deploy from GitHub**
3. 在仓库列表中找到你 Fork 的 `CliproxyAccountClear` 项目
4. 点击 **Import** 导入项目

### 4. 配置部署

Zeabur 会自动检测项目类型并配置部署：

- **检测到 Python 项目**：自动使用 `requirements.txt`
- **检测到 Procfile**：自动使用 gunicorn 启动
- **检测到 runtime.txt**：使用指定的 Python 版本

无需额外配置，Zeabur 会自动完成以下操作：
- 安装 Python 3.11
- 安装项目依赖
- 启动 Web 服务

### 5. 等待部署完成

- 部署过程通常需要 2-5 分钟
- 可以在 **Logs** 标签页查看部署日志
- 部署成功后会显示访问链接

### 6. 配置系统

首次访问需要配置系统：

1. 点击 Zeabur 提供的访问链接
2. 在 Web 界面点击右上角 **"配置"** 按钮
3. 填入以下信息：
   - **服务地址**: 你的 CLIProxy 管理端地址
   - **管理令牌**: 管理端的 token
   - **并发数**: 保持默认值即可
4. 点击 **"保存配置"**

配置会自动保存到服务器的 `config.json` 文件中。

## 环境变量（可选）

如果需要通过环境变量配置，可以在 Zeabur 项目设置中添加：

| 变量名 | 说明 | 示例 |
|--------|------|------|
| `PORT` | 服务端口（自动设置） | `8080` |
| `CONFIG_FILE` | 配置文件路径 | `config.json` |

## 域名绑定

### 使用 Zeabur 提供的域名

Zeabur 会自动为你的项目分配一个域名，格式如：
```
your-project-name.zeabur.app
```

### 绑定自定义域名

1. 在 Zeabur 项目设置中点击 **Domains**
2. 点击 **Add Domain**
3. 输入你的域名（如 `cliproxy.yourdomain.com`）
4. 按照提示在你的 DNS 服务商添加 CNAME 记录：
   ```
   CNAME: cliproxy -> your-project.zeabur.app
   ```
5. 等待 DNS 生效（通常 5-30 分钟）

## 持久化存储

Zeabur 的文件系统是临时的，重新部署会丢失数据。如需持久化配置：

### 方案 1: 使用环境变量（推荐）

在 Zeabur 项目设置中添加环境变量，然后修改代码从环境变量读取配置。

### 方案 2: 使用 Zeabur 数据库

可以添加 PostgreSQL 或 MongoDB 服务来存储配置。

### 方案 3: 每次手动配置

部署后在 Web 界面重新配置（最简单但不推荐）。

## 更新部署

### 自动部署

Zeabur 支持自动部署：

1. 在 Zeabur 项目设置中启用 **Auto Deploy**
2. 每次推送代码到 GitHub 主分支时自动部署

### 手动部署

1. 在 Zeabur 控制台找到你的项目
2. 点击 **Redeploy** 按钮
3. 选择要部署的分支或提交

## 监控和日志

### 查看日志

1. 在 Zeabur 项目页面点击 **Logs** 标签
2. 可以查看实时日志和历史日志
3. 支持按时间筛选和搜索

### 监控指标

Zeabur 提供以下监控指标：
- CPU 使用率
- 内存使用率
- 网络流量
- 请求数量

## 成本说明

Zeabur 提供免费套餐：
- **免费额度**: 每月一定的计算时间
- **休眠机制**: 长时间无访问会自动休眠
- **唤醒时间**: 首次访问需要 5-10 秒唤醒

如需更高性能，可升级到付费套餐。

## 故障排查

### 502 错误 (SERVICE_UNAVAILABLE)

这是最常见的部署问题，通常由以下原因引起：

1. **端口配置错误**
   - 确保应用监听 Zeabur 提供的 `PORT` 环境变量
   - 检查 Dockerfile 中的端口配置
   - 解决方案：已在最新版本中修复，使用 `${PORT:-8080}`

2. **健康检查失败**
   - Zeabur 无法访问健康检查端点
   - 解决方案：访问 `/health` 端点应返回 200 状态码

3. **启动超时**
   - 应用启动时间过长（超过 60 秒）
   - 解决方案：优化启动流程，减少初始化时间

4. **依赖安装失败**
   - 检查 Logs 中是否有依赖安装错误
   - 解决方案：确保 `requirements.txt` 中的版本兼容

**快速修复步骤：**
```bash
# 1. 确认 Dockerfile 使用动态端口
CMD gunicorn app:app --bind 0.0.0.0:${PORT:-8080} --workers 2 --timeout 120

# 2. 确认健康检查端点存在
# 访问 https://your-app.zeabur.app/health 应返回 {"status": "ok"}

# 3. 查看部署日志
# 在 Zeabur 控制台的 Logs 标签查看详细错误信息
```

### 部署失败

1. 检查 **Logs** 中的错误信息
2. 确认 `requirements.txt` 中的依赖版本兼容
3. 确认 Python 版本正确（3.11+）

### 无法访问

1. 检查部署状态是否为 **Running**
2. 检查域名 DNS 是否生效
3. 检查防火墙设置

### 配置丢失

1. 重新部署后需要重新配置
2. 考虑使用环境变量或数据库持久化配置

### 性能问题

1. 检查并发数设置是否过高
2. 考虑升级到更高配置的套餐
3. 优化检测逻辑，减少不必要的请求

## 安全建议

1. **不要在代码中硬编码敏感信息**
   - 使用环境变量或配置文件
   - 不要将 `config.json` 提交到 Git

2. **定期更换令牌**
   - 定期更新管理端令牌
   - 使用强密码

3. **限制访问**
   - 考虑添加身份验证
   - 使用 Zeabur 的访问控制功能

4. **监控异常**
   - 定期查看日志
   - 设置告警通知

## 支持

如遇到问题：
- 查看 [Zeabur 文档](https://zeabur.com/docs)
- 提交 [GitHub Issue](https://github.com/linyi168/CliproxyAccountClear/issues)
- 访问项目主页：https://github.com/linyi168/CliproxyAccountClear

---

**祝部署顺利！** 🚀
