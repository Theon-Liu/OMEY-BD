# 企业微信自动化机器人

基于 pyautogui + 大模型视觉的企业微信自动化工具。

## 功能

- 自动添加好友（输入手机号/微信号）
- 自动拉群（选择客户和内部成员）
- 发送资料（文字模板 + 文件）
- 客服对话（接入后续开发）

## 架构

```
视觉识别（便宜模型）  →  pyautogui 操作  →  客服回复（高级模型）
     ↓                      ↓                    ↓
  GPT-4o-mini          点击/输入/粘贴       Claude Sonnet
  ~$0.01/次               免费              ~$0.01/次
```

## 安装

```bash
pip install -r requirements.txt
```

## 配置

1. 复制 `config.example.yaml` 为 `config.yaml`
2. 填入你的 API Key：
   - `api.vision.api_key`: 视觉模型 key（便宜的就行）
   - `api.chat.api_key`: 对话模型 key（高级的）

## 运行

```bash
python main.py
```

## 打包 exe

```bash
build.bat
```

生成的 exe 在 `dist/` 目录下。

## 使用说明

1. 先打开企业微信并登录
2. 运行本程序
3. 输入手机号点击"添加"，程序会自动操作企业微信

## 注意事项

- 运行时不要移动企业微信窗口
- 鼠标移到屏幕左上角可紧急停止
- 需要代理才能访问 Claude/OpenAI API（国内环境）

## 文件结构

```
wecom_bot/
├── config.example.yaml  # 配置模板
├── config.yaml          # 你的配置（不要提交）
├── main.py              # 主程序入口 + GUI
├── vision.py            # 视觉+对话模型调用
├── actions.py           # pyautogui 操作封装
├── window.py            # 窗口管理
├── flow.py              # 业务流程
├── requirements.txt     # 依赖
└── build.bat            # 打包脚本
```
