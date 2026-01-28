# 电商AI工作流环境配置手册（Windows版）

## 📋 文档说明

本手册将指导您完成AI工作流培训前的环境准备工作，包括：
- Docker Desktop 安装
- n8n 工作流平台部署
- DeerAPI 账号配置

**预计完成时间**：30-60分钟
**适用系统**：Windows 10/11

---

## 🔍 开始前的准备

### 系统要求检查

- 操作系统：Windows 10 专业版/企业版/教育版（64位）或 Windows 11
- 内存：至少 4GB RAM（推荐 8GB 及以上）
- 硬盘空间：至少 10GB 可用空间
- 需要开启虚拟化功能（BIOS中的 Virtualization Technology）

### 需要准备的信息
- [ ] 一个常用的电子邮箱（用于注册账号）
- [ ] DeerAPI 网站账号（需提前注册并购买API节点和算力）
- [ ] 稳定的网络连接

---

## 第一步：安装 Docker Desktop

Docker 是运行 n8n 的基础环境。

### 1.1 下载 Docker Desktop

1. 打开浏览器，访问 Docker 官网：https://www.docker.com/products/docker-desktop
2. 点击 "Download for Windows" 按钮
3. 下载完成后，找到下载的 `Docker Desktop Installer.exe` 文件

### 1.2 安装 Docker Desktop

1. 双击运行 `Docker Desktop Installer.exe`
2. 在安装向导中：
   - 勾选 "Use WSL 2 instead of Hyper-V"（推荐）
   - 勾选 "Add shortcut to desktop"
3. 点击 "OK" 开始安装
4. 安装完成后，点击 "Close and restart" 重启电脑

### 1.3 启动和配置 Docker

1. 重启后，Docker Desktop 会自动启动（如果没有，从桌面或开始菜单启动）
2. 首次启动会显示服务协议，点击 "Accept" 接受
3. 可能会提示安装 WSL 2，如果出现：
   - 点击提示中的链接下载 WSL 2 更新包
   - 安装完成后重启 Docker Desktop
4. 等待 Docker 引擎启动（任务栏图标变为绿色）

### 1.4 验证安装

1. 按 `Win + R` 键，输入 `cmd`，按回车打开命令提示符
2. 输入以下命令并按回车：
   ```
   docker --version
   ```
3. 如果显示版本号（如 `Docker version 24.0.x`），说明安装成功

**常见问题**：
- 如果提示"虚拟化未启用"，需要进入 BIOS 开启 Virtualization Technology
- 如果 Docker 无法启动，检查 Windows 更新是否完成

---

## 第二步：部署 n8n 工作流平台

n8n 是一个强大的工作流自动化工具，参照n8n部署文档，将使用 Docker 来运行它。


---

## 第三步：配置 DeerAPI

DeerAPI 是提供 AI 模型调用服务的平台，您需要在培训前完成账号注册和购买。

### 3.1 注册 DeerAPI 账号

1. 打开浏览器，访问 DeerAPI 官网：https://www.deerapi.com
2. 点击右上角"注册"或"登录"按钮
3. 使用邮箱注册账号：
   - 输入您的邮箱地址
   - 设置登录密码
   - 完成邮箱验证
4. 登录到 DeerAPI 控制台

### 3.2 购买 API 节点和算力

**重要提示**：请根据培训通知中的推荐配置进行购买，或咨询培训讲师。

1. 登录后，进入"产品购买"或"套餐选择"页面
2. 选择适合的套餐：
   - **API 节点**：用于调用 AI 模型的接口权限
   - **算力包**：用于支付 AI 模型调用的费用
3. 根据您的业务需求选择套餐规格
4. 完成支付流程

### 3.3 获取 API 密钥

购买完成后，需要获取 API 密钥用于 n8n 工作流中：

1. 在 DeerAPI 控制台中，找到"API 管理"或"密钥管理"页面
2. 点击"创建新密钥"或"生成 API Key"
3. 复制生成的 API 密钥（通常是一串长字符串）
4. **重要**：将 API 密钥保存到安全的地方，不要泄露给他人

**示例格式**：
```
sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 3.4 在 n8n 中配置 DeerAPI

1. 打开浏览器，访问 `http://localhost:5678`
2. 登录您的 n8n 账号
3. 在培训课程中，讲师会指导您如何：
   - 安装 DeerAPI 相关的自定义节点
   - 配置 API 密钥
   - 测试 API 连接是否正常

**注意**：具体的节点安装和配置步骤会在培训课程中详细讲解，这里只需要确保您已经：
- ✅ 注册了 DeerAPI 账号
- ✅ 购买了 API 节点和算力
- ✅ 获取并保存了 API 密钥

---

## 第四步：环境验证清单

在参加培训前，请确认以下所有项目都已完成：

### ✅ Docker Desktop 检查

- [ ] Docker Desktop 已安装并能正常启动
- [ ] 任务栏显示 Docker 图标
- [ ] 运行 `docker --version` 命令能显示版本号

### ✅ n8n 平台检查

- [ ] n8n 容器已创建并正在运行
- [ ] 运行 `docker ps` 能看到 n8n 容器状态为 "Up"
- [ ] 浏览器访问 `http://localhost:5678` 能打开 n8n 界面
- [ ] 已创建 n8n 账号并能成功登录

### ✅ DeerAPI 检查

- [ ] 已注册 DeerAPI 账号
- [ ] 已购买 API 节点和算力
- [ ] 已获取并保存 API 密钥
- [ ] API 密钥格式正确（通常以 `sk-` 开头）

### ✅ 网络连接检查

- [ ] 电脑能正常访问互联网
- [ ] 浏览器能打开 DeerAPI 官网
- [ ] Docker 能正常拉取镜像（如果之前成功安装 n8n，说明网络正常）

---

## 常见问题排查

### Q1: Docker Desktop 无法启动

- 检查是否开启了虚拟化功能（BIOS 设置）
- 确认 Windows 版本是专业版/企业版/教育版
- 尝试安装 WSL 2 更新包
- 重启电脑后再试

### Q2: n8n 容器无法启动

1. 检查 Docker Desktop 是否正在运行
2. 检查端口 5678 是否被其他程序占用：
   - 在命令提示符运行 `netstat -ano | findstr 5678`
3. 查看容器日志：`docker logs n8n`
4. 尝试重启容器：`docker restart n8n`

### Q3: 无法访问 n8n 界面

1. 确认 n8n 容器正在运行：`docker ps`
2. 检查浏览器地址是否正确：`http://localhost:5678`（注意是 http 不是 https）
3. 尝试清除浏览器缓存或使用无痕模式
4. 尝试使用其他浏览器（Chrome 或 Edge）

### Q4: Docker 命令提示"权限不足"

- 以管理员身份运行命令提示符
- 确保当前用户在 "docker-users" 组中

### Q5: 忘记 n8n 登录密码

如果忘记了 n8n 的登录密码，可以重置：

1. 停止并删除现有容器：
   ```
   docker stop n8n
   docker rm n8n
   ```
2. 重新创建容器（使用第二步中的命令）
3. 重新访问 `http://localhost:5678` 并创建新账号

**注意**：这会清除之前创建的工作流，但 `n8n_data` 文件夹中的数据仍然保留。

### Q6: DeerAPI 购买相关问题

- 如果不确定购买哪个套餐，请咨询培训讲师
- 如果支付遇到问题，请联系 DeerAPI 客服
- 保存好购买凭证和 API 密钥

---

## 技术支持

如果在环境配置过程中遇到无法解决的问题，请：

1. **记录错误信息**：截图或复制完整的错误提示
2. **记录操作步骤**：说明您执行了哪些操作
3. **联系培训讲师**：通过培训通知中提供的联系方式获取帮助

**培训前准备建议**：
- 提前 1-2 天完成环境配置
- 遇到问题及时联系讲师，不要等到培训当天
- 确保所有验证清单项目都已完成

---

## 附录：Windows 系统信息查看方法

1. 按 `Win + R`，输入 `msinfo32`，按回车
2. 查看"系统摘要"中的信息：
   - 操作系统名称和版本
   - 系统类型（64位/32位）
   - 已安装的物理内存（RAM）

---

**文档版本**：v1.0 (Windows专用版)
**最后更新**：2026-01-12
**适用培训**：电商 AI 工作流培训

祝您配置顺利！期待在培训中见到您。

