FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制应用文件
COPY . .

# 创建配置文件（如果不存在）
RUN if [ ! -f config.json ]; then cp config.json.example config.json; fi

# 暴露端口（Zeabur 会自动设置 PORT 环境变量）
EXPOSE 8080

# 启动应用 - 使用环境变量 PORT
CMD gunicorn app:app --bind 0.0.0.0:${PORT:-8080} --workers 2 --timeout 120 --access-logfile - --error-logfile -
