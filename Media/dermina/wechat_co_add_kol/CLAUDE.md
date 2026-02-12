# 企业微信加 KOL 自动化机器人

## 项目简介

基于 pyautogui + 大模型视觉的企业微信自动化工具。

## 项目拆分

本项目分为两部分：

| 部分 | 功能 | 技术方案 | 状态 |
|------|------|---------|------|
| **Part 1** | 加好友、建群、发资料 | pyautogui + 视觉大模型 | 开发中 |
| **Part 2** | 客服对话 | 企业微信 API 回调 | 待定 |

**为什么拆分**：
- Part 1 的操作（加好友、建群）没有 API，只能操控 GUI
- Part 2 的私聊可以用企业微信 API 回调（参考 chatgpt-on-wechat 的 wechatcom_app 通道）
- 但群聊客服目前 API 不支持，可能仍需 GUI 或其他方案

---

## Part 1：GUI 自动化（当前）

自动添加达人好友、建群、发资料等 BD 流程。

## 技术栈

- **GUI 自动化**：pyautogui（屏幕操作）、pyperclip（剪贴板）
- **窗口管理**：ctypes + Windows API
- **视觉识别**：大模型 API（GPT-4o-mini / Claude）
- **界面**：tkinter
- **打包**：PyInstaller

## 架构设计

### 双模型架构

| 任务 | 模型 | 说明 |
|------|------|------|
| 视觉定位（找按钮坐标） | claude-sonnet-4-5 | 通过 api.lvis.lol 中转（gpt-4o-mini 有 IP 限制） |
| 客服对话（生成回复） | claude-sonnet-4-5 | 高质量回复 |

### 混合脚本+大模型

- **固定操作用脚本**：点击已知位置、键盘输入、发送消息
- **不确定操作用大模型**：判断界面状态、识别联系人、生成回复

## 文件结构

```
wechat_co_add_kol/
├── config.yaml           # 配置文件（API key、窗口设置）
├── config.example.yaml   # 配置模板
├── main.py               # 主程序入口 + GUI
├── vision.py             # AI 模块（视觉+对话双模型）
├── actions.py            # pyautogui 操作封装
├── window.py             # 窗口管理
├── flow.py               # 业务流程
├── test_vision.py        # 视觉识别测试脚本
├── test_flow.py          # 加好友流程测试脚本
├── requirements.txt      # 依赖
├── build.bat             # 打包 exe 脚本
└── README.md             # 说明文档
```

## 核心模块

### vision.py

- `ModelClient`: 通用模型客户端，支持 Claude/OpenAI 兼容接口
- `AIManager`: 双模型管理器
  - `analyze_screen()`: 视觉模型分析截图
  - `generate_reply()`: 对话模型生成回复

### actions.py

- 封装 pyautogui 操作：点击、输入、粘贴、滚动等
- 图像匹配：`find_image()`, `click_image()`, `wait_for_image()`

### window.py

- `WindowManager`: 窗口管理
  - `capture(max_width)`: 后台截图（PrintWindow API），返回 `(bytes, scale_ratio)`
  - `bring_to_front()`: 置顶窗口
  - `get_window_rect()`: 获取窗口位置

### flow.py

- `_ask_and_click()`: 核心方法，截图→识别→坐标缩放转换→点击
- `_image_coords_to_window()`: 将缩放后图片坐标转换为原始窗口坐标
- `add_friend()`: 加好友流程
- `create_group()`: 建群流程
- `send_materials()`: 发资料流程
- `check_friend_accepted()`: 检查好友是否通过

## 开发规范

- 企业微信是自绘界面，无法用 pywinauto 识别控件，只能用坐标+图像识别
- 截图会缩放到 max_width=800，模型返回的是缩放后坐标，需要除以 scale_ratio 转换回窗口坐标
- 操作间隔用 `action_delay` 配置，太快可能出错
- 截图用 PrintWindow API（后台），点击前用 bring_to_front() 置顶窗口

## 注意事项

- 第三方 API 中转站 `api.lvis.lol` 可能对某些 IP 有限制
- 运行时企业微信窗口不要移动
- 鼠标移到屏幕左上角可紧急停止（pyautogui failsafe）
- 需要先安装依赖：`pip install -r requirements.txt`

## 待完成功能

- [x] 后台截图（PrintWindow API，窗口最小化也能截取）
- [x] 视觉识别测试（claude-sonnet-4-5 通过 api.lvis.lol 可用）
- [x] 坐标缩放修复（图片坐标 → 窗口坐标转换）
- [ ] 端到端测试加好友完整流程
- [ ] 客服对话模块（Part 2）
- [ ] 飞书客户表记录集成
- [ ] 批量加好友功能
- [ ] 定时回访提醒
