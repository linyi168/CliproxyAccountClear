# Zeabur 502 错误修复指南

## 问题描述
部署到 Zeabur 后访问应用时出现 `502: SERVICE_UNAVAILABLE` 错误。

## 根本原因
1. 应用没有正确监听 Zeabur 提供的动态端口
2. 缺少健康检查端点
3. Dockerfile 中硬编码了端口号

## 解决方案

### 已修复的文件

#### 1. Dockerfile
```dockerfile
# 修改前（错误）
EXPOSE 5000
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "120"]

# 修改后（正确）
EXPOSE 8080
CMD gunicorn app:app --bind 0.0.0.0:${PORT:-8080} --workers 2 --timeout 120 --access-logfile - --error-logfile -
```

关键改动：
- 使用 `${PORT:-8080}` 读取环境变量，默认 8080
- 添加日志输出到标准输出/错误流
- 移除 JSON 数组格式，使用 shell 格式以支持环境变量

#### 2. app.py
```python
# 添加健康检查端点
@app.route('/health')
def health():
    """健康检查端点"""
    return jsonify({"status": "ok", "service": "cliproxy-account-clear"}), 200

# 修改默认端口
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))  # 从 5000 改为 8080
    app.run(host='0.0.0.0', port=port, debug=False)
```

#### 3. zeabur.json（新增）
```json
{
  "name": "cliproxy-account-clear",
  "build": {
    "dockerfile": "Dockerfile"
  },
  "env": {
    "PORT": "8080"
  },
  "healthcheck": {
    "path": "/health",
    "interval": 30,
    "timeout": 10
  }
}
```

## 部署步骤

### 1. 更新代码
```bash
git pull origin main
```

### 2. 在 Zeabur 重新部署
1. 进入 Zeabur 控制台
2. 找到你的项目
3. 点击 **Redeploy** 按钮
4. 等待部署完成（约 2-3 分钟）

### 3. 验证部署
访问以下端点确认服务正常：

```bash
# 健康检查
curl https://your-app.zeabur.app/health
# 应返回: {"status":"ok","service":"cliproxy-account-clear"}

# 主页
curl https://your-app.zeabur.app/
# 应返回 HTML 页面
```

## 调试技巧

### 查看实时日志
1. 在 Zeabur 控制台点击 **Logs** 标签
2. 查找以下关键信息：
   ```
   [INFO] Starting gunicorn 21.2.0
   [INFO] Listening at: http://0.0.0.0:8080
   [INFO] Using worker: sync
   [INFO] Booting worker with pid: xxx
   ```

### 常见错误信息

#### 错误 1: "Address already in use"
```
[ERROR] [Errno 98] Address already in use
```
**原因**: 端口被占用  
**解决**: Zeabur 会自动处理，无需手动修复

#### 错误 2: "Connection refused"
```
502 Bad Gateway
```
**原因**: 应用未监听正确端口  
**解决**: 确认使用了 `${PORT}` 环境变量

#### 错误 3: "Health check failed"
```
Health check timeout
```
**原因**: `/health` 端点不存在或响应慢  
**解决**: 确认已添加健康检查端点

## 环境变量配置

在 Zeabur 项目设置中可以添加以下环境变量：

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| `PORT` | 服务端口 | 8080（Zeabur 自动设置） |
| `CONFIG_FILE` | 配置文件路径 | config.json |
| `WORKERS` | Gunicorn 工作进程数 | 2 |

## 性能优化建议

### 1. 调整 Worker 数量
```dockerfile
# 根据实例规格调整
CMD gunicorn app:app --bind 0.0.0.0:${PORT:-8080} --workers 4 --timeout 120
```

### 2. 启用 Gevent Worker
```bash
# 在 requirements.txt 添加
gevent==23.9.1

# 修改 Dockerfile CMD
CMD gunicorn app:app --bind 0.0.0.0:${PORT:-8080} --worker-class gevent --workers 2
```

### 3. 添加请求超时
```python
# 在 app.py 添加
from werkzeug.middleware.proxy_fix import ProxyFix
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)
```

## 验证清单

部署后检查以下项目：

- [ ] 访问主页 `/` 正常显示
- [ ] 访问 `/health` 返回 `{"status":"ok"}`
- [ ] 日志中显示 "Listening at: http://0.0.0.0:8080"
- [ ] 没有 502 或 503 错误
- [ ] 配置页面可以正常访问
- [ ] API 端点响应正常

## 仍然无法解决？

### 1. 检查 Zeabur 服务状态
访问 [Zeabur Status](https://status.zeabur.com) 确认平台无故障

### 2. 查看完整日志
```bash
# 在 Zeabur 控制台下载完整日志
# 查找关键错误信息
```

### 3. 本地测试
```bash
# 使用 Docker 本地测试
docker build -t cliproxy-test .
docker run -p 8080:8080 -e PORT=8080 cliproxy-test

# 访问 http://localhost:8080/health
```

### 4. 联系支持
- GitHub Issues: https://github.com/linyi168/CliproxyAccountClear/issues
- Zeabur Discord: https://discord.gg/zeabur

## 总结

502 错误的核心问题是**端口配置不匹配**。确保：
1. ✅ Dockerfile 使用 `${PORT}` 环境变量
2. ✅ 添加 `/health` 健康检查端点
3. ✅ Gunicorn 绑定到 `0.0.0.0:${PORT}`
4. ✅ 日志输出到标准流

修复后重新部署即可解决问题。
