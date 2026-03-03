# Step3 UIA 技术文档：基于 pywinauto 的拉群+发话术

## 项目概述

基于 pywinauto (UI Automation) 的企业微信自动拉群和发送话术工具。

**注意**：此版本的控件名映射尚未完全测试，需要根据实际运行补充。

## 技术架构

```
main.py (统一入口)
    ↓ GroupFlowUIA(config)
┌─────────────┐     ┌──────────────┐
│  flow.py    │────▶│  pywinauto   │
│  业务流程    │     │  UIA 控件    │
│  控件操作    │     │  定位/点击   │
└─────────────┘     └──────────────┘
```

## 拉群流程

```
1. _connect_main_window()     → 连接并激活企业微信
   ↓
2. click(con_op)              → 切换到消息页
   ↓
3. click(searchedit)          → 点击搜索框
   type_text(好友名称)        → 输入名称
   press(Enter)               → 进入聊天
   ↓
4. click(create_group_btn)    → 点击邀请入群按钮（控件名待测试）
   ↓
5. 循环 fixed_members:
   type_text(成员名)          → 搜索成员
   press(Enter)               → 勾选成员
   ↓
6. click(confirm_btn)         → 点击完成（控件名待测试）
   ↓
7. _send_message(话术)        → 发送文字
   _send_file(文件)           → 发送文件
```

## 已知控件名（来自 Step1 测试）

### 企业微信主窗口 (WeWorkWindow)

| 控件名 | 类型 | 功能 |
|--------|------|------|
| `con_op` | TreeItem | 消息按钮 |
| `org_op_new` | TreeItem | 通讯录按钮 |
| `work_op` | TreeItem | 工作台按钮 |
| `searchedit` | Tree | 搜索框 |
| `frame_search_layout` | Tree | 搜索布局 |

### 待测试控件名

以下控件名需要在拉群弹窗中实际测试确认：

- 邀请入群按钮：`create_group_btn`? `invite_btn`?
- 完成按钮：`confirm_btn`? `done_btn`? `ok`?
- 成员列表项：`item`?
- 成员搜索框：`searchedit`?

## 测试方法

```python
from pywinauto import Application
import win32gui

# 连接企业微信
hwnd = win32gui.FindWindow('WeWorkWindow', None)
app = Application(backend='uia').connect(handle=hwnd)
win = app.window(handle=hwnd)

# 扫描所有控件
for ctrl in win.iter_descendants():
    name = ctrl.element_info.name
    ctype = ctrl.element_info.control_type
    if name:
        print(f'{name} | {ctype}')
```

## 依赖

```
pywinauto
pywin32
pyperclip
pythoncom (文件发送)
```

## 注意事项

1. **控件名待补充**：邀请入群和完成按钮的控件名需要实际测试
2. **触发 UIA 暴露**：同 Step1，必须先点击窗口激活
3. **弹窗处理**：拉群弹窗可能是独立窗口，需要单独连接
4. **中文输入**：使用剪贴板粘贴方式
