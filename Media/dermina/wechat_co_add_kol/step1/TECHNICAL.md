# Step1 技术文档：自动加好友

## 项目概述

基于 OpenCV 模板匹配 + pyautogui 的企业微信自动加好友工具。
核心：两阶段自适应缩放匹配 + 灰度回退 + 缩放缓存。

## 技术架构

```
main.py (统一入口)
    ↓ WeComFlow(config)
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│  flow.py    │────▶│  window.py   │────▶│  mss / Win32│
│  业务流程    │     │  窗口管理     │     │  截图 API   │
│  自适应匹配  │     │  截图/定位    │     └─────────────┘
└──────┬──────┘     └──────────────┘
       │
       ▼
┌─────────────┐     ┌──────────────┐
│  actions.py │────▶│  pyautogui   │
│  操作封装    │     │  鼠标/键盘   │
│  反风控模拟  │     └──────────────┘
└─────────────┘
```

### 模块职责

| 模块 | 职责 |
|------|------|
| `flow.py` | 业务流程编排、自适应模板匹配、灰度回退、坐标转换 |
| `window.py` | 窗口查找、mss 屏幕截图、DPI 感知 (Per-Monitor) |
| `actions.py` | pyautogui 封装、贝塞尔曲线鼠标轨迹、随机延迟 |
| `templates/` | UI 元素模板图片（从屏幕截图裁剪） |

## 加好友流程

```
bring_to_front() 确保窗口可见
  ↓
1. btn_contacts.png     → 点击左侧"通讯录"图标 (thr=0.8)
  ↓ (等 1-2s)
2. btn_new_customer.png → 点击"新的客户" (thr=0.8, 灰度回退)
  ↓ (等 0.8-1.5s)
3. btn_add.png          → 点击"⊕ 添加"按钮 (thr=0.4)
  ↓ (等 1.5-2.5s 弹窗出现)
4. btn_search_input.png → 点击弹窗搜索框 (thr=0.8)
  ↓ (等 0.3-0.5s)
5. type_text(手机号) + Enter → 输入并搜索
  ↓ (等 1.5-3s)
5.5 btn_already_friends.png → 检测是否已是好友 (thr=0.7)
  ↓ 已是好友 → return 'already'
6. btn_add_contact.png  → 点击"添加为联系人" (thr=0.4)
  ↓ (等 0.5-1.5s)
7. btn_send.png         → 点击"发送"按钮 → return 'ok'
```

返回值：`'ok'` 成功 / `'already'` 已是好友 / `'fail'` 失败。
每步前检查 `self.stopped` 标志，支持随时中断。

## 两阶段自适应缩放匹配

4K 显示器下模板和截图的缩放比例不固定，固定 scales 列表无法覆盖。
采用两阶段搜索算法：

```
阶段1 粗扫：0.5 ~ 4.0，步长 0.5（8 次匹配）
    ↓ 找到最佳粗扫点 best_s
阶段2 细搜：best_s ± 0.5，步长 0.1（~10 次匹配）
    ↓ 精确比例 → 缓存锁定
```

- `_match_at_scale(screenshot, template, scale, gray)` — 单次匹配
- `_find_best_scale(screenshot, template, gray)` — 两阶段搜索
- `_find_template_screen(template_name, threshold, gray)` — 完整流程

### 缩放缓存

首次匹配成功后锁定缩放比例 `_scale_cache`，后续匹配直接用缓存比例。
同一运行中分辨率不变，缓存永不清除（不同好友间复用）。

### 灰度回退

按钮可能有选中（蓝色）和未选中（白色）两种状态，彩色匹配可能失败。
机制：彩色匹配 score < threshold → 自动用灰度重试（忽略颜色差异）。

## DPI 感知

- `main.py` 和 `window.py` 统一设置 `SetProcessDpiAwareness(2)` (Per-Monitor)
- 必须一致，因为 DPI 感知只能设置一次，后续调用被忽略
- 坐标转换：截图像素坐标 → 虚拟桌面屏幕坐标
  ```
  screen_x = vx + int(img_cx / sw * vw)
  screen_y = vy + int(img_cy / sh * vh)
  ```

## 反风控方案

| 类型 | 方案 | 参数 |
|------|------|------|
| 鼠标移动 | 贝塞尔曲线轨迹 | 10-20 步，±50px 控制点 |
| 点击 | 随机偏移 | ±3px，前停顿 50-150ms |
| 输入 | 逐字符 | 间隔 50-200ms，中文用剪贴板 |
| 步骤间 | 随机等待 | 0.5-3.0s 模拟思考 |

## 踩坑记录

### 坑1：AI 视觉模型定位不稳定
固定 UI 元素改用 OpenCV 模板匹配，AI 视觉仅备用。

### 坑2：PrintWindow 无法捕获弹窗
弹窗是独立顶层窗口，改用 mss 屏幕截图。

### 坑3：SetForegroundWindow 导致弹窗消失
弹窗出现后不再调用 bring_to_front()，只在流程开始时调用一次。

### 坑4：4K 显示器模板匹配失败
固定 scales 最大 2.0x，实际需要 2.5x。改为两阶段自适应算法。

### 坑5：按钮选中/未选中颜色不同
btn_new_customer 蓝色（选中）vs 白色（未选中），添加灰度回退。

### 坑6：DPI 感知不一致
main.py 设 DpiAwareness(1)，window.py 需要 (2)。统一为 (2)。

### 坑7：JPEG 压缩影响匹配
capture_screen 返回 JPEG，btn_add 阈值降到 0.4 临时解决。

## 依赖

```
pyautogui, pyperclip, mss, Pillow, opencv-python, PyYAML, pywin32
```
