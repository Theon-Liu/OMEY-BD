# Step1 技术文档：自动加好友

## 项目概述

基于 OpenCV 模板匹配 + pyautogui 的企业微信自动加好友工具。
核心：两阶段自适应缩放匹配 + 灰度回退 + color_only 模式 + 缩放缓存。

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

## 加好友流程（6 步）

```
bring_to_front() 确保窗口可见
  ↓
1. btn_contacts.png     → 点击左侧"通讯录"图标 (thr=0.6)
  ↓ (等 1-2s)
2. btn_new_customer.png → 点击"新的客户" (thr=0.6)
  ↓ (等 0.8-1.5s)
3. btn_add.png          → 点击"⊕ 添加"按钮 (thr=0.4)
  ↓ (等 1.5-2.5s 弹窗出现，焦点已在搜索框)
4. type_text(手机号) + Enter → 输入并搜索
  ↓ (等 1.5-3s)
5. btn_add_contact.png  → 先检测蓝色"添加"按钮 (thr=0.4, color_only)
  ├─ 找到 → 点击，进入步骤6
  └─ 未找到 → btn_already_friends.png 检测灰色"已添加" (thr=0.8, color_only)
     ├─ 找到 → return 'already'
     └─ 未找到 → return 'fail'
6. btn_send.png         → 点击"发送"按钮 (thr=0.6) → return 'ok'
```

返回值：`'ok'` 成功 / `'already'` 已是好友 / `'fail'` 失败。
每步前检查 `self.stopped` 标志，支持随时中断。

### 添加/已添加 检测策略

"添加"（蓝色文字）和"已添加"（灰色文字）模板高度相似（"添加"是"已添加"的子串），
灰度匹配会互相误判。解决方案：
- 先检测蓝色"添加"（`color_only=True`，禁用灰度回退）
- 蓝色未找到时再检测灰色"已添加"（同样 `color_only=True`）
- 靠颜色差异（蓝 vs 灰）区分两者，避免灰度模式下互相匹配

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
- `_find_template_screen(template_name, threshold, gray, color_only)` — 完整流程

### 缩放缓存

首次匹配成功后锁定缩放比例 `_scale_cache`，后续匹配直接用缓存比例。
同一运行中分辨率不变，缓存永不清除（不同好友间复用）。

### 灰度回退

按钮可能有选中（蓝色）和未选中（白色）两种状态，彩色匹配可能失败。
机制：彩色匹配 score < threshold → 自动用灰度重试（忽略颜色差异）。

### color_only 模式

`color_only=True` 时禁用灰度回退，仅用彩色匹配。
用于需要靠颜色区分的场景（如蓝色"添加" vs 灰色"已添加"）。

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

### 坑8：添加/已添加 模板互相误判
"添加"是"已添加"的子串，灰度匹配下两个模板互相匹配。
改为 color_only 模式，靠蓝色 vs 灰色颜色差异区分。

### 坑9：btn_search_input 步骤多余
点击 btn_add 后焦点已在搜索框，不需要额外点击搜索框。
且模板匹配截屏过程反而会导致焦点丢失。已移除此步骤。

### 坑10：PyInstaller frozen 模式下模板路径错误
`Path(__file__).parent` 在源码模式下指向 `step1/`，但 frozen 模式下 `__file__` 指向 `_internal/` 目录（PyInstaller 把所有 .pyc 平铺到 `_internal/`），导致模板路径变成 `_internal/templates/`（不存在），实际文件在 `_internal/step1/templates/`。
修复：frozen 模式下用 `sys._MEIPASS` 拼接完整路径：
```python
if getattr(sys, 'frozen', False):
    TEMPLATE_DIR = Path(sys._MEIPASS) / "step1" / "templates"
else:
    TEMPLATE_DIR = Path(__file__).parent / "templates"
```
**规则：PyInstaller 项目中所有资源路径必须区分 frozen/源码模式，frozen 下用 `sys._MEIPASS` 而非 `__file__`。**

### 坑11：cv2.imread 不支持中文路径
Windows 下 `cv2.imread("D:/达播SOP/template.png")` 静默返回 None（不报错），因为 OpenCV 底层用 C 的 fopen 不支持 Unicode 路径。
修复：用 numpy 读取字节再解码：
```python
tpl_bytes = np.fromfile(str(tpl_path), dtype=np.uint8)
template = cv2.imdecode(tpl_bytes, cv2.IMREAD_COLOR)
```
**规则：Windows 项目中永远不要用 `cv2.imread()`，统一用 `np.fromfile` + `cv2.imdecode`。**

### 坑12：125% DPI 下模板匹配分数偏低
客户机器 1920x1080 + DPI 120（125%），模板匹配分数普遍比开发机（100%）低 0.1~0.2。
自适应缩放只解决尺寸差异，无法消除 DPI 渲染差异（抗锯齿算法、字体渲染、子像素平滑）。
实测分数：btn_contacts 0.79、btn_new_customer 0.88、btn_send 0.76。
修复：所有默认阈值从 0.8 降到 0.6，btn_add/btn_add_contact 保持 0.4。
**规则：模板匹配阈值不要设太高，0.6 是安全线，0.4 用于低对比度按钮。**

### 坑13：GitHub 镜像代理不支持 API 请求
ghfast.top / gh-proxy.com 只代理文件下载（github.com/xxx/releases/download/...），
对 api.github.com 请求返回 403。
修复：API 请求（check_update、create issue）直连，仅 zip 下载走镜像。
**规则：GitHub 镜像只用于文件下载，API 调用必须直连。**

### 坑14：_update.bat 中文路径乱码
bat 文件用 GBK 编码写入（Windows cmd 默认 GBK），但加了 `chcp 65001` 切换到 UTF-8 模式。
GBK 编码的中文字节在 UTF-8 模式下被错误解读，路径"达播SOP"变成乱码。
修复：移除 `chcp 65001`，保持 bat 文件和 cmd 都用 GBK 编码。
**规则：Windows bat 文件要么全 GBK（不加 chcp），要么全 UTF-8（chcp 65001 + 文件用 utf-8 编码写入）。不能混用。**

## 依赖

```
pyautogui, pyperclip, mss, Pillow, opencv-python, PyYAML, pywin32
```
