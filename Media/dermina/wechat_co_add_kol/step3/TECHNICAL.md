# Step3 技术文档：自动拉群

## 方案概述

新好友通过后，自动创建客户群。复用 Step1 的 GUI 自动化基础设施（WindowManager + Actions），
新增 OpenCV 模板匹配定位固定按钮，动态内容（人名搜索/勾选）用键盘操作替代。

## 架构

```
Step2 pending_tasks.json（新好友队列）
    ↓
Step3 main.py 读取 status=pending/failed 的任务
    ↓
GroupFlow.create_group(friend_name)
    ↓
┌─────────────┐     ┌──────────────┐
│  flow.py    │────▶│  step1/      │
│  拉群流程    │     │  window.py   │  mss 截图
│  模板匹配    │     │  actions.py  │  贝塞尔鼠标 + 剪贴板输入
└─────────────┘     └──────────────┘
```

## 拉群流程（6 步）

```
1. btn_search.png      → 点击企业微信搜索框
   ↓ (type_chinese 输入好友名称)
2. press('enter')      → 进入第一个搜索结果的聊天窗口
   ↓ (等 2-3.5s)
3. btn_invite.png      → 点击右上角"邀请入群"图标
   ↓ (等 3-4s 弹窗加载)
4. type_chinese(成员名) → 弹窗搜索框默认有焦点，直接粘贴
   ↓ (等 1.5-2.5s)
5. press('enter')      → 勾选第一个搜索结果
   ↓ (Ctrl+A → Delete 清空，循环下一个成员)
6. btn_confirm.png     → 点击"完成"建群
```

### 关键设计决策

| 步骤 | 方案 | 原因 |
|------|------|------|
| 搜索结果选择 | Enter 键 | 每次搜索的人名不同，模板匹配无法复用 |
| 弹窗搜索框 | 默认焦点直接输入 | 点击搜索框会触发截屏→鼠标移动→焦点丢失 |
| 成员勾选 | Enter 键 | checkbox 模板不稳定，且可能有多个结果 |

## 模板匹配

### 多尺度匹配

首次匹配遍历 7 个缩放比例（0.5x ~ 2.0x），找到最佳比例后缓存，后续匹配直接用缓存比例。
缓存比例匹配失败时自动清除缓存重新探测。

```python
scales = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0]
# 匹配成功后锁定比例，如 2.0x
```

### 坐标转换

```
模板匹配坐标（截图像素）→ 屏幕坐标（虚拟桌面）
screen_x = vx + int(img_cx / sw * vw)
screen_y = vy + int(img_cy / sh * vh)
```

### 模板文件

| 文件 | 用途 | 状态 |
|------|------|------|
| `btn_search.png` | 企业微信搜索框 | 使用中 |
| `btn_invite.png` | 聊天窗口右上角"邀请入群" | 使用中 |
| `btn_confirm.png` | 建群弹窗"完成"按钮 | 使用中 |
| `btn_dialog_search.png` | 弹窗搜索框 | 已弃用（改用默认焦点） |
| `btn_checkbox.png` | 成员勾选框 | 已弃用（改用 Enter） |

## 文件说明

| 文件 | 用途 |
|------|------|
| `flow.py` | 拉群流程编排（GroupFlow 类） |
| `main.py` | Tkinter GUI 入口（GroupBotGUI 类） |
| `config.yaml` | 配置（固定成员、队列路径、反风控参数） |
| `templates/` | 模板图片 |

## 配置项

```yaml
group:
  fixed_members: ["胡晓笑"]    # 每次建群固定邀请的成员

queue_file: "../step2/pending_tasks.json"  # Step2 产出的任务队列

anti_detection:
  click_delay: [0.5, 1.5]      # 点击后延迟
  type_delay: [0.08, 0.25]     # 逐字符输入间隔
  think_delay: [2.0, 5.0]      # 步骤间思考延迟
  mouse_move_duration: [0.3, 0.8]
  mouse_offset: 3              # 点击随机偏移像素
  min_screenshot_interval: 5.0 # 截图节流
  bezier_mouse: true           # 贝塞尔曲线鼠标轨迹
```

## 踩坑记录

### 坑1：弹窗搜索框焦点丢失

**现象**：邀请入群弹窗打开后，搜索框有焦点，但粘贴没有生效。

**根因**：模板匹配点击搜索框时，截屏本身不影响焦点，但匹配后的
`click()` 会用贝塞尔曲线移动鼠标到搜索框位置，鼠标移动过程中
经过其他区域导致焦点转移。

**解决**：弹窗打开后不做任何截屏/点击操作，直接用 `type_chinese()`
粘贴（弹窗搜索框默认有焦点）。

### 坑2：checkbox 模板匹配不可靠

**现象**：`btn_checkbox.png` 匹配分数只有 0.339，远低于阈值。

**根因**：模板截图范围过大（包含搜索框+结果区域），且搜索结果
每次不同，checkbox 位置和数量不固定。

**解决**：搜索成员后直接按 Enter 勾选第一个结果，不用模板匹配。

### 坑3：修改代码后行为没变化

**现象**：反复修改 flow.py 但运行结果完全一样。

**根因**：Python 不会热重载已导入的模块。main.py 通过 Tkinter
GUI 运行，修改 flow.py 后必须关闭 GUI 重新启动。

**教训**：代码改了没效果，第一时间确认程序是否重启，不要先改代码。

## 依赖

复用 Step1 的模块，无额外依赖：

```
step1/window.py   → WindowManager（mss 截图、窗口定位）
step1/actions.py  → Actions（贝塞尔鼠标、剪贴板输入）
opencv-python     → 模板匹配
PyYAML            → 配置文件
```
