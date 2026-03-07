# 故障排除指南 (Troubleshooting Guide)

本文档提供常见开发和工具问题的解决方案。

This document provides solutions for common development and tooling issues.

---

## GitHub Copilot Chat 问题

### ❌ 错误: "Chat took too long to get ready"

**完整错误信息:**
```
Chat took too long to get ready. Please ensure you are signed in to GitHub 
and that the extension GitHub.copilot-chat is installed and enabled.
```

#### 问题原因 (Root Causes)

这个错误通常由以下原因引起：

1. **未登录 GitHub 账户**
2. **GitHub Copilot 扩展未安装或未启用**
3. **网络连接问题**
4. **扩展版本冲突**
5. **VS Code 缓存问题**
6. **GitHub Copilot 订阅过期或未激活**

---

### ✅ 解决方案 (Solutions)

#### 方案 1: 检查 GitHub 登录状态

1. 打开 VS Code
2. 点击左下角的账户图标（或按 `Ctrl+Shift+P` / `Cmd+Shift+P`）
3. 确认已登录到 GitHub 账户
4. 如果未登录：
   - 点击 "Sign in to Sync Settings"
   - 选择 "Sign in with GitHub"
   - 在浏览器中完成 GitHub 授权

#### 方案 2: 安装/启用 GitHub Copilot 扩展

1. 打开 VS Code 扩展面板（`Ctrl+Shift+X` / `Cmd+Shift+X`）
2. 搜索以下扩展并确保已安装：
   - **GitHub Copilot** (必需)
   - **GitHub Copilot Chat** (必需)
3. 确保两个扩展都已启用（不是禁用状态）
4. 如果已安装但未启用，点击 "Enable" 按钮

#### 方案 3: 重新加载 VS Code

```bash
# 方法 1: 使用命令面板
Ctrl+Shift+P (Windows/Linux) 或 Cmd+Shift+P (Mac)
输入: "Developer: Reload Window"

# 方法 2: 完全重启 VS Code
关闭所有 VS Code 窗口并重新打开
```

#### 方案 4: 检查网络连接

1. 确保网络连接正常
2. 如果使用代理，配置 VS Code 代理设置：
   ```json
   // settings.json
   {
     "http.proxy": "http://your-proxy:port",
     "http.proxyStrictSSL": false
   }
   ```
3. 如果在中国大陆，可能需要配置代理以访问 GitHub 服务

#### 方案 5: 清除 VS Code 缓存

```bash
# Windows
%APPDATA%\Code\Cache
%APPDATA%\Code\CachedData

# macOS
~/Library/Application Support/Code/Cache
~/Library/Application Support/Code/CachedData

# Linux
~/.config/Code/Cache
~/.config/Code/CachedData
```

步骤：
1. 完全关闭 VS Code
2. 删除上述缓存目录
3. 重新启动 VS Code

#### 方案 6: 重新安装 GitHub Copilot 扩展

1. 卸载 "GitHub Copilot Chat" 扩展
2. 卸载 "GitHub Copilot" 扩展
3. 重启 VS Code
4. 重新安装 "GitHub Copilot" 扩展
5. 重新安装 "GitHub Copilot Chat" 扩展
6. 重启 VS Code

#### 方案 7: 验证 GitHub Copilot 订阅

1. 访问 https://github.com/settings/copilot
2. 确认 Copilot 订阅状态为激活
3. 如果是通过组织获得的访问权限，确认组织策略允许使用

#### 方案 8: 检查扩展版本兼容性

1. 确保 VS Code 更新到最新版本
2. 更新所有扩展到最新版本：
   - 打开扩展面板
   - 点击 "..." 菜单
   - 选择 "Update All Extensions"

#### 方案 9: 查看错误日志

```bash
# 打开开发者工具
Ctrl+Shift+P / Cmd+Shift+P
输入: "Developer: Toggle Developer Tools"
```

在 Console 标签页中查找与 Copilot 相关的错误信息。

#### 方案 10: 使用命令手动启动 Copilot

```bash
# 打开命令面板
Ctrl+Shift+P / Cmd+Shift+P

# 尝试以下命令：
1. "GitHub Copilot: Sign In"
2. "GitHub Copilot: Reset Auth"
3. "GitHub Copilot Chat: Open Chat"
```

---

### 🔍 高级故障排查 (Advanced Troubleshooting)

#### 检查 Copilot 服务状态

访问 GitHub 状态页面查看服务是否正常：
https://www.githubstatus.com/

#### 防火墙和企业环境

如果在企业环境中：
1. 确认防火墙允许访问 `*.github.com` 和 `*.githubusercontent.com`
2. 确认 GitHub Copilot 未被公司 IT 策略禁用
3. 联系 IT 部门获取代理配置

#### 临时解决方法

如果上述方法都不起作用：
1. 尝试使用 GitHub Copilot 网页版（如可用）
2. 使用 `GitHub Copilot` 的代码补全功能（不使用 Chat）
3. 等待几分钟后重试（可能是临时服务问题）

---

## GitHub Copilot 账号切换问题

### ❌ 问题: 修改了 Copilot 账号但仍显示旧账号

**问题描述:**
在 VS Code 中切换了 GitHub 账号，但 Copilot 仍然使用旧账号，或者显示的仍是之前的账号信息。

#### 问题原因 (Root Causes)

1. **VS Code 缓存了旧的身份验证令牌**
2. **Copilot 扩展未刷新身份验证状态**
3. **多个 GitHub 账号登录冲突**
4. **Session 存储未清理**
5. **扩展使用了缓存的凭据**

---

### ✅ 解决方案 (Solutions)

#### 方案 1: 完全登出并重新登录 (推荐)

1. **登出所有 GitHub 账号:**
   ```
   Ctrl+Shift+P / Cmd+Shift+P
   输入: "Accounts: Sign Out of All Accounts"
   确认登出
   ```

2. **重启 VS Code** (完全关闭所有窗口)

3. **重新登录:**
   - 点击左下角账户图标
   - 选择 "Sign in with GitHub to use GitHub Copilot"
   - 使用新账号登录
   - 完成浏览器中的授权

4. **验证账号:**
   - 点击左下角账户图标
   - 确认显示的是新账号名称

#### 方案 2: 重置 Copilot 身份验证

```bash
# 打开命令面板
Ctrl+Shift+P / Cmd+Shift+P

# 执行以下命令：
1. 输入: "GitHub Copilot: Sign Out"
2. 等待登出完成
3. 输入: "Developer: Reload Window"
4. 窗口重新加载后
5. 输入: "GitHub Copilot: Sign In"
6. 使用新账号登录
```

#### 方案 3: 清除 VS Code 身份验证缓存

**Windows:**
```bash
# 关闭所有 VS Code 窗口
# 删除身份验证缓存
del /f /s /q "%APPDATA%\Code\User\globalStorage\github.copilot"
del /f /s /q "%APPDATA%\Code\User\globalStorage\github.copilot-chat"

# 删除所有缓存
rmdir /s /q "%APPDATA%\Code\Cache"
rmdir /s /q "%APPDATA%\Code\CachedData"
```

**macOS:**
```bash
# 关闭所有 VS Code 窗口
# 删除身份验证缓存
rm -rf ~/Library/Application\ Support/Code/User/globalStorage/github.copilot
rm -rf ~/Library/Application\ Support/Code/User/globalStorage/github.copilot-chat

# 删除所有缓存
rm -rf ~/Library/Application\ Support/Code/Cache
rm -rf ~/Library/Application\ Support/Code/CachedData
```

**Linux:**
```bash
# 关闭所有 VS Code 窗口
# 删除身份验证缓存
rm -rf ~/.config/Code/User/globalStorage/github.copilot
rm -rf ~/.config/Code/User/globalStorage/github.copilot-chat

# 删除所有缓存
rm -rf ~/.config/Code/Cache
rm -rf ~/.config/Code/CachedData
```

删除后，重新启动 VS Code 并登录新账号。

#### 方案 4: 使用 VS Code 命令清除会话

```bash
# 打开命令面板
Ctrl+Shift+P / Cmd+Shift+P

# 依次执行：
1. "Developer: Clear Editor History"
2. "Developer: Reload Window"
```

#### 方案 5: 检查 GitHub 账号绑定

1. 访问 https://github.com/settings/applications
2. 找到 "GitHub Copilot" 和 "Visual Studio Code"
3. 点击 "Revoke" 撤销旧授权
4. 返回 VS Code 重新授权新账号

#### 方案 6: 完全重装 Copilot 扩展

1. **卸载扩展:**
   - 打开扩展面板 (`Ctrl+Shift+X`)
   - 找到 "GitHub Copilot" 和 "GitHub Copilot Chat"
   - 右键 → "Uninstall"

2. **清理残留数据:**
   - 按照方案 3 清除缓存
   - 重启 VS Code

3. **重新安装:**
   - 安装 "GitHub Copilot"
   - 安装 "GitHub Copilot Chat"
   - 使用新账号登录

4. **验证安装:**
   ```
   Ctrl+Shift+P / Cmd+Shift+P
   输入: "GitHub Copilot: Sign In"
   ```

#### 方案 7: 检查多账号冲突

如果您同时登录了多个 GitHub 账号：

1. **查看已登录账号:**
   - 点击左下角账户图标
   - 查看 "Account" 部分列出的所有账号

2. **移除不需要的账号:**
   - 点击账号旁的 "Sign Out"
   - 只保留要使用的账号

3. **设置 Copilot 使用的账号:**
   ```
   Ctrl+Shift+P / Cmd+Shift+P
   输入: "GitHub Copilot: Select Account"
   选择正确的账号
   ```

---

### 🔍 验证账号切换成功

完成上述步骤后，验证账号是否切换成功：

#### 步骤 1: 检查 VS Code 账号
- 点击左下角账户图标
- 确认显示的是新账号名称和头像

#### 步骤 2: 检查 Copilot 状态
```
Ctrl+Shift+P / Cmd+Shift+P
输入: "GitHub Copilot: Check Status"
```
查看输出中显示的用户信息是否为新账号。

#### 步骤 3: 测试 Copilot 功能
1. 创建一个新文件（如 `test.py`）
2. 输入注释：`# function to calculate sum of two numbers`
3. 按 Enter，查看 Copilot 是否提供建议
4. 如果正常工作，说明账号切换成功

#### 步骤 4: 检查订阅状态
- 访问 https://github.com/settings/copilot
- 使用新账号登录
- 确认显示的是您的新账号，且订阅状态正常

---

### 💡 最佳实践

为避免将来出现账号切换问题：

1. **切换账号前先登出:**
   - 不要直接在已登录状态下切换账号
   - 先完全登出，再登录新账号

2. **定期清理缓存:**
   - 每次切换账号后，清理一次 VS Code 缓存
   - 可以避免身份验证冲突

3. **使用单一账号:**
   - 如非必要，避免在同一 VS Code 实例中使用多个 GitHub 账号
   - 可以使用不同的 VS Code 配置文件（Profiles）隔离账号

4. **完全重启:**
   - 切换账号后，完全关闭所有 VS Code 窗口
   - 等待几秒后再重新打开

---

### ⚠️ 特殊情况

#### 企业账号 vs 个人账号

如果您在企业账号和个人账号之间切换：

1. **企业账号可能有特殊策略:**
   - 某些企业配置可能会持久化
   - 联系 IT 管理员确认策略设置

2. **订阅类型不同:**
   - 确认新账号有 Copilot 访问权限
   - 企业账号需要组织管理员授权

3. **使用 VS Code Profiles:**
   ```
   Ctrl+Shift+P / Cmd+Shift+P
   输入: "Preferences: Create Profile"
   为不同账号创建独立的配置文件
   ```

---

## 其他常见问题 (Other Common Issues)

### 后端问题 (Backend Issues)

#### 数据库连接失败

```bash
# 检查 MySQL 服务是否运行
# Windows
net start MySQL

# Linux/Mac
sudo systemctl start mysql
# 或
sudo service mysql start

# 检查 .env 配置
DB_HOST=localhost
DB_PORT=3306
DB_USER=your_username
DB_PASSWORD=your_password
DB_NAME=ad_caregiver
```

#### 依赖安装问题

```bash
# 使用国内镜像加速
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 前端问题 (Frontend Issues)

#### npm 安装缓慢

```bash
# 使用国内镜像
npm config set registry https://registry.npmmirror.com
npm install
```

#### 端口被占用

```bash
# 查找占用端口的进程
# Windows
netstat -ano | findstr :5173
taskkill /F /PID <PID>

# Linux/Mac
lsof -i :5173
kill -9 <PID>
```

---

## 获取帮助 (Getting Help)

如果上述解决方案都无法解决您的问题：

1. 在项目仓库创建 Issue: https://github.com/bbd66/AD_caregiver/issues
2. 提供以下信息：
   - 操作系统和版本
   - VS Code 版本
   - GitHub Copilot 扩展版本
   - 详细错误信息
   - 已尝试的解决方案

---

## 有用的链接 (Useful Links)

- [GitHub Copilot 官方文档](https://docs.github.com/en/copilot)
- [VS Code 官方文档](https://code.visualstudio.com/docs)
- [GitHub Copilot 社区讨论](https://github.com/community/community/discussions/categories/copilot)
- [GitHub 状态页面](https://www.githubstatus.com/)
