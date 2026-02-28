#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CLIProxy Account Clear - Web API
基于 Flask 的 Web 版本，支持 Zeabur 部署
"""

import os
import json
import asyncio
from datetime import datetime
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import aiohttp

app = Flask(__name__)
CORS(app)

# 配置
CONFIG_FILE = os.environ.get('CONFIG_FILE', 'config.json')
DEFAULT_UA = "codex_cli_rs/0.76.0 (Debian 13.0.0; x86_64) WindowsTerminal"


def load_config():
    """加载配置文件"""
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    # 如果配置文件不存在，尝试从示例文件创建
    example_file = 'config.json.example'
    if os.path.exists(example_file):
        with open(example_file, 'r', encoding='utf-8') as f:
            default_config = json.load(f)
        save_config(default_config)
        return default_config
    return {}


def save_config(config):
    """保存配置文件"""
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)


def mgmt_headers(token):
    """生成管理端请求头"""
    return {"Authorization": f"Bearer {token}", "Accept": "application/json"}


def safe_json(resp):
    """安全解析 JSON"""
    try:
        return resp.json()
    except Exception:
        return {}


def safe_json_text(text):
    """安全解析 JSON 文本"""
    try:
        return json.loads(text)
    except Exception:
        return {}


def get_item_type(item):
    """获取账号类型"""
    return item.get("type") or item.get("typo")


def extract_chatgpt_account_id(item):
    """提取 ChatGPT 账号 ID"""
    for key in ("chatgpt_account_id", "chatgptAccountId", "account_id", "accountId"):
        val = item.get(key)
        if val:
            return val
    return None


async def fetch_auth_files(base_url, token, timeout=10):
    """拉取账号列表"""
    async with aiohttp.ClientSession() as session:
        async with session.get(
            f"{base_url}/v0/management/auth-files",
            headers=mgmt_headers(token),
            timeout=timeout
        ) as resp:
            resp.raise_for_status()
            data = await resp.json()
            return data.get("files") or []


async def probe_accounts(base_url, token, candidates, user_agent, fallback_account_id, workers, timeout, retries):
    """批量检测401状态"""
    async def probe_one(session, sem, item):
        auth_index = item.get("auth_index")
        name = item.get("name") or item.get("id")
        account = item.get("account") or item.get("email") or ""

        result = {
            "name": name,
            "account": account,
            "auth_index": auth_index,
            "provider": item.get("provider"),
            "type": get_item_type(item),
            "status_code": None,
            "invalid_401": False,
            "error": None,
        }

        if not auth_index:
            result["error"] = "missing auth_index"
            return result

        chatgpt_account_id = extract_chatgpt_account_id(item) or fallback_account_id
        payload = {
            "authIndex": auth_index,
            "method": "GET",
            "url": "https://chatgpt.com/backend-api/wham/usage",
            "header": {
                "Authorization": "Bearer $TOKEN$",
                "Content-Type": "application/json",
                "User-Agent": user_agent,
            }
        }
        if chatgpt_account_id:
            payload["header"]["Chatgpt-Account-Id"] = chatgpt_account_id

        for attempt in range(retries + 1):
            try:
                async with sem:
                    async with session.post(
                        f"{base_url}/v0/management/api-call",
                        headers={**mgmt_headers(token), "Content-Type": "application/json"},
                        json=payload,
                        timeout=timeout,
                    ) as resp:
                        text = await resp.text()
                        if resp.status >= 400:
                            raise RuntimeError(f"api-call http {resp.status}")

                        data = safe_json_text(text)
                        sc = data.get("status_code")
                        result["status_code"] = sc
                        result["invalid_401"] = (sc == 401)
                        result["error"] = None if sc else "missing status_code"
                        return result
            except Exception as e:
                result["error"] = str(e)
                if attempt >= retries:
                    return result

        return result

    connector = aiohttp.TCPConnector(limit=max(1, workers))
    client_timeout = aiohttp.ClientTimeout(total=max(1, timeout))
    sem = asyncio.Semaphore(max(1, workers))

    out = []
    async with aiohttp.ClientSession(connector=connector, timeout=client_timeout) as session:
        tasks = [asyncio.create_task(probe_one(session, sem, item)) for item in candidates]
        for t in asyncio.as_completed(tasks):
            out.append(await t)
    return out


async def check_quota_accounts(base_url, token, candidates, user_agent, fallback_account_id, workers, timeout, retries, weekly_threshold, primary_threshold):
    """批量检测额度"""
    async def quota_one(session, sem, item):
        auth_index = item.get("auth_index")
        name = item.get("name") or item.get("id")
        account = item.get("account") or item.get("email") or ""

        result = {
            "name": name,
            "account": account,
            "auth_index": auth_index,
            "provider": item.get("provider"),
            "type": get_item_type(item),
            "status_code": None,
            "used_percent": None,
            "reset_at": None,
            "primary_used_percent": None,
            "individual_used_percent": None,
            "invalid_quota": False,
            "quota_source": None,
            "invalid_401": False,
            "error": None,
        }

        if not auth_index:
            result["error"] = "missing auth_index"
            return result

        chatgpt_account_id = extract_chatgpt_account_id(item) or fallback_account_id
        payload = {
            "authIndex": auth_index,
            "method": "GET",
            "url": "https://chatgpt.com/backend-api/wham/usage",
            "header": {
                "Authorization": "Bearer $TOKEN$",
                "Content-Type": "application/json",
                "User-Agent": user_agent,
            }
        }
        if chatgpt_account_id:
            payload["header"]["Chatgpt-Account-Id"] = chatgpt_account_id

        for attempt in range(retries + 1):
            try:
                async with sem:
                    async with session.post(
                        f"{base_url}/v0/management/api-call",
                        headers={**mgmt_headers(token), "Content-Type": "application/json"},
                        json=payload,
                        timeout=timeout,
                    ) as resp:
                        text = await resp.text()
                        if resp.status >= 400:
                            raise RuntimeError(f"api-call http {resp.status}")

                        data = safe_json_text(text)
                        sc = data.get("status_code")
                        result["status_code"] = sc

                        if sc == 200:
                            body = data.get("body", "")
                            usage_data = safe_json_text(body) if isinstance(body, str) else body
                            rate_limit = usage_data.get("rate_limit") or usage_data.get("rateLimit") or {}

                            # 解析额度窗口
                            windows = []
                            for key in ["primary_window", "secondary_window", "individual_window", "primaryWindow", "secondaryWindow", "individualWindow"]:
                                win = rate_limit.get(key)
                                if isinstance(win, dict):
                                    windows.append({
                                        "name": key,
                                        "used_percent": win.get("used_percent") or win.get("usedPercent"),
                                        "reset_at": win.get("reset_at") or win.get("resetAt"),
                                    })

                            weekly_window = next((w for w in windows if "individual" in w["name"].lower()), None)
                            short_window = next((w for w in windows if "secondary" in w["name"].lower()), None)

                            if not weekly_window and windows:
                                weekly_window = windows[0]
                            if not short_window and len(windows) > 1:
                                short_window = windows[1]

                            weekly_percent = weekly_window.get("used_percent") if weekly_window else None
                            short_percent = short_window.get("used_percent") if short_window else None

                            result["individual_used_percent"] = weekly_percent
                            result["primary_used_percent"] = short_percent

                            if weekly_percent is not None:
                                result["used_percent"] = weekly_percent
                                result["quota_source"] = "weekly"
                                result["invalid_quota"] = weekly_percent >= weekly_threshold
                                result["reset_at"] = weekly_window.get("reset_at")
                            elif short_percent is not None:
                                result["used_percent"] = short_percent
                                result["quota_source"] = "5hour"
                                result["invalid_quota"] = short_percent >= primary_threshold
                                result["reset_at"] = short_window.get("reset_at")

                        elif sc == 401:
                            result["invalid_401"] = True

                        result["error"] = None if sc else "missing status_code"
                        return result
            except Exception as e:
                result["error"] = str(e)
                if attempt >= retries:
                    return result

        return result

    connector = aiohttp.TCPConnector(limit=max(1, workers))
    client_timeout = aiohttp.ClientTimeout(total=max(1, timeout))
    sem = asyncio.Semaphore(max(1, workers))

    out = []
    async with aiohttp.ClientSession(connector=connector, timeout=client_timeout) as session:
        tasks = [asyncio.create_task(quota_one(session, sem, item)) for item in candidates]
        for t in asyncio.as_completed(tasks):
            out.append(await t)
    return out


async def set_disabled_names(base_url, token, names, disabled, workers, timeout):
    """批量设置账号状态"""
    async def set_one(session, sem, name):
        url = f"{base_url}/v0/management/auth-files/status"
        payload = {"name": name, "disabled": bool(disabled)}
        try:
            async with sem:
                async with session.patch(
                    url,
                    headers={**mgmt_headers(token), "Content-Type": "application/json"},
                    json=payload,
                    timeout=timeout,
                ) as resp:
                    text = await resp.text()
                    data = safe_json_text(text)
                    ok = resp.status == 200 and data.get("status") == "ok"
                    return {"name": name, "updated": ok, "error": None if ok else text[:200]}
        except Exception as e:
            return {"name": name, "updated": False, "error": str(e)}

    connector = aiohttp.TCPConnector(limit=max(1, workers))
    client_timeout = aiohttp.ClientTimeout(total=max(1, timeout))
    sem = asyncio.Semaphore(max(1, workers))

    out = []
    async with aiohttp.ClientSession(connector=connector, timeout=client_timeout) as session:
        tasks = [asyncio.create_task(set_one(session, sem, n)) for n in names]
        for t in asyncio.as_completed(tasks):
            out.append(await t)
    return out


async def delete_names(base_url, token, names, workers, timeout):
    """批量删除账号"""
    async def delete_one(session, sem, name):
        import urllib.parse
        encoded = urllib.parse.quote(name, safe="")
        url = f"{base_url}/v0/management/auth-files?name={encoded}"
        try:
            async with sem:
                async with session.delete(url, headers=mgmt_headers(token), timeout=timeout) as resp:
                    text = await resp.text()
                    data = safe_json_text(text)
                    ok = resp.status == 200 and data.get("status") == "ok"
                    return {"name": name, "deleted": ok, "error": None if ok else text[:200]}
        except Exception as e:
            return {"name": name, "deleted": False, "error": str(e)}

    connector = aiohttp.TCPConnector(limit=max(1, workers))
    client_timeout = aiohttp.ClientTimeout(total=max(1, timeout))
    sem = asyncio.Semaphore(max(1, workers))

    out = []
    async with aiohttp.ClientSession(connector=connector, timeout=client_timeout) as session:
        tasks = [asyncio.create_task(delete_one(session, sem, n)) for n in names]
        for t in asyncio.as_completed(tasks):
            out.append(await t)
    return out


# ========== API 路由 ==========

@app.route('/')
def index():
    """首页"""
    return render_template('index.html')


@app.route('/health')
def health():
    """健康检查端点"""
    return jsonify({"status": "ok", "service": "cliproxy-account-clear"}), 200


@app.route('/api/config', methods=['GET', 'POST'])
def api_config():
    """配置管理"""
    if request.method == 'GET':
        config = load_config()
        # 隐藏敏感信息
        if 'token' in config:
            config['token'] = '***' if config['token'] else ''
        return jsonify(config)
    else:
        config = request.json
        save_config(config)
        return jsonify({"status": "ok"})


@app.route('/api/accounts', methods=['GET'])
def api_accounts():
    """获取账号列表"""
    try:
        config = load_config()
        base_url = config.get('base_url', '')
        token = config.get('token', '')
        
        if not base_url or not token:
            return jsonify({"error": "请先配置 base_url 和 token"}), 400
        
        files = asyncio.run(fetch_auth_files(base_url, token))
        
        accounts = []
        for f in files:
            accounts.append({
                "name": f.get("name", ""),
                "account": f.get("account") or f.get("email", ""),
                "status": f.get("status", "unknown"),
                "disabled": f.get("disabled", False),
                "auth_index": f.get("auth_index"),
                "provider": f.get("provider"),
                "type": get_item_type(f),
            })
        
        return jsonify({"accounts": accounts, "total": len(accounts)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/check/401', methods=['POST'])
def api_check_401():
    """检测401"""
    try:
        config = load_config()
        data = request.json
        candidates = data.get('candidates', [])
        
        results = asyncio.run(probe_accounts(
            config.get('base_url'),
            config.get('token'),
            candidates,
            config.get('user_agent', DEFAULT_UA),
            config.get('chatgpt_account_id'),
            int(config.get('workers', 200)),
            int(config.get('timeout', 10)),
            int(config.get('retries', 1))
        ))
        
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/check/quota', methods=['POST'])
def api_check_quota():
    """检测额度"""
    try:
        config = load_config()
        data = request.json
        candidates = data.get('candidates', [])
        
        results = asyncio.run(check_quota_accounts(
            config.get('base_url'),
            config.get('token'),
            candidates,
            config.get('user_agent', DEFAULT_UA),
            config.get('chatgpt_account_id'),
            int(config.get('quota_workers', 150)),
            int(config.get('timeout', 10)),
            int(config.get('retries', 1)),
            int(config.get('weekly_quota_threshold', 99)),
            int(config.get('primary_quota_threshold', 99))
        ))
        
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/accounts/close', methods=['POST'])
def api_close_accounts():
    """关闭账号"""
    try:
        config = load_config()
        data = request.json
        names = data.get('names', [])
        
        results = asyncio.run(set_disabled_names(
            config.get('base_url'),
            config.get('token'),
            names,
            True,
            int(config.get('close_workers', 20)),
            int(config.get('timeout', 10))
        ))
        
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/accounts/enable', methods=['POST'])
def api_enable_accounts():
    """恢复账号"""
    try:
        config = load_config()
        data = request.json
        names = data.get('names', [])
        
        results = asyncio.run(set_disabled_names(
            config.get('base_url'),
            config.get('token'),
            names,
            False,
            int(config.get('enable_workers', 20)),
            int(config.get('timeout', 10))
        ))
        
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route('/api/accounts/delete', methods=['POST'])
def api_delete_accounts():
    """删除账号"""
    try:
        config = load_config()
        data = request.json
        names = data.get('names', [])
        
        results = asyncio.run(delete_names(
            config.get('base_url'),
            config.get('token'),
            names,
            int(config.get('delete_workers', 40)),
            int(config.get('timeout', 10))
        ))
        
        return jsonify({"results": results})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)
