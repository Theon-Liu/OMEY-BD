# 企业微信加 KOL 自动化机器人

## 项目简介

基于 pyautogui + 大模型视觉的企业微信自动化工具，用于自动添加达人好友、建群、发资料等 BD 流程。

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
| 视觉定位（找按钮坐标） | gpt-4o-mini | 便宜，输出简单 |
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

### flow.py

- `add_friend()`: 加好友流程
- `create_group()`: 建群流程
- `send_materials()`: 发资料流程
- `check_friend_accepted()`: 检查好友是否通过

## 开发规范

- 企业微信是自绘界面，无法用 pywinauto 识别控件，只能用坐标+图像识别
- 视觉模型返回的坐标是窗口内坐标，需要用 `_offset_to_screen()` 转换为屏幕坐标
- 操作间隔用 `action_delay` 配置，太快可能出错

## 注意事项

- 第三方 API 中转站 `api.lvis.lol` 可能对某些 IP 有限制
- 运行时企业微信窗口不要移动
- 鼠标移到屏幕左上角可紧急停止（pyautogui failsafe）
- 需要先安装依赖：`pip install -r requirements.txt`

## 待完成功能

- [ ] 完善视觉识别测试（解决 IP 限制问题）
- [ ] 客服对话模块
- [ ] 飞书客户表记录集成
- [ ] 批量加好友功能
- [ ] 定时回访提醒
