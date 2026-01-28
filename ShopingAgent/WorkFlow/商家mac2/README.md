# 商家培训资料包（Mac 版）

## 📦 资料包说明

本资料包包含商家培训所需的所有文档和工具，专为 **Mac 用户**定制。

**系统要求**：macOS 10.15 (Catalina) 或更高版本

---

## ⚠️ 新手必读

如果您是第一次使用命令行（终端），请先阅读下方的 [📖 命令行快速入门](#命令行快速入门) 章节。

这将帮助您理解后续步骤中的命令操作，只需 2-3 分钟。

---

## 📂 文件清单

### 核心文档
1. **环境检查清单-Mac版.md / .html** - 环境验证清单（Mac 专用）
2. **DeerAPI购买配置指南.md / .html** - DeerAPI 购买和配置教程
3. **CherryStudio配置说明-Mac版.md / .html** - Cherry Studio 配置指南（Mac 专用）

### 安装脚本
1. **install-docker.sh** - Docker Desktop 安装脚本（Mac 版）
2. **n8n-install-mac.sh** - n8n 一键安装脚本（Mac 版）
3. **install-cherry-studio.sh** - Cherry Studio 安装脚本（Mac 版）
4. **open-checklist.command** - 打开检查清单（双击运行）

---

## 📖 命令行快速入门

本资料包的安装过程需要使用 Mac 的"终端"（Terminal）来运行命令。如果您不熟悉终端，请阅读本节。

### 什么是终端？

终端是 Mac 系统自带的一个程序，可以通过输入命令来操作电脑。终端窗口通常是白色或黑色背景。

### 如何打开终端？

**最简单的方法**：
1. 按键盘上的 **Command (⌘) + 空格键**
2. 在弹出的搜索框中输入：**Terminal** 或 **终端**
3. 按回车键打开

**其他方法**：
- 在"应用程序" → "实用工具"中找到"终端"
- 在程序坞（Dock）中添加终端图标，方便快速打开

### 如何使用终端？

#### 1. 输入命令
- 在终端窗口中，会看到一个闪烁的光标（通常显示为 `用户名@MacBook ~ %`）
- 直接输入命令，或使用 **Command+V** 粘贴命令
- 例如：`cd ~/Downloads/商家mac`

#### 2. 执行命令
- 输入完命令后，按键盘上的 **回车键（Return）**
- 命令就会立即执行

#### 3. 查看结果
- 命令执行后，会在下方显示结果
- 如果成功，通常会显示成功信息或直接返回到命令提示符
- 如果失败，会显示错误信息（红色文字）

### 示例演示

假设要运行 `cd ~/Downloads/商家mac` 命令：

```
第1步：打开终端（Command + 空格，输入 Terminal）
第2步：在终端中输入：cd ~/Downloads/商家mac
第3步：按回车键
第4步：如果成功，光标会移到下一行，没有错误提示
```

### 常见问题

**Q：我找不到终端怎么办？**
A：按 Command + 空格键，输入"Terminal"或"终端"，一定能找到。

**Q：输入命令后没有反应？**
A：确保输入完命令后按了回车键（Return）。

**Q：可以复制粘贴命令吗？**
A：可以！使用 Command+C 复制，Command+V 粘贴到终端。

**Q：显示"command not found"怎么办？**
A：可能是命令输入错误，或者软件未安装。请仔细检查命令拼写。

**Q：需要输入密码吗？**
A：某些命令（如安装软件）可能需要输入您的 Mac 登录密码。输入时不会显示字符，这是正常的，输入完按回车即可。

---

## 🚀 使用流程

### 第零步：安装 Docker Desktop（10-20分钟）

Docker Desktop 是运行 n8n 的必需软件。

**方式一：使用安装脚本（推荐）**

1. **打开终端**：
   - 按 Command + 空格键
   - 输入"Terminal"并打开

2. **进入资料包目录**：
   ```bash
   cd ~/Downloads/商家mac
   # 或者您存放资料包的实际路径
   ```

   💡 **说明**：`cd` 是"change directory"的缩写，用于切换到指定的文件夹。`~/Downloads/商家mac` 表示您下载的资料包所在位置。

3. **给脚本添加执行权限**：
   ```bash
   chmod +x install-docker.sh
   chmod +x n8n-install-mac.sh
   chmod +x install-cherry-studio.sh
   chmod +x open-checklist.command
   ```

4. **运行 Docker 安装脚本**：
   ```bash
   ./install-docker.sh
   ```

5. **按照脚本提示操作**：
   - 选择安装方式（Homebrew 或手动下载）
   - 如果选择 Homebrew，可能需要输入密码
   - 等待下载和安装完成
   - 启动 Docker Desktop 并同意服务条款
   - 等待 Docker 完全启动

**方式二：手动安装**

1. **下载 Docker Desktop**：
   - 访问：https://www.docker.com/products/docker-desktop
   - 点击"Download for Mac"
   - 根据您的芯片类型选择：
     - Apple Silicon (M1/M2/M3)：选择 "Mac with Apple chip"
     - Intel 芯片：选择 "Mac with Intel chip"

2. **安装 Docker Desktop**：
   - 双击下载的 Docker.dmg 文件
   - 将 Docker 图标拖到"应用程序"文件夹

3. **启动 Docker Desktop**：
   - 在"应用程序"中找到 Docker
   - 双击启动
   - 首次启动需要输入密码授权
   - 同意服务条款
   - 等待顶部菜单栏的 Docker 图标显示正常

---

### 第一步：安装 n8n 工作流平台（5-10分钟）

**前提条件**：Docker Desktop 已安装并运行

**安装步骤**：

1. **确认 Docker 正在运行**：
   - 查看顶部菜单栏是否有 Docker 图标（鲸鱼）
   - 图标应该显示正常，不闪烁

2. **运行 n8n 安装脚本**：
   ```bash
   ./n8n-install-mac.sh
   ```

3. **等待安装完成**，然后访问 http://localhost:5678

4. **创建 n8n 账号**并登录

---

### 第二步：购买和配置 DeerAPI（15-20分钟）

1. **阅读购买指南**：
   - 双击打开 `DeerAPI购买配置指南.html`
   - 或在终端运行：`open DeerAPI购买配置指南.html`

2. **注册 DeerAPI 账号**：
   - 访问 https://www.deerapi.com
   - 完成注册和实名认证

3. **购买 API 节点**：
   - 选择需要的 AI 模型（如 Claude、GPT）
   - 充值算力包或余额（建议至少 50 元）

4. **获取 API 密钥**：
   - 在控制台创建 API 密钥
   - 妥善保存密钥

5. **在 n8n 中配置 DeerAPI**：
   - 创建新工作流
   - 添加 HTTP Request 节点
   - 填入 DeerAPI 端点和密钥

---

### 第三步：安装 Cherry Studio（5-10分钟，可选）

Cherry Studio 是一个 AI 对话客户端，可以方便地测试 DeerAPI 连接。

**安装步骤**：

1. **运行安装脚本**：
   ```bash
   ./install-cherry-studio.sh
   ```

2. **选择下载方式**：
   - 自动下载（推荐）
   - 手动下载

3. **等待安装完成**

4. **首次打开可能需要授权**：
   - 打开"系统偏好设置" → "安全性与隐私"
   - 点击"仍要打开"

---

### 第四步：配置 Cherry Studio（10-15分钟，可选）

1. **打开 Cherry Studio**

2. **进入设置**：
   - 点击左下角的设置图标
   - 或按 Command + ,

3. **添加 DeerAPI 提供商**：
   - 点击"模型提供商"
   - 点击"添加提供商"
   - 选择"自定义 OpenAI 兼容"

4. **填写配置信息**：
   - 名称：DeerAPI
   - API 端点：https://api.deerapi.com/v1
   - API 密钥：您的 DeerAPI 密钥

5. **测试连接**：
   - 点击"测试连接"按钮
   - 确认连接成功

6. **开始使用**：
   - 创建新对话
   - 选择 DeerAPI 提供的模型
   - 开始对话

---

### 第五步：环境检查（15-30分钟）

完成所有安装后，使用环境检查清单验证配置：

1. **打开检查清单**：
   - 双击 `open-checklist.command`
   - 或在终端运行：`open 环境检查清单-Mac版.html`

2. **逐项检查**：
   - 按照清单顺序检查每一项
   - 在 Markdown 文件中标记完成状态（`[x]`）
   - 或打印后用笔打勾

3. **处理失败项**：
   - 查看"失败处理"部分的解决方案
   - 参考相关文档排查问题

4. **确认完成**：
   - 所有必需项都通过
   - 填写检查结果汇总

---

## 📖 文档说明

### 环境检查清单-Mac版
- **用途**：验证所有环境是否正确安装配置
- **特点**：
  - 详细的终端操作指南（Mac 专用）
  - 使用 `grep` 而不是 `findstr`
  - 使用 `lsof` 检查端口
  - 无 WSL2 相关检查
  - Docker Desktop for Mac 特定说明

### DeerAPI购买配置指南
- **用途**：指导购买和配置 DeerAPI 服务
- **内容**：注册、购买、充值、获取密钥、配置使用
- **注意**：此文档与平台无关，Mac 和 Windows 通用

### CherryStudio配置说明-Mac版
- **用途**：指导安装和配置 Cherry Studio（Mac 版）
- **特点**：
  - Mac 专用安装步骤
  - 使用 Command 键而不是 Ctrl 键
  - Mac 安全设置说明
  - .dmg 安装包说明

---

## 🛠️ 脚本说明

### install-docker.sh
- **功能**：安装 Docker Desktop for Mac
- **特点**：
  - 支持两种安装方式：Homebrew 自动安装或手动下载安装
  - 自动检测芯片类型（Intel / Apple Silicon）
  - 检查 Homebrew 是否安装，如未安装可选择安装
  - 引导用户启动 Docker Desktop 并同意服务条款
  - 自动验证 Docker 是否正常运行
- **注意**：
  - 使用 Homebrew 安装时可能需要输入密码
  - 下载大小约 500MB-1GB，需要良好的网络连接
  - 首次启动 Docker Desktop 需要用户手动同意服务条款

### n8n-install-mac.sh
- **功能**：一键安装 n8n 工作流平台
- **前提条件**：Docker Desktop 已安装并运行
- **检查项**：
  - Docker Desktop 是否安装
  - Docker 是否运行
  - 是否已存在 n8n 容器
- **操作**：
  - 创建数据目录 ~/.n8n
  - 创建并启动 n8n 容器
  - 映射端口 5678

### install-cherry-studio.sh
- **功能**：安装 Cherry Studio
- **特点**：
  - 自动检测芯片类型（Intel / Apple Silicon）
  - 支持自动下载和手动下载
  - 自动挂载 .dmg 并复制到应用程序文件夹
- **注意**：首次运行需要在"安全性与隐私"中授权

### open-checklist.command
- **功能**：在浏览器中打开环境检查清单
- **使用**：双击即可运行
- **注意**：首次运行可能需要授权执行权限

---

## ⚠️ 重要提示

### 关于脚本执行权限

Mac 的安全机制要求脚本必须有执行权限才能运行。

**添加执行权限的方法**：

```bash
# 进入资料包目录
cd ~/Downloads/商家mac

# 给所有脚本添加执行权限
chmod +x *.sh *.command
```

### 关于 Gatekeeper 安全提示

首次运行脚本或应用时，Mac 可能会提示"无法打开，因为无法验证开发者"。

**解决方法**：

1. 打开"系统偏好设置"
2. 进入"安全性与隐私"
3. 在"通用"标签页中，点击"仍要打开"

或者使用命令行：

```bash
# 允许运行特定脚本
xattr -d com.apple.quarantine n8n-install-mac.sh
```

### 关于 Docker Desktop

- **系统要求**：macOS 10.15 或更高
- **芯片支持**：Intel 和 Apple Silicon (M1/M2/M3) 都支持
- **资源配置**：建议分配至少 4GB 内存和 2 个 CPU 核心

---

## ❓ 常见问题

### Q1：如何打开终端？
**A**：按 Command + 空格键，输入"Terminal"，按回车。

### Q2：脚本提示"Permission denied"？
**A**：需要添加执行权限，运行：`chmod +x 脚本名.sh`

### Q3：Docker Desktop 无法启动？
**A**：
- 检查 macOS 版本是否为 10.15 或更高
- 检查是否有足够的磁盘空间和内存
- 尝试重启 Mac

### Q4：n8n 无法访问？
**A**：
- 确认 Docker 容器正在运行：`docker ps`
- 检查端口是否被占用：`lsof -i :5678`
- 查看容器日志：`docker logs n8n`

### Q5：Cherry Studio 无法打开？
**A**：
- 在"系统偏好设置" → "安全性与隐私"中点击"仍要打开"
- 或运行：`xattr -d com.apple.quarantine "/Applications/Cherry Studio.app"`

---

## 📞 获取帮助

如果遇到问题：

1. **查看文档**：
   - 环境检查清单中的"常见问题处理"部分
   - 各个配置文档的故障排查章节

2. **查看日志**：
   - Docker 日志：`docker logs n8n`
   - 系统日志：打开"控制台"应用查看

3. **联系支持**：
   - 培训讲师
   - DeerAPI 官方客服
   - n8n 社区论坛

---

## 📝 版本信息

- **版本**：v1.0 (Mac)
- **创建日期**：2026-01-16
- **适用系统**：macOS 10.15 或更高版本
- **适用培训**：电商 AI 工作流培训

---

## 🎯 下一步

完成所有安装和配置后：

1. ✅ 使用环境检查清单验证配置
2. ✅ 确保所有必需项都通过
3. ✅ 准备参加培训课程
4. ✅ 开始构建您的 AI 工作流！

祝您学习愉快！🎉
