# Step1 UIA 技术文档：基于 pywinauto 的自动加好友

## 项目概述

基于 pywinauto (UI Automation) 的企业微信自动加好友工具。
核心：控件定位 + 按需暴露触发机制。

## 技术架构

```
main.py (统一入口)
    ↓ WeComFlowUIA(config)
┌─────────────┐     ┌──────────────┐
│  flow.py    │────▶│  pywinauto   │
│  业务流程    │     │  UIA 控件    │
│  控件操作    │     │  定位/点击   │
└─────────────┘     └──────────────┘
```

### 与图像匹配方案的对比

| 方面 | 图像匹配 (step1) | UIA (step1_uia) |
|------|------------------|------------------|
| 定位方式 | OpenCV 模板匹配 | 控件名/类型 |
| 模板图片 | 需要 | 不需要 |
| DPI/缩放 | 需要自适应 | 自动处理 |
| 稳定性 | 受 UI 变化影响 | 稳定 |
| 限制 | 无 | 需触发控件树暴露 |

## 关键发现：按需暴露机制

企业微信（基于 Chromium/CEF）采用**"按需暴露"策略**：
- 默认不构建 UIA 控件树
- 必须通过点击操作触发控件树暴露

### 触发方法

```python
import ctypes
import win32gui

user32 = ctypes.windll.user32
hwnd = win32gui.FindWindow('WeWorkWindow', None)

# 1. 激活窗口
user32.ShowWindow(hwnd, 9)  # SW_RESTORE
user32.BringWindowToTop(hwnd)

# 2. 模拟 Alt 键让 SetForegroundWindow 工作
user32.keybd_event(0x12, 0, 0, 0)  # Alt down
user32.keybd_event(0x12, 0, 2, 0)  # Alt up
user32.SetForegroundWindow(hwnd)

# 3. 点击窗口内部（关键！）
rect = win32gui.GetWindowRect(hwnd)
cx, cy = (rect[0] + rect[2]) // 2, (rect[1] + rect[3]) // 2
user32.SetCursorPos(cx, cy)
user32.mouse_event(2, 0, 0, 0, 0)  # left down
user32.mouse_event(4, 0, 0, 0, 0)  # left up

# 此时 UIA 控件树已暴露
```

## 加好友流程

```
1. _connect_main_window()      → 连接并激活企业微信
   ↓
2. click(org_op_new)           → 点击通讯录
   ↓
3. click(item[0])              → 点击"新的客户"（第一个列表项）
   ↓
4. click(search_external)      → 点击"添加客户"按钮
   ↓
5. 弹窗 SearchExternalsWnd     → 获取添加客户弹窗
   ↓
6. click(searchedit)           → 点击搜索框
   type_keys(手机号)           → 输入手机号
   press(Enter)                → 按回车搜索
   ↓
7. 检查搜索结果:
   ├─ "该用户不存在" → return 'not_found'
   ├─ 未找到 WButton → return 'already'
   └─ 找到 WButton   → 点击添加
      ↓
8. click(ok)                   → 点击发送
   ↓
return 'ok'
```

## 控件映射表

### 企业微信主窗口 (WeWorkWindow)

| 控件名 | 类型 | 功能 |
|--------|------|------|
| `org_op_new` | TreeItem | 通讯录按钮 |
| `item` | Tree | 列表项（新的客户/我的客户等） |
| `search_external` | TreeItem | 搜索添加外部联系人 |
| `plus_button` | Tree | 发起群聊（不是添加客户！） |
| `con_op` | TreeItem | 消息按钮 |
| `work_op` | TreeItem | 工作台按钮 |
| `searchedit` | Tree | 搜索框 |

### 添加客户弹窗 (SearchExternalsWnd)

| 控件名 | 类型 | 功能 |
|--------|------|------|
| `searchedit` | Tree | 手机号输入框 |
| `search_icon` | TreeItem | 搜索图标 |
| `closebtn` | Tree | 关闭按钮 |
| `item` | Tree | 搜索结果项 |
| `main_chattext` | TreeItem | 昵称文本区域 |
| `WButton` | Tree | 添加按钮 |
| `ww_btn_text` | TreeItem | 按钮文字 |
| `ok` | TreeItem | 发送/确认按钮 |

### 搜索结果状态

| 场景 | 控件特征 |
|------|----------|
| 用户存在 | 出现 `item` + `WButton` |
| 用户不存在 | 出现 `该用户不存在` Window |
| 已是好友 | `WButton` 文字变为"已添加" |

## 依赖

```
pywinauto
pywin32
```

## 注意事项

1. **必须触发控件树暴露**：直接连接窗口后立即扫描会得到空控件树
2. **窗口类名而非标题**：用 `class_name='WeWorkWindow'` 连接更稳定
3. **弹窗独立窗口**：添加客户弹窗是独立窗口 `SearchExternalsWnd`，需要单独连接
4. **控件刷新**：点击操作后窗口内容变化，需要重新获取窗口引用

## UIA 控件树触发机制研究（2026-02-28）

### 问题背景

企业微信（基于 Chromium/CEF）采用**"按需暴露"（Lazy Accessibility）策略**：
- 默认不构建 UIA 控件树，节省资源
- 只有特定条件触发时才会暴露控件树
- 影刀 RPA 能稳定触发，需要研究其机制

### 已测试的触发方法

| 方法 | 代码 | 结果 |
|------|------|------|
| 激活窗口 | `SetForegroundWindow()` | ❌ 0 个控件 |
| 点击窗口内部 | `mouse_event()` | ❌ 0 个控件 |
| 发送 Tab 键 | `keybd_event(VK_TAB)` | ❌ 0 个控件 |
| WM_GETOBJECT 消息 | `SendMessageW(WM_GETOBJECT)` | ❌ 0 个控件 |
| 订阅 UIA 焦点事件 | `AddFocusChangedEventHandler()` | ❌ 0 个控件 |
| 订阅 UIA 结构变化事件 | `AddStructureChangedEventHandler()` | ❌ 0 个控件 |
| MSAA IAccessible 接口 | `AccessibleObjectFromWindow()` | ❌ 只有顶层 |
| UIA FindAll | `FindAll(TreeScope_Descendants)` | ❌ 只返回 2 个 |
| UIA TreeWalker | `RawViewWalker.GetFirstChildElement()` | ❌ 只有顶层 |
| UIA CacheRequest | `ElementFromHandleBuildCache()` | ❌ 只返回 2 个 |
| **设置屏幕阅读器标志** | `SystemParametersInfoW(SPI_SETSCREENREADER, 1)` | ⚠️ 只有 1 个控件 |
| Inspect.exe 检查 | Windows SDK 工具 | ❌ 只有 1 个控件 |
| AccEvent 事件监听 | Windows SDK 工具 | ❌ 只有 1 个控件 |
| LegacyIAccessiblePattern | `GetCurrentPattern(UIA_LegacyIAccessiblePatternId)` | ❌ 只有 1 个控件 |
| 对子窗口发送 WM_GETOBJECT | `SendMessageW(child, WM_GETOBJECT)` | ❌ 无效 |
| WM_ACTIVATE/WM_SETFOCUS | 发送到子窗口 | ❌ 无效 |
| WM_CHANGEUISTATE | UI 状态变化消息 | ❌ 无效 |
| NotifyWinEvent | 通知辅助功能客户端 | ❌ 无效 |
| SetWinEventHook | 监听所有事件 | ❌ 无效 |
| **影刀元素捕获** | 影刀 GUI 操作 | ✅ **189 个控件** |

### 测试代码示例

```python
import ctypes
import win32gui
import comtypes.client
from comtypes.gen import UIAutomationClient as UIA
from ctypes import oledll, byref, c_void_p
from comtypes import GUID

user32 = ctypes.windll.user32
hwnd = win32gui.FindWindow('WeWorkWindow', None)

# 方法1: 激活窗口
user32.ShowWindow(hwnd, 9)  # SW_RESTORE
user32.BringWindowToTop(hwnd)
user32.keybd_event(0x12, 0, 0, 0)  # Alt down
user32.keybd_event(0x12, 0, 2, 0)  # Alt up
user32.SetForegroundWindow(hwnd)

# 方法2: 点击窗口内部
rect = win32gui.GetWindowRect(hwnd)
cx, cy = (rect[0] + rect[2]) // 2, (rect[1] + rect[3]) // 2
user32.SetCursorPos(cx, cy)
user32.mouse_event(2, 0, 0, 0, 0)  # left down
user32.mouse_event(4, 0, 0, 0, 0)  # left up

# 方法3: 设置屏幕阅读器标志
SPI_SETSCREENREADER = 0x0047
SPIF_SENDCHANGE = 0x0002
user32.SystemParametersInfoW(SPI_SETSCREENREADER, 1, None, SPIF_SENDCHANGE)
# 恢复: user32.SystemParametersInfoW(SPI_SETSCREENREADER, 0, None, SPIF_SENDCHANGE)

# 方法4: MSAA IAccessible
oleacc = oledll.oleacc
IID_IAccessible = GUID('{618736E0-3C3D-11CF-810C-00AA00389B71}')
pacc = c_void_p()
oleacc.AccessibleObjectFromWindow(hwnd, 0xFFFFFFFC, byref(IID_IAccessible), byref(pacc))

# 方法5: UIA FindAll
uia = comtypes.client.CreateObject('{ff48dba4-60ef-4201-aa87-54103eef594e}', interface=UIA.IUIAutomation)
elem = uia.ElementFromHandle(hwnd)
true_cond = uia.CreateTrueCondition()
all_elements = elem.FindAll(UIA.TreeScope_Descendants, true_cond)
print(f'FindAll 返回: {all_elements.Length} 个元素')

# 方法6: 订阅 UIA 事件
class FocusHandler(comtypes.COMObject):
    _com_interfaces_ = [UIA.IUIAutomationFocusChangedEventHandler]
    def HandleFocusChangedEvent(self, sender):
        pass

handler = FocusHandler()
uia.AddFocusChangedEventHandler(None, handler)
```

### 影刀分析

使用 Process Monitor 监控影刀捕获元素时的行为：
- **没有发现 DLL 注入** - 企业微信进程没有加载新 DLL
- 影刀捕获后控件树**持久暴露**，不会自动消失
- 影刀可能使用了某种特殊的 Windows API 调用或 COM 接口

### 可能的触发机制（待验证）

1. **特定的 UIA Pattern 请求** - 如 `IUIAutomationTextPattern`
2. **Chromium 内部的辅助功能开关** - 可能需要发送特定消息到渲染进程
3. **进程间通信** - 影刀可能通过 IPC 与企业微信通信
4. **Hook Windows API** - 影刀可能 hook 了某些系统调用

### 测试工具

```
tools/monitor_dll.py  - 监控 DLL 加载
tools/trigger_uia.py  - 测试各种触发方法
```

### 当前解决方案

由于无法可靠地触发控件树暴露，当前方案是：
1. 首次使用前，用影刀捕获一次元素触发暴露
2. 控件树暴露后会持久存在，后续操作正常
3. 如果重启企业微信，需要重新触发
