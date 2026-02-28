// 全局状态
let allAccounts = [];
let filteredAccounts = [];
let config = {};

// 初始化
document.addEventListener('DOMContentLoaded', () => {
    loadConfig();
});

// ========== 配置管理 ==========

async function loadConfig() {
    try {
        const response = await fetch('/api/config');
        config = await response.json();
        updateConfigForm();
    } catch (error) {
        showError('加载配置失败: ' + error.message);
    }
}

function updateConfigForm() {
    if (config.base_url) document.getElementById('configBaseUrl').value = config.base_url;
    if (config.workers) document.getElementById('configWorkers').value = config.workers;
    if (config.quota_workers) document.getElementById('configQuotaWorkers').value = config.quota_workers;
    if (config.weekly_quota_threshold) document.getElementById('configWeeklyThreshold').value = config.weekly_quota_threshold;
    if (config.primary_quota_threshold) document.getElementById('configPrimaryThreshold').value = config.primary_quota_threshold;
}

function showConfigModal() {
    document.getElementById('configModal').classList.add('active');
}

function closeConfigModal() {
    document.getElementById('configModal').classList.remove('active');
}

async function saveConfig() {
    const newConfig = {
        base_url: document.getElementById('configBaseUrl').value,
        token: document.getElementById('configToken').value || config.token,
        workers: parseInt(document.getElementById('configWorkers').value),
        quota_workers: parseInt(document.getElementById('configQuotaWorkers').value),
        weekly_quota_threshold: parseInt(document.getElementById('configWeeklyThreshold').value),
        primary_quota_threshold: parseInt(document.getElementById('configPrimaryThreshold').value),
    };

    try {
        showLoading('保存配置中...');
        const response = await fetch('/api/config', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(newConfig)
        });
        
        if (!response.ok) throw new Error('保存失败');
        
        config = newConfig;
        closeConfigModal();
        showSuccess('配置保存成功');
    } catch (error) {
        showError('保存配置失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

// ========== 账号管理 ==========

async function loadAccounts() {
    try {
        showLoading('加载账号列表中...');
        updateStatus('正在从服务器加载账号...');
        
        const response = await fetch('/api/accounts');
        const data = await response.json();
        
        if (data.error) {
            throw new Error(data.error);
        }
        
        allAccounts = data.accounts.map(acc => ({
            ...acc,
            selected: false,
            invalid_401: false,
            invalid_quota: false,
            used_percent: null,
            check_error: null
        }));
        
        filterAccounts();
        updateStatus(`加载完成: 总共 ${allAccounts.length} 个账号`);
        showSuccess(`成功加载 ${allAccounts.length} 个账号`);
    } catch (error) {
        showError('加载账号失败: ' + error.message);
        updateStatus('加载失败');
    } finally {
        hideLoading();
    }
}

function filterAccounts() {
    const searchText = document.getElementById('searchInput').value.toLowerCase();
    const statusFilter = document.getElementById('statusFilter').value;
    
    filteredAccounts = allAccounts.filter(acc => {
        // 文本过滤
        if (searchText) {
            const searchable = `${acc.name} ${acc.account}`.toLowerCase();
            if (!searchable.includes(searchText)) return false;
        }
        
        // 状态过滤
        if (statusFilter !== 'all') {
            if (statusFilter === 'active' && acc.status !== 'active') return false;
            if (statusFilter === 'error' && acc.status !== 'error') return false;
            if (statusFilter === 'disabled' && !acc.disabled) return false;
            if (statusFilter === '401' && !acc.invalid_401) return false;
            if (statusFilter === 'quota' && !acc.invalid_quota) return false;
        }
        
        return true;
    });
    
    renderAccounts();
    updateStats();
}

function renderAccounts() {
    const tbody = document.getElementById('accountsTableBody');
    
    if (filteredAccounts.length === 0) {
        tbody.innerHTML = `
            <tr class="empty-state">
                <td colspan="6">
                    <div class="empty-content">
                        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor">
                            <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/>
                            <circle cx="12" cy="7" r="4"/>
                        </svg>
                        <p>没有符合条件的账号</p>
                        <p class="empty-hint">尝试调整过滤条件</p>
                    </div>
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = filteredAccounts.map((acc, index) => `
        <tr>
            <td>
                <input type="checkbox" ${acc.selected ? 'checked' : ''} 
                       onchange="toggleAccount(${index})">
            </td>
            <td>${escapeHtml(acc.name)}</td>
            <td>${escapeHtml(acc.account)}</td>
            <td>${renderStatus(acc)}</td>
            <td>${renderQuota(acc)}</td>
            <td>${escapeHtml(acc.check_error || '')}</td>
        </tr>
    `).join('');
}

function renderStatus(acc) {
    if (acc.invalid_401) {
        return '<span class="status-badge status-401">401失效</span>';
    }
    if (acc.invalid_quota) {
        return '<span class="status-badge status-quota">无额度</span>';
    }
    if (acc.disabled) {
        return '<span class="status-badge status-disabled">已关闭</span>';
    }
    if (acc.status === 'active') {
        return '<span class="status-badge status-active">活跃</span>';
    }
    if (acc.status === 'error') {
        return '<span class="status-badge status-error">错误</span>';
    }
    return '<span class="status-badge">未知</span>';
}

function renderQuota(acc) {
    if (acc.used_percent !== null) {
        const weekly = acc.individual_used_percent !== null ? `周:${acc.individual_used_percent}%` : '';
        const primary = acc.primary_used_percent !== null ? `5h:${acc.primary_used_percent}%` : '';
        const parts = [weekly, primary].filter(p => p);
        return `${acc.used_percent}% ${parts.length ? '(' + parts.join(' ') + ')' : ''}`;
    }
    return '-';
}

function toggleAccount(index) {
    filteredAccounts[index].selected = !filteredAccounts[index].selected;
    updateStats();
}

function toggleSelectAll() {
    const checked = document.getElementById('selectAll').checked;
    filteredAccounts.forEach(acc => acc.selected = checked);
    renderAccounts();
    updateStats();
}

function updateStats() {
    document.getElementById('totalCount').textContent = allAccounts.length;
    document.getElementById('selectedCount').textContent = allAccounts.filter(a => a.selected).length;
    document.getElementById('displayCount').textContent = filteredAccounts.length;
}

// ========== 检测功能 ==========

async function checkAll401() {
    if (allAccounts.length === 0) {
        showError('请先加载账号列表');
        return;
    }
    
    const candidates = allAccounts.filter(acc => acc.auth_index);
    if (candidates.length === 0) {
        showError('没有可检测的账号');
        return;
    }
    
    try {
        showLoading(`检测401中... (${candidates.length}个账号)`);
        updateStatus(`正在检测401状态...`);
        
        const response = await fetch('/api/check/401', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ candidates })
        });
        
        const data = await response.json();
        if (data.error) throw new Error(data.error);
        
        // 更新结果
        const resultMap = {};
        data.results.forEach(r => resultMap[r.name] = r);
        
        allAccounts.forEach(acc => {
            const result = resultMap[acc.name];
            if (result) {
                acc.invalid_401 = result.invalid_401;
                acc.check_error = result.error;
            }
        });
        
        const invalid = data.results.filter(r => r.invalid_401).length;
        filterAccounts();
        updateStatus(`401检测完成: 失效 ${invalid} 个`);
        showSuccess(`检测完成: 发现 ${invalid} 个401失效账号`);
    } catch (error) {
        showError('401检测失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function checkAllQuota() {
    if (allAccounts.length === 0) {
        showError('请先加载账号列表');
        return;
    }
    
    const candidates = allAccounts.filter(acc => 
        acc.auth_index && !acc.disabled && ['active', 'unknown'].includes(acc.status)
    );
    
    if (candidates.length === 0) {
        showError('没有可检测的账号（仅检测活跃/未知且未关闭的账号）');
        return;
    }
    
    try {
        showLoading(`检测额度中... (${candidates.length}个账号)`);
        updateStatus(`正在检测额度状态...`);
        
        const response = await fetch('/api/check/quota', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ candidates })
        });
        
        const data = await response.json();
        if (data.error) throw new Error(data.error);
        
        // 更新结果
        const resultMap = {};
        data.results.forEach(r => resultMap[r.name] = r);
        
        allAccounts.forEach(acc => {
            const result = resultMap[acc.name];
            if (result) {
                acc.invalid_quota = result.invalid_quota;
                acc.used_percent = result.used_percent;
                acc.primary_used_percent = result.primary_used_percent;
                acc.individual_used_percent = result.individual_used_percent;
                acc.quota_source = result.quota_source;
                acc.check_error = result.error;
            }
        });
        
        const invalid = data.results.filter(r => r.invalid_quota).length;
        filterAccounts();
        updateStatus(`额度检测完成: 无额度 ${invalid} 个`);
        showSuccess(`检测完成: 发现 ${invalid} 个无额度账号`);
    } catch (error) {
        showError('额度检测失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function checkBoth() {
    await checkAll401();
    await checkAllQuota();
}

// ========== 账号操作 ==========

async function closeSelected() {
    const selected = allAccounts.filter(a => a.selected);
    if (selected.length === 0) {
        showError('请先选择要关闭的账号');
        return;
    }
    
    if (!confirm(`确定要关闭选中的 ${selected.length} 个账号吗？`)) {
        return;
    }
    
    try {
        showLoading(`关闭账号中... (${selected.length}个)`);
        const names = selected.map(a => a.name);
        
        const response = await fetch('/api/accounts/close', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ names })
        });
        
        const data = await response.json();
        if (data.error) throw new Error(data.error);
        
        const success = data.results.filter(r => r.updated).length;
        showSuccess(`成功关闭 ${success} 个账号`);
        await loadAccounts();
    } catch (error) {
        showError('关闭账号失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function enableSelected() {
    const selected = allAccounts.filter(a => a.selected);
    if (selected.length === 0) {
        showError('请先选择要恢复的账号');
        return;
    }
    
    if (!confirm(`确定要恢复选中的 ${selected.length} 个账号吗？`)) {
        return;
    }
    
    try {
        showLoading(`恢复账号中... (${selected.length}个)`);
        const names = selected.map(a => a.name);
        
        const response = await fetch('/api/accounts/enable', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ names })
        });
        
        const data = await response.json();
        if (data.error) throw new Error(data.error);
        
        const success = data.results.filter(r => r.updated).length;
        showSuccess(`成功恢复 ${success} 个账号`);
        await loadAccounts();
    } catch (error) {
        showError('恢复账号失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

async function deleteSelected() {
    const selected = allAccounts.filter(a => a.selected);
    if (selected.length === 0) {
        showError('请先选择要删除的账号');
        return;
    }
    
    if (!confirm(`⚠️ 警告：确定要永久删除选中的 ${selected.length} 个账号吗？\n\n此操作不可恢复！`)) {
        return;
    }
    
    try {
        showLoading(`删除账号中... (${selected.length}个)`);
        const names = selected.map(a => a.name);
        
        const response = await fetch('/api/accounts/delete', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ names })
        });
        
        const data = await response.json();
        if (data.error) throw new Error(data.error);
        
        const success = data.results.filter(r => r.deleted).length;
        showSuccess(`成功删除 ${success} 个账号`);
        await loadAccounts();
    } catch (error) {
        showError('删除账号失败: ' + error.message);
    } finally {
        hideLoading();
    }
}

// ========== UI 辅助函数 ==========

function showLoading(text = '加载中...') {
    document.getElementById('loadingText').textContent = text;
    document.getElementById('loadingOverlay').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loadingOverlay').style.display = 'none';
}

function updateStatus(message) {
    document.getElementById('statusMessage').textContent = message;
}

function showSuccess(message) {
    // 简单的成功提示，可以替换为更好的通知组件
    console.log('✓', message);
}

function showError(message) {
    alert('错误: ' + message);
    console.error('✗', message);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text || '';
    return div.innerHTML;
}
